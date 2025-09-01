import os
import tensorflow as tf

# Change this to your dataset path used during training
DATASET_DIR = r"G:\Smart_stathoscope\archive (2)\Asthma Detection Dataset Version 2\Asthma Detection Dataset Version 2"

# Load dataset (just for label order)
dataset = tf.keras.utils.audio_dataset_from_directory(
    DATASET_DIR,
    batch_size=1,
    output_sequence_length=16000,
    labels="inferred"
)

# Get class names
class_names = dataset.class_names
print("\n✅ Training Class Order:")
for i, c in enumerate(class_names):
    print(f"{i}: {c}")
