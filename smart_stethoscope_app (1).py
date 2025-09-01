import streamlit as st
import numpy as np
import tensorflow as tf
import tensorflow_hub as hub
import librosa
import tempfile
import os
import time
import threading
import queue
import bluetooth
import wave
import io
from datetime import datetime
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Page configuration
st.set_page_config(
    page_title="Smart Stethoscope - Lung Disease Detection",
    page_icon="🫁",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better UI
st.markdown("""
<style>
    .main-header {
        font-size: 42px;
        font-weight: 700;
        text-align: center;
        color: #1f77b4;
        margin-bottom: 10px;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.1);
    }
    .sub-header {
        font-size: 20px;
        text-align: center;
        color: #666;
        margin-bottom: 30px;
    }
    .prediction-box {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 15px;
        color: white;
        text-align: center;
        margin: 20px 0;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    .status-box {
        background: #f0f2f6;
        padding: 15px;
        border-radius: 10px;
        border-left: 5px solid #1f77b4;
        margin: 10px 0;
    }
    .metric-card {
        background: white;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        text-align: center;
    }
    footer {visibility: hidden;}
    .stButton > button {
        width: 100%;
        border-radius: 10px;
        border: none;
        padding: 0.5rem 1rem;
        font-weight: 600;
        transition: all 0.3s;
    }
</style>
""", unsafe_allow_html=True)

# Global variables
if 'model' not in st.session_state:
    st.session_state.model = None
if 'yamnet_model' not in st.session_state:
    st.session_state.yamnet_model = None
if 'bluetooth_connected' not in st.session_state:
    st.session_state.bluetooth_connected = False
if 'received_files' not in st.session_state:
    st.session_state.received_files = []
if 'prediction_history' not in st.session_state:
    st.session_state.prediction_history = []

# Constants
CLASS_NAMES = ["Bronchial", "Asthma", "COPD", "Healthy", "Pneumonia"]
SAMPLE_RATE = 16000
ESP32_BT_NAME = "SmartStethoscope"

@st.cache_resource
def load_models():
    """Load the trained model and YAMNet"""
    try:
        # Load YAMNet model
        yamnet_model = hub.load("https://tfhub.dev/google/yamnet/1")
        
        # Try to load the trained model
        model_path = "yamnet_transfer_model.keras"
        if os.path.exists(model_path):
            model = tf.keras.models.load_model(model_path)
        else:
            st.warning(f"Model file '{model_path}' not found. Please ensure the trained model is in the same directory.")
            model = None
        
        return model, yamnet_model
    except Exception as e:
        st.error(f"Error loading models: {str(e)}")
        return None, None

def extract_yamnet_embeddings(audio_data, sample_rate=16000):
    """Extract YAMNet embeddings from audio data"""
    try:
        # Ensure audio is float32 and normalized
        if isinstance(audio_data, np.ndarray):
            waveform = audio_data.astype(np.float32)
        else:
            waveform, _ = librosa.load(audio_data, sr=sample_rate)
            waveform = waveform.astype(np.float32)
        
        # Normalize audio
        if np.max(np.abs(waveform)) > 0:
            waveform = waveform / np.max(np.abs(waveform))
        
        # Extract embeddings using YAMNet
        scores, embeddings, spectrogram = st.session_state.yamnet_model(waveform)
        return embeddings.numpy()
    except Exception as e:
        st.error(f"Error extracting embeddings: {str(e)}")
        return None

def predict_lung_disease(audio_file_or_data):
    """Predict lung disease from audio file or data"""
    try:
        if st.session_state.model is None:
            return None, 0.0
        
        # Extract embeddings
        embeddings = extract_yamnet_embeddings(audio_file_or_data)
        if embeddings is None:
            return None, 0.0
        
        # Make predictions
        predictions = st.session_state.model.predict(embeddings)
        avg_pred = np.mean(predictions, axis=0)
        predicted_class = CLASS_NAMES[np.argmax(avg_pred)]
        confidence = np.max(avg_pred)
        
        return predicted_class, confidence
    except Exception as e:
        st.error(f"Error in prediction: {str(e)}")
        return None, 0.0

def create_audio_visualization(audio_data, sample_rate=16000):
    """Create audio waveform and spectrogram visualizations"""
    fig = make_subplots(
        rows=2, cols=1,
        subplot_titles=('Audio Waveform', 'Spectrogram'),
        vertical_spacing=0.12
    )
    
    # Time axis
    time_axis = np.linspace(0, len(audio_data) / sample_rate, len(audio_data))
    
    # Waveform
    fig.add_trace(
        go.Scatter(x=time_axis, y=audio_data, name="Waveform", line=dict(color='blue')),
        row=1, col=1
    )
    
    # Spectrogram
    D = librosa.amplitude_to_db(np.abs(librosa.stft(audio_data)), ref=np.max)
    fig.add_trace(
        go.Heatmap(z=D, colorscale='Viridis', name="Spectrogram"),
        row=2, col=1
    )
    
    fig.update_layout(height=600, showlegend=False)
    fig.update_xaxes(title_text="Time (s)", row=1, col=1)
    fig.update_xaxes(title_text="Time", row=2, col=1)
    fig.update_yaxes(title_text="Amplitude", row=1, col=1)
    fig.update_yaxes(title_text="Frequency", row=2, col=1)
    
    return fig

def scan_bluetooth_devices():
    """Scan for available Bluetooth devices"""
    try:
        nearby_devices = bluetooth.discover_devices(lookup_names=True)
        return nearby_devices
    except Exception as e:
        st.error(f"Bluetooth scan error: {str(e)}")
        return []

# Main app
def main():
    # Header
    st.markdown('<div class="main-header">🫁 Smart Stethoscope</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">AI-Powered Lung Disease Detection System</div>', unsafe_allow_html=True)
    
    # Load models
    if st.session_state.model is None or st.session_state.yamnet_model is None:
        with st.spinner("Loading AI models..."):
            st.session_state.model, st.session_state.yamnet_model = load_models()
    
    # Sidebar
    with st.sidebar:
        st.header("🔧 Control Panel")
        
        # Model status
        model_status = "✅ Loaded" if st.session_state.model is not None else "❌ Not Found"
        yamnet_status = "✅ Loaded" if st.session_state.yamnet_model is not None else "❌ Not Found"
        
        st.markdown(f"""
        **Model Status:**
        - Custom Model: {model_status}
        - YAMNet: {yamnet_status}
        """)
        
        st.divider()
        
        # ESP32 Connection Section
        st.subheader("📡 ESP32 Connection")
        
        if st.button("🔍 Scan Bluetooth Devices"):
            with st.spinner("Scanning for devices..."):
                devices = scan_bluetooth_devices()
                if devices:
                    st.success(f"Found {len(devices)} devices:")
                    for addr, name in devices:
                        if name == ESP32_BT_NAME:
                            st.info(f"🎯 **{name}** - {addr}")
                        else:
                            st.write(f"• {name} - {addr}")
                else:
                    st.warning("No devices found. Make sure ESP32 is powered on and discoverable.")
        
        bluetooth_status = "🟢 Connected" if st.session_state.bluetooth_connected else "🔴 Disconnected"
        st.markdown(f"**Status:** {bluetooth_status}")
        
        if st.button("📱 Connect to ESP32"):
            # Placeholder for Bluetooth connection logic
            st.info("Bluetooth connection feature will be implemented with system-specific libraries.")
        
        st.divider()
        
        # Statistics
        st.subheader("📊 Statistics")
        st.metric("Total Predictions", len(st.session_state.prediction_history))
        if st.session_state.prediction_history:
            recent_prediction = st.session_state.prediction_history[-1]
            st.metric("Last Prediction", recent_prediction['prediction'], f"{recent_prediction['confidence']:.1f}%")
    
    # Main content tabs
    tab1, tab2, tab3, tab4 = st.tabs(["🎵 Audio Analysis", "📡 Bluetooth Receiver", "📊 Analytics", "ℹ️ About"])
    
    with tab1:
        st.header("Audio File Analysis")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            # File upload
            uploaded_file = st.file_uploader(
                "Upload a .wav stethoscope recording",
                type=["wav"],
                help="Select a WAV file recorded with your smart stethoscope"
            )
            
            if uploaded_file is not None:
                # Save uploaded file temporarily
                with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp_file:
                    tmp_file.write(uploaded_file.read())
                    tmp_path = tmp_file.name
                
                # Display audio player
                st.audio(uploaded_file, format="audio/wav")
                
                # Load and display audio info
                audio_data, sr = librosa.load(tmp_path, sr=SAMPLE_RATE)
                duration = len(audio_data) / sr
                
                st.info(f"📊 **Audio Info:** Duration: {duration:.2f}s | Sample Rate: {sr}Hz | Samples: {len(audio_data)}")
                
                # Analysis button
                if st.button("🔍 Analyze Recording", type="primary", use_container_width=True):
                    with st.spinner("Analyzing the audio recording..."):
                        prediction, confidence = predict_lung_disease(tmp_path)
                        
                        if prediction:
                            # Store prediction
                            prediction_record = {
                                'timestamp': datetime.now(),
                                'prediction': prediction,
                                'confidence': confidence * 100,
                                'filename': uploaded_file.name
                            }
                            st.session_state.prediction_history.append(prediction_record)
                            
                            # Display result
                            confidence_color = "🟢" if confidence > 0.8 else "🟡" if confidence > 0.6 else "🔴"
                            
                            st.markdown(f"""
                            <div class="prediction-box">
                                <h2>🎯 Analysis Result</h2>
                                <h1>{prediction}</h1>
                                <h3>{confidence_color} Confidence: {confidence*100:.1f}%</h3>
                            </div>
                            """, unsafe_allow_html=True)
                            
                            # Show confidence for all classes
                            if st.session_state.model:
                                embeddings = extract_yamnet_embeddings(tmp_path)
                                if embeddings is not None:
                                    predictions = st.session_state.model.predict(embeddings)
                                    avg_pred = np.mean(predictions, axis=0)
                                    
                                    # Create confidence chart
                                    confidence_df = pd.DataFrame({
                                        'Disease': CLASS_NAMES,
                                        'Confidence': avg_pred * 100
                                    })
                                    
                                    fig = px.bar(
                                        confidence_df,
                                        x='Disease',
                                        y='Confidence',
                                        title="Confidence Scores for All Classes",
                                        color='Confidence',
                                        color_continuous_scale='RdYlBu_r'
                                    )
                                    fig.update_layout(height=400)
                                    st.plotly_chart(fig, use_container_width=True)
                        else:
                            st.error("Analysis failed. Please check if the model is loaded correctly.")
                
                # Audio visualization
                if st.checkbox("📈 Show Audio Visualization"):
                    with st.spinner("Generating visualization..."):
                        fig = create_audio_visualization(audio_data, sr)
                        st.plotly_chart(fig, use_container_width=True)
                
                # Cleanup
                os.unlink(tmp_path)
        
        with col2:
            st.subheader("💡 Tips")
            st.markdown("""
            **For best results:**
            - Use 5-second recordings
            - Ensure quiet environment
            - Place stethoscope firmly on chest
            - Use consistent pressure
            - Record during normal breathing
            """)
            
            st.subheader("🎯 Disease Classes")
            for i, disease in enumerate(CLASS_NAMES):
                if disease == "Healthy":
                    st.success(f"✅ {disease}")
                else:
                    st.warning(f"⚠️ {disease}")
    
    with tab2:
        st.header("Bluetooth Receiver")
        st.info("🚧 This section will show received files from your ESP32 Smart Stethoscope")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📡 Receiver Status")
            if st.button("🔄 Start Listening", type="primary"):
                st.success("Bluetooth receiver started (simulation)")
                st.info("Waiting for ESP32 to send audio files...")
        
        with col2:
            st.subheader("📁 Received Files")
            if st.session_state.received_files:
                for file_info in st.session_state.received_files:
                    st.write(f"📄 {file_info['name']} - {file_info['size']} bytes")
            else:
                st.write("No files received yet")
        
        # Instructions for ESP32
        st.subheader("📋 ESP32 Instructions")
        st.code("""
Send these commands to your ESP32 via Bluetooth:
• 'R' or 'r' - Start recording
• 'S' or 's' - Stop recording  
• 'T' or 't' - Transmit last recording
• 'L' or 'l' - List files
        """)
    
    with tab3:
        st.header("Analytics Dashboard")
        
        if st.session_state.prediction_history:
            df = pd.DataFrame(st.session_state.prediction_history)
            
            col1, col2 = st.columns(2)
            
            with col1:
                # Prediction distribution
                fig = px.pie(
                    df,
                    names='prediction',
                    title="Distribution of Predictions",
                    color_discrete_sequence=px.colors.qualitative.Set3
                )
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                # Confidence over time
                fig = px.line(
                    df,
                    x='timestamp',
                    y='confidence',
                    title="Confidence Scores Over Time",
                    markers=True
                )
                fig.update_layout(yaxis_title="Confidence (%)")
                st.plotly_chart(fig, use_container_width=True)
            
            # Recent predictions table
            st.subheader("📋 Recent Predictions")
            recent_df = df.tail(10).copy()
            recent_df['timestamp'] = recent_df['timestamp'].dt.strftime('%Y-%m-%d %H:%M:%S')
            st.dataframe(recent_df, use_container_width=True)
            
            # Export data
            if st.button("💾 Export Data"):
                csv = df.to_csv(index=False)
                st.download_button(
                    label="📥 Download CSV",
                    data=csv,
                    file_name=f"stethoscope_predictions_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv"
                )
        else:
            st.info("No prediction data available yet. Upload and analyze some audio files to see analytics.")
    
    with tab4:
        st.header("About Smart Stethoscope")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("🎯 Project Overview")
            st.markdown("""
            This Smart Stethoscope system combines:
            - **ESP32 microcontroller** for audio recording
            - **I2S microphone** for high-quality audio capture  
            - **Bluetooth communication** for wireless data transfer
            - **AI/ML models** for lung disease detection
            - **Streamlit web interface** for user interaction
            """)
            
            st.subheader("🧠 AI Models")
            st.markdown("""
            - **YAMNet**: Google's pre-trained audio classifier for feature extraction
            - **Transfer Learning**: Custom model trained on lung sound data
            - **Classes**: Bronchial, Asthma, COPD, Healthy, Pneumonia
            """)
        
        with col2:
            st.subheader("🔧 Hardware Setup")
            st.markdown("""
            **ESP32 Connections:**
            - VDD → 3.3V
            - GND → GND  
            - SD → GPIO32 (I2S_DATA)
            - SCK → GPIO14 (I2S_CLK)
            - WS → GPIO15 (I2S_WS)
            """)
            
            st.subheader("📱 Usage")
            st.markdown("""
            1. Power on ESP32 device
            2. Connect via Bluetooth
            3. Record lung sounds (5 seconds)
            4. Upload to this app for analysis
            5. View AI-powered diagnosis
            """)
        
        st.subheader("⚠️ Medical Disclaimer")
        st.warning("""
        This system is for educational and research purposes only. 
        It should not be used as a substitute for professional medical diagnosis or treatment. 
        Always consult with qualified healthcare professionals for medical decisions.
        """)
        
        st.subheader("👥 Credits")
        st.info("© 2024 SARS Innovation | Smart Stethoscope Project")

if __name__ == "__main__":
    main()



