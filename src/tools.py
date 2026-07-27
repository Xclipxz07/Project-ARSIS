import os
import sys
import subprocess
import time
import shutil
import glob
import psutil
import requests
import pyautogui
from bs4 import BeautifulSoup
from ddgs import DDGS
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from src.audio import arsis_talk

pyautogui.FAILSAFE = True

def web_search(query: str) -> str:
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=5))
            if not results:
                return "No search results found."
            formatted = []
            for r in results:
                formatted.append(f"Title: {r['title']}\nURL: {r['href']}\nSnippet: {r['body']}\n")
            return "\n".join(formatted)
    except Exception as e:
        return f"Error executing web search: {e}"

def web_scrape(url: str) -> str:
    try:
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        for script in soup(["script", "style"]):
            script.extract()
        text = soup.get_text()
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        clean_text = '\n'.join(chunk for chunk in chunks if chunk)
        return clean_text[:4000]
    except Exception as e:
        return f"Error scraping web page: {e}"

def system_status() -> str:
    try:
        import platform
        cpu_usage = psutil.cpu_percent(interval=0.5)
        cpu_cores = psutil.cpu_count(logical=True)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        battery = psutil.sensors_battery()
        
        status = [
            f"Operating System: {platform.system()} {platform.release()}",
            f"CPU Usage: {cpu_usage}% ({cpu_cores} logical cores)",
            f"RAM Usage: {memory.percent}% ({memory.used // (1024**2)}MB / {memory.total // (1024**2)}MB)",
            f"Disk Usage: {disk.percent}% ({disk.used // (1024**3)}GB / {disk.total // (1024**3)}GB)"
        ]
        if battery:
            status.append(f"Battery Level: {battery.percent}% {'(Charging)' if battery.power_plugged else '(Discharging)'}")
        else:
            status.append("Battery Level: N/A (Desktop or plugged in)")
        return "\n".join(status)
    except Exception as e:
        return f"Error retrieving system status: {e}"

def desktop_info() -> str:
    try:
        w, h = pyautogui.size()
        x, y = pyautogui.position()
        return f"Screen Resolution: {w}x{h}\nCurrent Mouse Position: X={x}, Y={y}"
    except Exception as e:
        return f"Error retrieving desktop info: {e}"

def desktop_click(x: int, y: int, clicks: int = 1, button: str = 'left') -> str:
    try:
        pyautogui.click(x=x, y=y, clicks=clicks, button=button)
        return f"Clicked at ({x}, {y}) using {button} button {clicks} time(s)."
    except Exception as e:
        return f"Error clicking at coordinates: {e}"

def desktop_write(text: str, interval: float = 0.05) -> str:
    try:
        pyautogui.write(text, interval=interval)
        return f"Typed text: '{text}'"
    except Exception as e:
        return f"Error typing text: {e}"

def desktop_press_key(key: str) -> str:
    try:
        pyautogui.press(key)
        return f"Pressed key: '{key}'"
    except Exception as e:
        return f"Error pressing key: {e}"

def open_folder(path: str) -> str:
    try:
        if sys.platform == "darwin":
            subprocess.Popen(['open', path])
        else:
            os.startfile(path)
        return f"Successfully opened: {path}"
    except Exception as e:
        return f"Error opening path: {e}"

def open_application(name: str) -> str:
    try:
        app_map = {
            "chrome": "Google Chrome",
            "system settings": "System Settings",
            "safari": "Safari"
        }
        
        mapped_name = app_map.get(name.lower().strip(), name)
        
        if sys.platform == "darwin":
            result = subprocess.run(['open', '-a', mapped_name], capture_output=True, text=True)
            if result.returncode != 0:
                return f"Error: Unable to find or open application '{mapped_name}'. {result.stderr.strip()}"
        else:
            pyautogui.press('win')
            time.sleep(0.5)
            pyautogui.write(mapped_name, interval=0.05)
            time.sleep(0.5)
            pyautogui.press('enter')
            
        time.sleep(2.5) 
        
        return f"Successfully opened application: {mapped_name}"
    except Exception as e:
        return f"Error opening application: {e}"

def file_automation(action: str, path: str, content: str = None, destination: str = None) -> str:
    try:
        action = action.lower()
        if action == 'list':
            return "\n".join(os.listdir(path))
        elif action == 'mkdir':
            os.makedirs(path, exist_ok=True)
            return f"Successfully created directory: {path}"
        elif action == 'read':
            with open(path, 'r', encoding='utf-8', errors='ignore') as f:
                return f.read()
        elif action == 'write':
            os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
            with open(path, 'w', encoding='utf-8') as f:
                f.write(content or '')
            return f"Successfully wrote file to: {path}"
        elif action == 'append':
            with open(path, 'a', encoding='utf-8') as f:
                f.write(content or '')
            return f"Successfully appended content to: {path}"
        elif action == 'delete':
            if os.path.isdir(path):
                shutil.rmtree(path)
                return f"Successfully deleted directory: {path}"
            else:
                os.remove(path)
                return f"Successfully deleted file: {path}"
        elif action == 'copy':
            if not destination:
                return "Error: Destination path is required for copy operation."
            if os.path.isdir(path):
                shutil.copytree(path, destination)
            else:
                shutil.copy(path, destination)
            return f"Successfully copied from {path} to {destination}"
        elif action == 'move':
            if not destination:
                return "Error: Destination path is required for move operation."
            shutil.move(path, destination)
            return f"Successfully moved from {path} to {destination}"
        elif action == 'search':
            matches = glob.glob(path, recursive=True)
            return "\n".join(matches) if matches else "No matches found."
        else:
            return f"Error: Unknown action '{action}'"
    except Exception as e:
        return f"Error executing file operation: {e}"

class ArsisFileEventHandler(FileSystemEventHandler):
    def __init__(self, log_list):
        self.log_list = log_list
    def on_any_event(self, event):
        if event.is_directory:
            return
        msg = f"File {event.event_type}: {event.src_path}"
        if event.event_type == 'moved':
            msg += f" -> {event.dest_path}"
        self.log_list.append(msg)
        print(f"\n[Arsis Watchdog]: {msg}")

def watch_directory(path: str, duration_seconds: int = 20) -> str:
    if not os.path.exists(path):
        return f"Error: Directory path '{path}' does not exist."
    
    events_log = []
    event_handler = ArsisFileEventHandler(events_log)
    observer = Observer()
    observer.schedule(event_handler, path, recursive=True)
    
    print(f"\n[Arsis Watchdog]: Initiating surveillance on '{path}' for {duration_seconds} seconds...")
    arsis_talk(f"Initiating surveillance on directory, sir.")
    observer.start()
    try:
        for _ in range(int(duration_seconds * 2)):
            time.sleep(0.5)
    finally:
        observer.stop()
        observer.join()
        
    if not events_log:
        return f"Surveillance completed. No file system changes detected in '{path}' during the {duration_seconds} second monitoring period."
        
    return f"Surveillance completed. Detected {len(events_log)} event(s) in '{path}':\n" + "\n".join(events_log)

tool_map = {
    'web_search': web_search,
    'web_scrape': web_scrape,
    'system_status': system_status,
    'desktop_info': desktop_info,
    'desktop_click': desktop_click,
    'desktop_write': desktop_write,
    'desktop_press_key': desktop_press_key,
    'file_automation': file_automation,
    'watch_directory': watch_directory,
    'open_application': open_application,
    'open_folder': open_folder
}
