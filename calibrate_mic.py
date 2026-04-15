import sounddevice as sd
import numpy as np
import time

def calibrate():
    samplerate = 16000
    chunk_size = 1024
    print("Microphone Calibration Utility")
    print("------------------------------")
    print("I will sample your microphone for 5 seconds.")
    print("Please stay silent for the first 2 seconds, then speak normally.")
    print("------------------------------\n")
    
    time.sleep(1)
    
    with sd.InputStream(samplerate=samplerate, channels=1, dtype='int16') as stream:
        for i in range(50): # ~5 seconds at 100ms chunks
            data, _ = stream.read(chunk_size)
            rms = np.sqrt(np.mean(data**2))
            label = "SILENT" if i < 20 else "SPEAKING"
            print(f"[{label}] Sample {i+1}: RMS = {rms:.2f}")
            time.sleep(0.1)

if __name__ == "__main__":
    try:
        calibrate()
    except Exception as e:
        print(f"Error: {e}")
