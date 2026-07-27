import os
import subprocess
import sys

def build():
    print("Building Arsis Executable...")
    # Make sure pyinstaller is installed
    try:
        import PyInstaller
    except ImportError:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
    
    # Run PyInstaller
    args = [
        "pyinstaller",
        "--name=Arsis",
        "--onefile",
        "--add-data=config.json:.", 
        "src/main.py"
    ]
    
    # Mac vs Windows path separator for add-data
    if sys.platform == "win32":
        args[3] = "--add-data=config.json;."
        
    subprocess.check_call(args)
    print("Build complete! Check the 'dist' folder for the executable.")

if __name__ == "__main__":
    build()
