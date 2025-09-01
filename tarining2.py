import os
import numpy as np
import tensorflow as tf
from tensorflow.keras import layers, models, regularizers
import matplotlib.pyplot as plt

# -------------------------------
# Load Dataset
# -------------------------------
print("📂 Loading dataset (X.npy, y.npy)...")
X = np.load("G:/Smart_stathoscope/features/X.npy")   # shape (1211,128,157)
y = np.load("G:/Smart_stathoscope/features/y.npy") # shape (1211,)

# Expand dims for CNN
X = np.expand_dims(X, -1)  # (1211, 128, 157, 1)

# Train-test split
from sklearn.model_selection import train_test_split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# -------------------------------
# Data Augmentation Functions
# -------------------------------
def spec_augment(spec, num_mask=2, freq_masking=0.15, time_masking=0.2):
    """Apply SpecAugment to mel-spectrogram"""
    spec = spec.copy()
    num_freqs, num_frames = spec.shape[:2]

    for _ in range(num_mask):
        # Frequency masking
        f = np.random.randint(0, int(freq_masking * num_freqs))
        f0 = np.random.randint(0, num_freqs - f)
        spec[f0:f0+f, :] = 0

        # Time masking
        t = np.random.randint(0, int(time_masking * num_frames))
        t0 = np.random.randint(0, num_frames - t)
        spec[:, t0:t0+t] = 0

    return spec

def augment_batch(batch, labels):
    augmented = []
    for spec in batch:
        if np.random.rand() < 0.5:  # random spec augment
            spec = spec_augment(spec.squeeze())[..., np.newaxis]
        if np.random.rand() < 0.3:  # add Gaussian noise
            spec = spec + np.random.normal(0, 0.05, spec.shape)
        augmented.append(spec.astype(np.float32))
    return np.array(augmented), labels

def set_shapes(x, y):
    x.set_shape([None, 128, 157, 1])   # restore static shape
    y.set_shape([None])                 # labels are 1D
    return x, y

# -------------------------------
# TensorFlow Dataset Pipeline
# -------------------------------
train_dataset = tf.data.Dataset.from_tensor_slices((X_train, y_train))
train_dataset = (
    train_dataset
    .shuffle(500)
    .batch(32)
    .map(lambda x, y: tf.numpy_function(augment_batch, [x, y], [tf.float32, tf.int64]),
         num_parallel_calls=tf.data.AUTOTUNE)
    .map(set_shapes)
    .prefetch(tf.data.AUTOTUNE)
)

test_dataset = tf.data.Dataset.from_tensor_slices((X_test, y_test)).batch(32).prefetch(tf.data.AUTOTUNE)

# -------------------------------
# CNN Model
# -------------------------------
def build_model(input_shape, num_classes):
    model = models.Sequential([
        layers.Input(shape=input_shape),

        layers.Conv2D(32, (3,3), activation='relu'),
        layers.BatchNormalization(),
        layers.MaxPooling2D((2,2)),
        layers.Dropout(0.3),

        layers.Conv2D(64, (3,3), activation='relu'),
        layers.BatchNormalization(),
        layers.MaxPooling2D((2,2)),
        layers.Dropout(0.4),

        layers.Conv2D(128, (3,3), activation='relu'),
        layers.BatchNormalization(),
        layers.MaxPooling2D((2,2)),
        layers.Dropout(0.5),

        layers.Flatten(),
        layers.Dense(128, activation='relu', kernel_regularizer=regularizers.l2(0.001)),
        layers.Dropout(0.5),
        layers.Dense(num_classes, activation='softmax')
    ])
    return model

num_classes = len(np.unique(y))
model = build_model((128, 157, 1), num_classes)

# Compile model
model.compile(optimizer=tf.keras.optimizers.Adam(1e-4),
              loss="sparse_categorical_crossentropy",
              metrics=["accuracy"])

# -------------------------------
# Train
# -------------------------------
history = model.fit(
    train_dataset,
    validation_data=test_dataset,
    epochs=50
)

# -------------------------------
# Evaluate
# -------------------------------
loss, acc = model.evaluate(test_dataset)
print(f"✅ Test Accuracy: {acc:.2f}")

# -------------------------------
# Save Model
# -------------------------------
model.save("final_cnn_model.keras")
print("💾 Model saved as final_cnn_model.keras")

# -------------------------------
# Plot Training Curves
# -------------------------------
plt.figure(figsize=(12,5))

# Accuracy plot
plt.subplot(1,2,1)
plt.plot(history.history['accuracy'], label='Train Acc')
plt.plot(history.history['val_accuracy'], label='Val Acc')
plt.title("Accuracy")
plt.legend()

# Loss plot
plt.subplot(1,2,2)
plt.plot(history.history['loss'], label='Train Loss')
plt.plot(history.history['val_loss'], label='Val Loss')
plt.title("Loss")
plt.legend()

plt.show()
