import sounddevice as sd
import soundfile as sf
import speech_recognition as sr
import numpy as np
import time

import sounddevice as sd
import soundfile as sf
import speech_recognition as sr
import numpy as np
import time
from collections import deque
from config import logger

def listen(status_callback=None, amplitude_callback=None):
    samplerate = 16000
    chunk_size = 1024
    silence_limit = 1.5
    max_duration = 15
    pre_roll_duration = 0.5 # Seconds of audio to keep BEFORE detection
    
    # Pre-calculate count of chunks for pre-roll
    pre_roll_chunks = int((pre_roll_duration * samplerate) / chunk_size)
    rolling_buffer = deque(maxlen=pre_roll_chunks)

    if status_callback: status_callback("calibrating")
    print("Talis: Calibrating microphone...")
    ambient_noise_samples = []
    
    try:
        with sd.InputStream(samplerate=samplerate, channels=1, dtype='int16') as stream:
            # 1. Calibration phase (0.5s)
            for _ in range(int(0.5 * samplerate / chunk_size)):
                data, _ = stream.read(chunk_size)
                ambient_noise_samples.append(np.sqrt(np.mean(data.astype(np.float64)**2)))
            
            avg_noise = np.mean(ambient_noise_samples)
            # Dramatically lower floor (60) for quiet mics, threshold is 1.2x ambient
            threshold = max(60, avg_noise * 1.2)
            logger.info(f"Mic Calibrated. Ambient: {avg_noise:.1f}, Threshold set to: {threshold:.1f}")
            
            if status_callback: status_callback("listening")
            print("Talis: Listening...")
            recorded_chunks = []
            voice_detected = False
            last_voice_time = time.time()
            start_time = time.time()
 
            while True:
                # 🟢 Check for GUI Injection (macros/manual text)
                from gui.signals import talis_signals
                try:
                    injected_command = talis_signals.command_queue.get_nowait()
                    if injected_command:
                        logger.info(f"GUI Command Injected: {injected_command}")
                        return injected_command
                except Exception:
                    pass

                data, overflowed = stream.read(chunk_size)
                # Use float64 to prevent overflow during squaring
                rms = np.sqrt(np.mean(data.astype(np.float64)**2))
                current_time = time.time()

                # Send real-time amplitude for GUI (normalized)
                if amplitude_callback:
                    # Map RMS (approx 0-2000) to 0.0-1.0
                    norm_amp = min(1.0, rms / 1500.0)
                    amplitude_callback(norm_amp)

                if not voice_detected:
                    rolling_buffer.append(data)
                    if rms > threshold:
                        logger.info(f"VOICE TRIGGERED! Level: {rms:.1f} (Threshold: {threshold:.1f})")
                        voice_detected = True
                        recorded_chunks.extend(list(rolling_buffer))
                        last_voice_time = current_time
                    elif current_time - start_time > 5.0:
                        logger.info(f"Timing out. Max RMS seen: {rms:.1f}")
                        return ""
                else:
                    recorded_chunks.append(data)
                    if rms > threshold:
                        last_voice_time = current_time
                    
                    if current_time - last_voice_time > silence_limit:
                        logger.info("Silence detected. Stopping.")
                        break

                if current_time - start_time > max_duration:
                    logger.info("Max session duration reached.")
                    break

        # Save and recognize
        if not recorded_chunks:
            return ""
            
        audio_data = np.concatenate(recorded_chunks, axis=0)
        sf.write("temp.wav", audio_data, samplerate)

        recognizer = sr.Recognizer()
        with sr.AudioFile("temp.wav") as source:
            audio_obj = recognizer.record(source)
        
        command = recognizer.recognize_google(audio_obj)
        print("You:", command)
        
        # Phonetic Normalization
        T_VARIANTS = ["dallas", "tell us", "taslis", "alice", "tally", "talis", "telus", "tell is", "tailors"]
        
        words = []
        for w in command.split():
            clean_w = w.strip(".,?!").lower()
            if clean_w in T_VARIANTS:
                words.append("talis")
            elif clean_w == "high":
                words.append("hi")
            else:
                words.append(w)
                
        return " ".join(words)

    except Exception as e:
        logger.error(f"Listener Error: {e}")
        return ""

# Need logger for the info messages
from config import logger
