import sys
import numpy as np
import tensorflow as tf
import tensorflow_hub as hub
import librosa

# -----------------------
# Load trained model
# -----------------------
MODEL_PATH = "yamnet_transfer_model.keras"
model = tf.keras.models.load_model(MODEL_PATH)

# -----------------------
# Define CLASS NAMES
# ⚠️ Must match training order
# -----------------------
CLASS_NAMES = ["Bronchial", "asthma", "copd", "healthy", "pneumonia"]


# -----------------------
# Load YAMNet for embeddings
# -----------------------
yamnet_model = hub.load("https://tfhub.dev/google/yamnet/1")

def extract_yamnet_embeddings(wav_file):
    # Load audio
    waveform, sr = librosa.load(wav_file, sr=16000)  # resample to 16kHz
    waveform = waveform.astype(np.float32)

    # Run YAMNet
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

    # Print all class probabilities
    print("\n🔍 Class probabilities:")
    for i, p in enumerate(avg_pred):
        print(f"{CLASS_NAMES[i]}: {p:.2f}")

    # Final prediction
    predicted_class = CLASS_NAMES[np.argmax(avg_pred)]
    confidence = np.max(avg_pred)
    print(f"\n✅ Final Prediction: {predicted_class} ({confidence:.2f} confidence)")


# -----------------------
# Run from command line
# -----------------------
if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python pred.py <path_to_wav>")
    else:
        wav_file = sys.argv[1]
        predict_lung_disease(wav_file)
