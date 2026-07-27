import cv2
import io
from PIL import Image, ImageGrab

def capture_screenshot():
    print("\n[Arsis Vision]: Capturing active desktop viewport...")
    screenshot = ImageGrab.grab()
    if screenshot.mode in ('RGBA', 'LA') or (screenshot.mode == 'P' and 'transparency' in screenshot.info):
        screenshot = screenshot.convert('RGB')
    
    max_dim = 1024
    w, h = screenshot.size
    if max(w, h) > max_dim:
        screenshot.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)
        print(f"[Arsis Vision]: Resized screenshot from {w}x{h} to {screenshot.width}x{screenshot.height} for performance optimization.")
        
    img_byte_arr = io.BytesIO()
    screenshot.save(img_byte_arr, format='JPEG', quality=80)
    return img_byte_arr.getvalue()

def capture_camera():
    print("\n[Arsis Vision]: Initializing optical sensors...")
    cam = cv2.VideoCapture(0)
    ret, frame = cam.read()
    cam.release()
    if not ret:
        print("[System Error]: Optical sensor array failed to initialize.")
        return None
        
    h, w = frame.shape[:2]
    max_dim = 800
    if max(h, w) > max_dim:
        scale = max_dim / max(h, w)
        new_w = int(w * scale)
        new_h = int(h * scale)
        frame = cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_AREA)
        print(f"[Arsis Vision]: Resized camera frame from {w}x{h} to {new_w}x{new_h} for performance optimization.")
        
    _, buffer = cv2.imencode('.jpg', frame, [int(cv2.IMWRITE_JPEG_QUALITY), 80])
    return buffer.tobytes()
