import streamlit as st
import numpy as np
import tensorflow as tf
import tensorflow_hub as hub
import librosa
import tempfile

# -----------------------
# Load trained model
# -----------------------
MODEL_PATH = "yamnet_transfer_model.keras"
model = tf.keras.models.load_model(MODEL_PATH)

# -----------------------
# Define CLASS NAMES
# -----------------------
CLASS_NAMES = ["Bronchial", "Asthma", "COPD", "Healthy", "Pneumonia"]

# -----------------------
# Load YAMNet
# -----------------------
yamnet_model = hub.load("https://tfhub.dev/google/yamnet/1")

def extract_yamnet_embeddings(wav_file):
    waveform, sr = librosa.load(wav_file, sr=16000)
    waveform = waveform.astype(np.float32)
    scores, embeddings, spectrogram = yamnet_model(waveform)
    return embeddings.numpy()

def predict_lung_disease(wav_file):
    embeddings = extract_yamnet_embeddings(wav_file)
    predictions = model.predict(embeddings)
    avg_pred = np.mean(predictions, axis=0)
    predicted_class = CLASS_NAMES[np.argmax(avg_pred)]
    confidence = np.max(avg_pred)
    return predicted_class, confidence

# -----------------------
# Streamlit UI
# -----------------------
st.set_page_config(page_title="Lung Disease Detection", layout="centered")

st.markdown(
    """
    <style>
    .title {
        font-size:38px;
        font-weight:700;
        text-align:center;
        color:#222;
        margin-bottom:10px;
    }
    .subtitle {
        font-size:18px;
        text-align:center;
        color:#555;
        margin-bottom:30px;
    }
    footer {visibility: hidden;}
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown('<div class="title">🫁 Lung Disease Detection</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="subtitle">Upload a <b>.wav</b> stethoscope recording and get an AI-based prediction.</div>',
    unsafe_allow_html=True
)

uploaded_file = st.file_uploader("Drag and drop a .wav file here", type=["wav"])

if uploaded_file is not None:
    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp_file:
        tmp_file.write(uploaded_file.read())
        tmp_path = tmp_file.name

    st.audio(uploaded_file, format="audio/wav")

    if st.button("🔍 Analyze Recording", use_container_width=True):
        with st.spinner("Analyzing the audio..."):
            predicted_class, confidence = predict_lung_disease(tmp_path)

        st.success(f"✅ **Prediction: {predicted_class}**  \n(Confidence: {confidence*100:.2f})")

# Footer
st.markdown(
    """
    <div style="text-align:center; margin-top:50px; font-size:14px; color:#999;">
    © 2025 | <b>SARS Innovation</b> | Powered by AI
    </div>
    """,
    unsafe_allow_html=True,
)
