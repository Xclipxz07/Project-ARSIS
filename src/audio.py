import os
import time
import asyncio
import pygame
import speech_recognition as sr
import edge_tts
from faster_whisper import WhisperModel
from src.config import WHISPER_MODEL, TTS_VOICE, TTS_RATE

# Initialize Audio Mixer for clean media playback
pygame.mixer.init()

# Initialize Speech Recognizer globally
recognizer = sr.Recognizer()
recognizer.dynamic_energy_threshold = False
recognizer.energy_threshold = 200
recognizer.pause_threshold = 1.5
recognizer.phrase_threshold = 0.2

print("[Arsis Audio]: Loading Whisper voice model...")
whisper_model = WhisperModel(WHISPER_MODEL, device="cpu", compute_type="int8")

# Global variable for chosen microphone index
mic_index = None

def set_mic_index(idx):
    global mic_index
    mic_index = idx

def get_mic_list():
    mics_list = sr.Microphone.list_microphone_names()
    valid_mics = []
    for idx, name in enumerate(mics_list):
        if "output" not in name.lower() and "speaker" not in name.lower() and "headphones" not in name.lower():
            valid_mics.append((idx, name))
    return valid_mics

def arsis_talk(text):
    """Generates and plays crystal-clear, natural neural speech using Edge-TTS."""
    if not text.strip():
        return
        
    output_file = "output.mp3"
    
    async def amain():
        communicate = edge_tts.Communicate(text, TTS_VOICE, rate=TTS_RATE)
        await communicate.save(output_file)
        
    asyncio.run(amain())
    
    pygame.mixer.music.load(output_file)
    pygame.mixer.music.play()
    while pygame.mixer.music.get_busy():
        time.sleep(0.05)
    pygame.mixer.music.unload()
    
    try:
        os.remove(output_file)
    except Exception:
        pass

def listen_to_voice(timeout_duration=6):
    """Upgraded acoustic layer."""
    global recognizer, mic_index
    with sr.Microphone(device_index=mic_index) as source:
        try:
            recognizer.adjust_for_ambient_noise(source, duration=0.3)
            
            if recognizer.energy_threshold < 150:
                recognizer.energy_threshold = 150
            elif recognizer.energy_threshold > 800:
                recognizer.energy_threshold = 300
                
            print(f"[Microphone Active - Speak Now] (Sensitivity Level/Threshold: {int(recognizer.energy_threshold)})")
            
            audio = recognizer.listen(source, timeout=timeout_duration, phrase_time_limit=15)
            
            import tempfile
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
                f.write(audio.get_wav_data())
                temp_path = f.name
                
            segments, info = whisper_model.transcribe(temp_path, beam_size=5)
            text = " ".join([segment.text for segment in segments]).strip()
            os.remove(temp_path)
            
            print(f"Voice Input: {text}")
            return text
        except sr.WaitTimeoutError:
            print("[Acoustic Ear]: Listening timed out (no speech detected).")
            return ""
        except Exception as e:
            print(f"[Acoustic Ear]: Unexpected audio pipeline error: {e}")
            return ""
