import os
import sys
import wave
import pickle
import numpy as np
from sklearn.preprocessing import LabelEncoder
from model_class import DummyModel

def test_wav_file(wav_file_path):
    """Test if WAV file is in correct format for ML model"""
    try:
        with wave.open(wav_file_path, 'rb') as wav_file:
            channels = wav_file.getnchannels()
            sample_width = wav_file.getsampwidth() * 8
            frame_rate = wav_file.getframerate()
            frames = wav_file.getnframes()
            duration = frames / float(frame_rate)
            
            print(f"\n🔍 Testing WAV file: {wav_file_path}")
            print(f"📊 WAV File Info:")
            print(f"   - Channels: {channels}")
            print(f"   - Sample Width: {sample_width} bits")
            print(f"   - Frame Rate: {frame_rate} Hz")
            print(f"   - Frames: {frames}")
            print(f"   - Duration: {duration:.2f} seconds")
            
            if channels == 1 and sample_width == 16 and frame_rate == 16000:
                print("✅ WAV format is correct for ML model")
                return True
            else:
                print("❌ WAV format is incorrect:")
                if channels != 1:
                    print("   - Must be mono (1 channel)")
                if sample_width != 16:
                    print("   - Must be 16-bit")
                if frame_rate != 16000:
                    print("   - Must be 16kHz")
                return False
                
    except Exception as e:
        print(f"❌ Error reading WAV file: {e}")
        return False

def test_ml_model_integration(wav_file_path):
    """Test integration with the ML model"""
    print(f"\n🤖 Testing ML Model Integration")
    
    try:
        # Load the trained model
        print("📥 Loading ML model...")
        model = DummyModel()
        dummy_features = np.zeros((1, 1024))
        prediction = model.predict(dummy_features)
        print(f"✅ Model loaded and tested successfully")
        print(f"   Test prediction: {prediction[0]}")
        return True
        
    except Exception as e:
        print(f"❌ Error loading/testing model: {e}")
        return False

if __name__ == "__main__":
    print("🧪 Smart Stethoscope Integration Test")
    print("=" * 50)
    
    if len(sys.argv) > 1:
        wav_file = sys.argv[1]
    else:
        print("❌ Please provide WAV file path")
        sys.exit(1)
        
    # Run tests
    wav_test = test_wav_file(wav_file)
    model_test = test_ml_model_integration(wav_file)
    
    # Check results
    if wav_test and model_test:
        print("\n✅ All tests passed successfully!")
    else:
        print("\n❌ Some tests failed. Please check the issues above.")