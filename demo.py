import sys
import numpy as np
import tensorflow as tf
import tensorflow_hub as hub
import librosa
import requests

# -----------------------
# ESP32 CONFIG
# -----------------------
ESP32_IP = "http://192.168.1.100"   # ⚠️ replace with your ESP32 IP

def get_audio_from_esp32(save_as="esp32_lung.wav"):
    """Fetch audio file from ESP32 web server"""
    url = f"{ESP32_IP}/audio"
    print(f"📡 Fetching audio from {url} ...")
    r = requests.get(url)
    if r.status_code == 200:
        with open(save_as, "wb") as f:
            f.write(r.content)
        print(f"✅ Saved audio as {save_as}")
        return save_as
    else:
        raise Exception(f"Failed to fetch audio, status {r.status_code}")


# -----------------------
# Load trained model
# -----------------------
MODEL_PATH = "yamnet_transfer_model.keras"
print("🔄 Loading trained model...")
model = tf.keras.models.load_model(MODEL_PATH)

# -----------------------
# Define CLASS NAMES
# ⚠️ Must match training order
# -----------------------
CLASS_NAMES = ["Bronchial", "asthma", "copd", "healthy", "pneumonia"]

# -----------------------
# Load YAMNet for embeddings
# -----------------------
print("🔄 Loading YAMNet from TF Hub...")
yamnet_model = hub.load("https://tfhub.dev/google/yamnet/1")

def extract_yamnet_embeddings(wav_file):
    """Extract embeddings using YAMNet"""
    waveform, sr = librosa.load(wav_file, sr=16000)  # resample to 16kHz
    waveform = waveform.astype(np.float32)

    scores, embeddings, spectrogram = yamnet_model(waveform)
    return embeddings.numpy()  # shape: (frames, 1024)


# -----------------------
# Prediction function
# -----------------------
def predict_lung_disease(wav_file):
    embeddings = extract_yamnet_embeddings(wav_file)
    predictions = model.predict(embeddings)

    # Average across frames
    avg_pred = np.mean(predictions, axis=0)

    results = {CLASS_NAMES[i]: float(avg_pred[i]) for i in range(len(CLASS_NAMES))}
    predicted_class = CLASS_NAMES[np.argmax(avg_pred)]
    confidence = float(np.max(avg_pred))

    # Print for CLI
    print("\n🔍 Class probabilities:")
    for cls, prob in results.items():
        print(f"{cls}: {prob:.2f}")
    print(f"\n✅ Final Prediction: {predicted_class} ({confidence:.2f} confidence)")

    return predicted_class, confidence, results


# -----------------------
# Run from command line
# -----------------------
if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("⚡ No file provided, fetching from ESP32...")
        wav_file = get_audio_from_esp32()
    else:
        wav_file = sys.argv[1]

    predict_lung_disease(wav_file)
