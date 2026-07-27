import os
import time
import sys
import warnings

warnings.filterwarnings("ignore")

# Dependency installer check (optional, but good for portability)
try:
    from ollama import Client
    import speech_recognition as sr
except ImportError:
    print("[Arsis] Missing dependencies. Please run 'pip install -r requirements.txt'")
    sys.exit(1)

from src.config import THINKPAD_IP, MAC_IP, LOCAL_HOST, VISION_MODEL
from src.audio import arsis_talk, listen_to_voice, get_mic_list, set_mic_index
from src.vision import capture_camera, capture_screenshot
from src.tools import tool_map
from src.agent import (
    SYSTEM_PROMPT, CHAT_ONLY_PROMPT, is_action_request, 
    parse_xml_tool_calls, clean_args
)

local_client = Client(host=LOCAL_HOST)
remote_client = Client(host=f'http://{THINKPAD_IP}:11434')
remote_client2 = Client(host=f'http://{MAC_IP}:11434')

def main():
    print("="*50)
    print("          ARSIS INFRASTRUCTURE INITIALIZER          ")
    print("="*50)
    print("Select the computing core matrix for this session:")
    print(" [1] Local IdeaPad Core   (Runs locally on this laptop)")
    print(f" [2] Remote ThinkPad Cluster ({THINKPAD_IP})")
    print(f" [3] Mac core ({MAC_IP})")
    print("-"*50)
    
    while True:
        choice = input("Select core (1, 2, or 3) >> ").strip()
        if choice == "1":
            active_client = local_client
            location_tag = "[Local IdeaPad Matrix]"
            break
        elif choice == "2":
            active_client = remote_client
            location_tag = "[ThinkPad Server Matrix]"
            break
        elif choice == "3":
            active_client = remote_client2
            location_tag = "[MAC Server Matrix]"
            break
        else:
            print("Invalid input. Please select 1, 2, or 3.")
            
    print("\nSelect the audio input sensor (Microphone):")
    valid_mics = get_mic_list()
    for idx, name in valid_mics:
        print(f" [{idx}] {name}")
    print("Press Enter to use Default Microphone.")
    print("-"*50)
    
    while True:
        mic_choice = input("Select mic index >> ").strip()
        if mic_choice == "":
            set_mic_index(None)
            print("Using system default microphone.")
            break
        try:
            idx = int(mic_choice)
            if any(i == idx for i, _ in valid_mics):
                set_mic_index(idx)
                print(f"Activated Microphone ID: {idx}")
                break
            else:
                print("Index out of range or invalid.")
        except ValueError:
            print("Invalid input. Enter a number or press Enter.")
            
    print(f"\n{location_tag} Selected. Initializing links...")
    print("Interface Mode: Type text directly OR hit Enter to use Voice.")
    print("Say 'conversation mode' to go completely hands-free.")
    print("="*50)
    arsis_talk("Systems online. Core connection established.")
    
    current_mode = "chat"
    conversation_history = []
    MAX_HISTORY = 10
    
    while True:
        user_command = ""
        
        if current_mode == "chat":
            print("\n" + "-"*30)
            user_input = input("sir (chat) >> ").strip()
            
            if user_input == "":
                print("[Listening...]")
                user_command = listen_to_voice()
            else:
                user_command = user_input
                
        elif current_mode == "conversation":
            print("\n[Conversation Mode Active - Speak Freely...]")
            user_command = listen_to_voice(timeout_duration=8)
            if not user_command:
                continue
                
        if any(word in user_command.lower() for word in ["goodbye", "power down", "shut down"]):
            arsis_talk("Powering down interfaces. Goodbye, sir.")
            time.sleep(1.5)
            break
            
        if "conversation mode" in user_command.lower() or "voice mode" in user_command.lower():
            current_mode = "conversation"
            print("\n>>> Switching to continuous Conversation Mode.")
            arsis_talk("Switching to conversation mode. I am fully listening, sir.")
            continue
        elif "chat mode" in user_command.lower() or "text mode" in user_command.lower():
            current_mode = "chat"
            print("\n>>> Switching to Chat Mode.")
            arsis_talk("Switching to chat mode. Standing by for text interface.")
            continue
            
        if not user_command:
            continue
            
        image_bytes = None
        if any(word in user_command.lower() for word in ["look at this", "see me", "camera", "webcam"]):
            image_bytes = capture_camera()
        elif any(word in user_command.lower() for word in ["screen", "solve", "screenshot", "pdf", "this code"]):
            image_bytes = capture_screenshot()
            
        try:
            user_message = {'role': 'user', 'content': user_command}
            if image_bytes:
                user_message['images'] = [image_bytes]
                
            if is_action_request(user_command):
                active_prompt = SYSTEM_PROMPT
                use_tools = True
                print("[Mode: Action]", end=" ")
            else:
                active_prompt = CHAT_ONLY_PROMPT
                use_tools = False
                print("[Mode: Chat]", end=" ")
                
            messages = [{'role': 'system', 'content': active_prompt}] + conversation_history + [user_message]
            print("\nARSIS: ", end="", flush=True)
            
            if not use_tools:
                response = active_client.chat(model=VISION_MODEL, messages=messages)
                reply_text = response.get('message', {}).get('content', '')
                if reply_text:
                    print(reply_text)
                    arsis_talk(reply_text)
                else:
                    print("(No response)")
                conversation_history.append({'role': 'user', 'content': user_command})
                conversation_history.append({'role': 'assistant', 'content': reply_text or ''})
                while len(conversation_history) > MAX_HISTORY * 2:
                    conversation_history.pop(0)
                print()
                continue
                
            MAX_TOOL_CALLS = 5
            tool_calls_count = 0
            while True:
                response = active_client.chat(model=VISION_MODEL, messages=messages)
                reply_text = response.get('message', {}).get('content', '')
                
                tool_calls = parse_xml_tool_calls(reply_text)
                
                if not tool_calls:
                    if reply_text:
                        print(reply_text)
                        arsis_talk(reply_text)
                    else:
                        print("(No verbal response)")
                    conversation_history.append({'role': 'user', 'content': user_command})
                    conversation_history.append({'role': 'assistant', 'content': reply_text or ''})
                    while len(conversation_history) > MAX_HISTORY * 2:
                        conversation_history.pop(0)
                    print()
                    break
                    
                tool_calls_count += len(tool_calls)
                if tool_calls_count > MAX_TOOL_CALLS:
                    print("\n[Arsis Matrix]: Maximum tool call limit reached. Breaking loop to prevent hallucination.")
                    break
                    
                results_str = ""
                for tool_call in tool_calls:
                    func_name = tool_call['name']
                    func_args = clean_args(func_name, tool_call['arguments'])
                    
                    print(f"\n[Arsis Tool Call]: Executing {func_name}({func_args})...")
                    
                    func = tool_map.get(func_name)
                    if func:
                        try:
                            result = func(**func_args)
                        except Exception as err:
                            result = f"Error executing tool: {err}"
                    else:
                        result = f"Error: Tool '{func_name}' is not defined."
                    
                    print(f"[Arsis Tool Result]: {result}\n")
                    results_str += f"[Tool Result for '{func_name}']: {result}\n"
                    
                messages.append({'role': 'assistant', 'content': reply_text})
                messages.append({'role': 'system', 'content': f"TOOL RESULTS:\n{results_str}\nProceed to output the next action or final response."})
                
        except Exception as e:
            print(f"\n[System Error]: Communication with Arsis core failed: {e}")

if __name__ == "__main__":
    main()
