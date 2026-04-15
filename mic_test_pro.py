import sounddevice as sd
import numpy as np
import time

def test_all_mics():
    print("Talis: Advanced Microphone Diagnostic")
    print("-------------------------------------")
    devices = sd.query_devices()
    input_devices = [d for d in devices if d['max_input_channels'] > 0]
    
    if not input_devices:
        print("ERROR: No input devices found!")
        return

    print(f"Found {len(input_devices)} input devices. Monitoring live levels for 5 seconds...\n")
    print(f"{'ID':<4} {'Name':<40} {'Live RMS Value'}")
    print("-" * 65)

    samplerate = 16000
    chunk_size = 1024

    # We will sample each device for 1 second
    for dev in input_devices:
        dev_id = dev['index']
        name = dev['name'][:38]
        try:
            with sd.InputStream(device=dev_id, samplerate=samplerate, channels=1, dtype='int16') as stream:
                # Read 5 chunks to get an average
                levels = []
                for _ in range(5):
                    data, _ = stream.read(chunk_size)
                    rms = np.sqrt(np.mean(data.astype(np.float64)**2))
                    levels.append(rms)
                avg_rms = np.mean(levels)
                print(f"{dev_id:<4} {name:<40} {avg_rms:.2f}")
        except Exception as e:
            print(f"{dev_id:<4} {name:<40} Error: {str(e)[:15]}...")

if __name__ == "__main__":
    test_all_mics()
