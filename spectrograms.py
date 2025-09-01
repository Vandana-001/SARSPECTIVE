import os
import librosa
import numpy as np
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split

# Paths
DATASET_DIR = r"G:\Smart_stathoscope\archive (2)\Asthma Detection Dataset Version 2\Asthma Detection Dataset Version 2"  # <-- change to your unzipped dataset path
OUTPUT_DIR = r"G:\asthma_spectrograms"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Parameters
SAMPLE_RATE = 16000
N_MELS = 128
DURATION = 5  # seconds
SAMPLES_PER_TRACK = SAMPLE_RATE * DURATION

# Helper: Save mel-spectrogram as numpy array
def extract_mel(file_path):
    y, sr = librosa.load(file_path, sr=SAMPLE_RATE)
    
    # Pad / Trim to fixed length
    if len(y) < SAMPLES_PER_TRACK:
        y = np.pad(y, (0, SAMPLES_PER_TRACK - len(y)))
    else:
        y = y[:SAMPLES_PER_TRACK]
    
    # Mel-Spectrogram
    mel = librosa.feature.melspectrogram(y=y, sr=sr, n_mels=N_MELS)
    mel_db = librosa.power_to_db(mel, ref=np.max)
    
    return mel_db

# Loop through dataset
X, y = [], []
label_map = {}  # map class names to numbers
label_counter = 0

for root, dirs, files in os.walk(DATASET_DIR):
    if files:
        class_name = os.path.basename(root)
        if class_name not in label_map:
            label_map[class_name] = label_counter
            label_counter += 1
        
        for f in files:
            if f.endswith(".wav"):
                file_path = os.path.join(root, f)
                mel_db = extract_mel(file_path)
                
                X.append(mel_db)
                y.append(label_map[class_name])

X = np.array(X)
y = np.array(y)

print("✅ Mel-Spectrograms extracted:", X.shape, y.shape)
print("Class mapping:", label_map)


# Folder to save processed features
os.makedirs("features", exist_ok=True)

# Save arrays
np.save("features/X.npy", X)
np.save("features/y.npy", y)

print("✅ Features saved in: features/")
print("   - features/X.npy")
print("   - features/y.npy")
