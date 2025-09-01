import numpy as np
import wave
import struct

def create_test_wav():
    # Parameters for WAV file
    sample_rate = 16000
    duration = 3
    frequency = 440
    
    # Generate samples
    samples = np.sin(2*np.pi*frequency*np.linspace(0, duration, duration*sample_rate))
    samples = (samples * 32767).astype(np.int16)
    
    # Write WAV file
    output_path = 'received_audio/test.wav'
    with wave.open(output_path, 'w') as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        for sample in samples:
            wav_file.writeframes(struct.pack('h', sample))
    
    print(f"✅ Created test WAV file: {output_path}")

if __name__ == "__main__":
    create_test_wav()