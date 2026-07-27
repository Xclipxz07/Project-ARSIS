import json
import os

CONFIG_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'config.json')

def load_config():
    if not os.path.exists(CONFIG_PATH):
        raise FileNotFoundError(f"Configuration file not found at {CONFIG_PATH}")
    with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
        return json.load(f)

config_data = load_config()

# Export settings
THINKPAD_IP = config_data.get('network', {}).get('thinkpad_ip', '192.168.0.100')
MAC_IP = config_data.get('network', {}).get('mac_ip', '192.168.0.102')
LOCAL_HOST = config_data.get('network', {}).get('local_host', 'http://localhost:11434')

VISION_MODEL = config_data.get('models', {}).get('vision_model', 'gemma4:e2b')
WHISPER_MODEL = config_data.get('models', {}).get('whisper_model', 'base.en')

TTS_VOICE = config_data.get('voice', {}).get('tts_voice', 'en-US-EmmaNeural')
TTS_RATE = config_data.get('voice', {}).get('tts_rate', '+15%')
