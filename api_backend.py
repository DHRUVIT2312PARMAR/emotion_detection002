import cv2
import numpy as np
from tf_keras.models import load_model
import threading
from collections import defaultdict
from scipy.spatial import distance
import time
import base64
from fastapi import FastAPI, Response, Request
from fastapi.responses import StreamingResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import os

# ============================================================================
# SECTION 1: INITIALIZATION & CONFIG
# ============================================================================

# Load models
try:
    emotion_model = load_model("model/emotion_model.h5", compile=False)
    print("✓ Emotion model loaded successfully.")
except Exception as e:
    print(f"❌ Could not load emotion model: {e}")
    emotion_model = None

emotion_labels = ['Angry', 'Disgust', 'Fear', 'Happy', 'Sad', 'Surprise', 'Neutral']

# Face detector
cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
face_cascade = cv2.CascadeClassifier(cascade_path)
if face_cascade.empty():
    face_cascade = cv2.CascadeClassifier("haarcascade/haarcascade_frontalface_default.xml")

# Age/Gender Models
AGE_MODEL = 'models/age_net.caffemodel'
AGE_PROTO = 'models/age_deploy.prototxt'
GENDER_MODEL = 'models/gender_net.caffemodel'
GENDER_PROTO = 'models/gender_deploy.prototxt'
AGE_RANGES = ['(0-2)', '(4-6)', '(8-12)', '(15-20)', '(25-32)', '(38-43)', '(48-53)', '(60-100)']
GENDER_LIST = ['Male', 'Female']

try:
    age_net = cv2.dnn.readNetFromCaffe(AGE_PROTO, AGE_MODEL)
    gender_net = cv2.dnn.readNetFromCaffe(GENDER_PROTO, GENDER_MODEL)
    AGE_GENDER_ENABLED = True
except:
    AGE_GENDER_ENABLED = False

# ============================================================================
# SECTION 2: SYSTEM STATE
# ============================================================================

class DetectionState:
    def __init__(self):
        self.is_running = False
        self.camera_url = os.environ.get("IP_CAMERA_URL", "")
        self.emotion = "Neutral"
        self.age = "N/A"
        self.gender = "N/A"
        self.visitors = 0
        self.message = "System Ready"
        self.heatmap = "amber"
        self.emotion_stats = {label: 0 for label in emotion_labels}
        self.current_frame = None
        self.system_status = {"camera": "Waiting for URL", "backend": "Running"}
        
        # Face Locking State
        self.locked_face = None # { 'box': (x,y,w,h), 'start_time': 0 }
        self.last_detection_time = 0
        
        self.frame_count = 0
        self.lock = threading.Lock()

state = DetectionState()

EMOTION_HEATMAP = {
    'Happy': 'green', 'Sad': 'blue', 'Angry': 'red', 
    'Neutral': 'amber', 'Surprise': 'pink', 'Fear': 'purple', 'Disgust': 'teal'
}

EMOTION_MESSAGES = {
    'Happy': "Keep smiling! 😄", 'Sad': "Everything will be okay 🌱",
    'Angry': "Take a deep breath 💨", 'Surprise': "What a surprise! 😮",
    'Fear': "Stay calm, you're safe 🛡️", 'Disgust': "Stay positive! ✨",
    'Neutral': "Have a great day! 👋"
}

# ============================================================================
# SECTION 3: CORE LOGIC & THREADS
# ============================================================================

def detect_age_gender(face_roi):
    if not AGE_GENDER_ENABLED: return "N/A", "N/A"
    try:
        blob = cv2.dnn.blobFromImage(face_roi, 1.0, (227, 227), (78.4, 87.7, 114.8), swapRB=False)
        gender_net.setInput(blob)
        gender = GENDER_LIST[gender_net.forward()[0].argmax()]
        age_net.setInput(blob)
        age = AGE_RANGES[age_net.forward()[0].argmax()]
        return age, gender
    except: return "N/A", "N/A"

