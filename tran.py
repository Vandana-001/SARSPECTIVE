import os
import numpy as np
import tensorflow as tf
import tensorflow_hub as hub
import librosa
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from tensorflow.keras import layers, models

# ✅ Fix Windows path using raw string
data_dir = r"G:\Smart_stathoscope\archive (2)\Asthma Detection Dataset Version 2\Asthma Detection Dataset Version 2"

# ✅ Scan dataset
def load_audio_files(data_dir, sr=16000):
    file_paths, labels = [], []
    for root, dirs, files in os.walk(data_dir):
        for file in files:
            if file.endswith(".wav") or file.endswith(".mp3"):
                file_paths.append(os.path.join(root, file))
                labels.append(os.path.basename(root))  # folder name = label
    return file_paths, labels

file_paths, labels = load_audio_files(data_dir)
print(f"✅ Found {len(file_paths)} audio files")

if len(file_paths) == 0:
    raise ValueError("❌ No audio files found. Check your dataset path!")

# ✅ Label encoding
encoder = LabelEncoder()
y = encoder.fit_transform(labels)
num_classes = len(np.unique(y))
print(f"✅ Classes: {encoder.classes_}")

# ✅ Load YAMNet
yamnet_model_handle = "https://tfhub.dev/google/yamnet/1"
yamnet_model = hub.load(yamnet_model_handle)
print("✅ YAMNet loaded")

# ✅ Extract embeddings from YAMNet
def extract_embedding(file_path, sr=16000):
    try:
        wav, sr = librosa.load(file_path, sr=sr, mono=True)
        waveform = tf.convert_to_tensor(wav, dtype=tf.float32)
        scores, embeddings, spectrogram = yamnet_model(waveform)
        return np.mean(embeddings.numpy(), axis=0)  # average embeddings
    except Exception as e:
        print(f"⚠️ Error processing {file_path}: {e}")
        return None

X = []
for fp in file_paths:
    emb = extract_embedding(fp)
    if emb is not None:
        X.append(emb)

X = np.array(X)
y = y[:len(X)]  # align labels with successful embeddings
print(f"✅ Extracted embeddings: {X.shape}")

# ✅ Train/Test split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# ✅ Simple classifier on top of YamNet embeddings
model = models.Sequential([
    layers.Input(shape=(X.shape[1],)),
    layers.Dense(256, activation="relu"),
    layers.Dropout(0.5),
    layers.Dense(128, activation="relu"),
    layers.Dropout(0.3),
    layers.Dense(num_classes, activation="softmax")
])

model.compile(optimizer="adam",
              loss="sparse_categorical_crossentropy",
              metrics=["accuracy"])

# ✅ Train model
history = model.fit(
    X_train, y_train,
    validation_data=(X_test, y_test),
    epochs=30,
    batch_size=32
)

# ✅ Evaluate
test_loss, test_acc = model.evaluate(X_test, y_test)
print(f"✅ Test Accuracy: {test_acc:.2f}")

# ✅ Save final model
model.save("yamnet_transfer_model.keras")
print("💾 Model saved as yamnet_transfer_model.keras")
