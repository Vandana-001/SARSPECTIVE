import serial
import wave
import numpy as np

# Open ESP32 serial
ser = serial.Serial("COM3", 115200)  # change COM3 to your ESP32 port

SAMPLE_RATE = 16000
DURATION = 5  # seconds
NUM_SAMPLES = SAMPLE_RATE * DURATION

print("🎤 Recording from ESP32...")
raw_data = []

while len(raw_data) < NUM_SAMPLES:
    if ser.in_waiting > 0:
        try:
            val = int(ser.readline().decode().strip())
            raw_data.append(val)
        except:
            pass

print("✅ Finished recording")

# Convert to int16
audio = np.array(raw_data, dtype=np.int16)

# Save as WAV
with wave.open("esp32_audio.wav", "wb") as wf:
    wf.setnchannels(1)  # mono
    wf.setsampwidth(2)  # 16-bit
    wf.setframerate(SAMPLE_RATE)
    wf.writeframes(audio.tobytes())

print("✅ Saved as esp32_audio.wav")