def camera_worker():
    """Background thread to read from IP Camera and process frames"""
    cap = None
    active_url = ""
    last_reconnect_attempt = 0
    
    while True:
        with state.lock:
            current_url = state.camera_url
            running = state.is_running

        # Handle URL change - Release if URL is different
        if current_url != active_url:
            if cap:
                cap.release()
                cap = None
                active_url = ""
                with state.lock: state.system_status["camera"] = "Disconnected"
            
            if not current_url:
                time.sleep(1)
                continue

        # Connection Logic - Try to connect if we have a URL but no cap
        if cap is None and current_url:
            if time.time() - last_reconnect_attempt > 3:
                print(f"Connecting to IP Camera: {current_url}")
                cap = cv2.VideoCapture(current_url)
                last_reconnect_attempt = time.time()
                if not cap.isOpened():
                    print(f"❌ Fail to connect to {current_url}.")
                    print("   [HELP] 1. Check if the 'IP Webcam' app surface is 'Start Server'.")
                    print("   [HELP] 2. Ensure Phone and Laptop are on the same Wi-Fi.")
                    print("   [HELP] 3. Check Laptop Firewall (allow python.exe).")
                    cap = None
                    with state.lock: state.system_status["camera"] = "Error: Invalid Stream"
                else:
                    print("✓ Connected.")
                    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1) 
                    active_url = current_url
                    with state.lock: state.system_status["camera"] = "Connected"
            else:
                time.sleep(1)
                continue

        if cap:
            ret, frame = cap.read()
            if not ret:
                print("⚠ Connection lost.")
                cap.release()
                cap = None
                active_url = ""
                with state.lock: state.system_status["camera"] = "Connection Lost"
                continue

            # Performance optimization: Resize to 640x360 for processing
            # (UI will scale it up but processing will be 4x faster)
            frame = cv2.resize(frame, (640, 360))
            h, w = frame.shape[:2]
            
            # ROI Definition (Center 60% of frame)
            roi_h, roi_w = int(h * 0.6), int(w * 0.4)
            roi_x1 = (w - roi_w) // 2
            roi_y1 = (h - roi_h) // 2
            roi_x2, roi_y2 = roi_x1 + roi_w, roi_y1 + roi_h

            # Visual ROI Guide
            cv2.rectangle(frame, (roi_x1, roi_y1), (roi_x2, roi_y2), (255, 255, 255), 1)
            cv2.putText(frame, "DETECTION ZONE", (roi_x1, roi_y1 - 10), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

            # Only process AI if running
            if running:
                # Frame Skipping: Process 1 out of every 3 frames to boost FPS
                if state.frame_count % 3 == 0:
                    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                    # Detect Faces (Optimized parameters)
                    faces = face_cascade.detectMultiScale(gray, 1.1, 6)
                    roi_faces = []
                    for (x, y, fw, fh) in faces:
                        cx, cy = x + fw//2, y + fh//2
                        if roi_x1 < cx < roi_x2 and roi_y1 < cy < roi_y2:
                            roi_faces.append((x, y, fw, fh))
                        else:
                            # Draw faint box for feedback if face is outside zone
                            cv2.rectangle(frame, (x, y), (x+fw, y+fh), (100, 100, 100), 1)

                    now = time.time()
                    target_face = None
                    
                    if state.locked_face and (now - state.locked_face['start_time'] < 3.0):
                        lx, ly, lw, lh = state.locked_face['box']
                        for f in roi_faces:
                            fx, fy, _, _ = f
                            if abs(fx - lx) < 100 and abs(fy - ly) < 100:
                                target_face = f
                                state.locked_face['box'] = f
                                break
                    else:
                        if roi_faces:
                            target_face = roi_faces[0]
                            state.locked_face = {'box': target_face, 'start_time': now}
                            with state.lock: state.visitors += 1
                        else:
                            state.locked_face = None

                    if target_face:
                        x, y, fw, fh = target_face
                        face_gray = gray[y:y+fh, x:x+fw]
                        # Accuracy Boost: Equalize histogram to handle lighting
                        face_gray = cv2.equalizeHist(face_gray)
                        face_resized = cv2.resize(face_gray, (48, 48)) / 255.0
                        face_input = np.reshape(face_resized, (1, 48, 48, 1))

                        if emotion_model:
                            pred = emotion_model.predict(face_input, verbose=0)
                            emo = emotion_labels[np.argmax(pred)]
                        else: emo = "Neutral"

                        with state.lock:
                            state.emotion = emo
                            state.heatmap = EMOTION_HEATMAP.get(emo, 'amber')
                            state.message = EMOTION_MESSAGES.get(emo, "Hi!")
                            state.emotion_stats[emo] += 1
                            if state.frame_count % 30 == 0:
                                state.age, state.gender = detect_age_gender(frame[y:y+fh, x:x+fw])

                        color = (0, 255, 0)
                        cv2.rectangle(frame, (x, y), (x+fw, y+fh), color, 2)
                        cv2.putText(frame, f"{emo}", (x, y-10), 
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
                        
                        elapsed = now - state.locked_face['start_time']
                        p_w = int((elapsed / 3.0) * fw)
                        cv2.rectangle(frame, (x, y+fh+10), (x+fw, y+fh+20), (50, 50, 50), -1)
                        cv2.rectangle(frame, (x, y+fh+10), (x+p_w, y+fh+20), (0, 255, 0), -1)
                    else:
                        with state.lock:
                            state.emotion = "Neutral"
                            state.heatmap = "amber"
                            state.message = "Please step into the Zone"
            else:
                # Reset display state if not running
                with state.lock:
                    state.emotion = "Neutral"
                    state.heatmap = "amber"
                    state.message = "System Ready"

            state.frame_count += 1
            _, buffer = cv2.imencode('.jpg', frame)
            with state.lock:
                state.current_frame = buffer.tobytes()

# ============================================================================
# SECTION 4: API ENDPOINTS
# ============================================================================

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

@app.on_event("startup")
def startup_event():
    threading.Thread(target=camera_worker, daemon=True).start()

@app.get("/")
def home(): return {"status": "IP Camera AI Backend Online"}

@app.post("/set_camera_url")
async def set_camera_url(request: Request):
    data = await request.json()
    url = data.get("url", "").strip()
    if not url:
        return JSONResponse({"error": "URL cannot be empty"}, status_code=400)
    
    with state.lock:
        state.camera_url = url
        state.system_status["camera"] = "Connecting..."
    
    print(f"🔗 Camera URL set to: {url}")
    return {"status": "url_set", "url": url}

@app.post("/control")
async def control(request: Request):
    data = await request.json()
    cmd = data.get("command")
    with state.lock:
        if cmd == "start": state.is_running = True
        elif cmd == "stop": state.is_running = False
    return {"status": "ok", "is_running": state.is_running}

@app.get("/status")
def get_status():
    with state.lock:
        return {
            "is_running": state.is_running,
            "camera_url": state.camera_url,
            "emotion": state.emotion,
            "age": state.age,
            "gender": state.gender,
            "visitors": state.visitors,
            "message": state.message,
            "heatmap": state.heatmap,
            "emotion_stats": state.emotion_stats,
            "system_status": state.system_status
        }

@app.get("/video_feed")
def video_feed():
    def gen():
        while True:
            frame = None
            with state.lock: frame = state.current_frame
            if frame:
                yield (b'--frame\r\n' b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')
            time.sleep(0.05)
    return StreamingResponse(gen(), media_type="multipart/x-mixed-replace; boundary=frame")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
