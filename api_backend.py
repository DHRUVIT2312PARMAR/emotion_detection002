import os
# Suppress TensorFlow warnings
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'

import cv2
import numpy as np
try:
    from tf_keras.models import load_model
except ImportError:
    from tensorflow.keras.models import load_model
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
try:
    import serial
    import serial.tools.list_ports
    SERIAL_AVAILABLE = True
except ImportError:
    SERIAL_AVAILABLE = False

# ============================================================================
# SECTION 1: INITIALIZATION & CONFIG
# ============================================================================

# Load models
try:
    emotion_model = load_model("model/emotion_model.h5", compile=False)
    print("[OK] Emotion model loaded successfully.")
except Exception as e:
    print(f"[ERR] Could not load emotion model: {e}")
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
        self.is_running = True
        self.camera_url = "" # Deprecated, using USB
        self.emotion = "Neutral"
        self.age = "N/A"
        self.gender = "N/A"
        self.visitors = 0
        self.message = "System Ready"
        self.heatmap = "amber"
        self.emotion_stats = {label: 0 for label in emotion_labels}
        self.current_frame = None
        self.system_status = {
            "camera": "USB Webcam",
            "ai_model": "Active" if emotion_model else "Error",
            "backend": "Running"
        }
        
        # Face Locking State
        self.locked_face = None # { 'box': (x,y,w,h), 'start_time': 0 }
        self.last_detection_time = 0
        
        self.frame_count = 0
        self.lock = threading.Lock()
        
        # Analysis State
        self.analysis_buffer = []
        self.analysis_complete = False
        self.final_result = {}

state = DetectionState()
# Add reset flag
state.reset_requested = False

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
    cap = None
    active_index = -1
    last_reconnect_attempt = 0
    last_usb_check = 0
    
    while True:
        # Handle Manual Reset Request
        if state.reset_requested:
            print("[INFO] Manual Camera Reset Triggered")
            if cap: cap.release()
            cap = None
            active_index = -1
            state.reset_requested = False
            with state.lock: state.system_status["camera"] = "Resetting..."
            time.sleep(1)
            continue

        with state.lock:
            running = state.is_running



        if cap is None:
            # Try connecting if we haven't yet or if connection was lost
            if time.time() - last_reconnect_attempt > 2:
                last_reconnect_attempt = time.time()
                # Try common indices: 1 is usually external USB, 0 is usually internal, 2 is alternative
                for index in [1, 0, 2]:
                    print(f"[INFO] Scanning Camera Index {index}...")
                    try:
                        temp_cap = cv2.VideoCapture(index, cv2.CAP_DSHOW)
                        if temp_cap.isOpened():
                            start_check = time.time()
                            ret_check, _ = temp_cap.read()
                            if ret_check:
                                print(f"[OK] USB Camera Index {index} Connected and readable.")
                                cap = temp_cap
                                active_index = index
                                
                                # Set Resolution
                                cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
                                cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
                                cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
                                with state.lock: state.system_status["camera"] = f"USB Connected (Index {index})"
                                break
                            else:
                                print(f"[WARN] USB Camera Index {index} opened but returned no frame.")
                                temp_cap.release()
                        else:
                            print(f"[ERR] USB Camera Index {index} could not be opened.")
                    except Exception as e:
                        print(f"[ERR] Exception connecting to camera {index}: {e}")

                if cap is None:
                    print("[ERR] No working camera found on indices [1, 0, 2].")
                    with state.lock: state.system_status["camera"] = "Error: No Camera Found"
            else:
                time.sleep(1)
                
                # Generate Placeholder Frame
                blank_frame = np.zeros((360, 640, 3), dtype=np.uint8)
                cv2.putText(blank_frame, "SEARCHING CAMERA...", (160, 180), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 165, 255), 2) # Orange text
                _, buffer = cv2.imencode('.jpg', blank_frame)
                with state.lock:
                    state.current_frame = buffer.tobytes()
                    state.system_status["camera"] = "Searching..."
                continue

        if cap:
            ret, frame = cap.read()
            if not ret:
                # Robustness: Try several times before giving up on the stream
                retry = 0
                while not ret and retry < 10:
                    time.sleep(0.1)
                    ret, frame = cap.read()
                    retry += 1
                
                if not ret:
                    print(f"[WARN] Connection lost on Camera {active_index} after 10 retries.")
                    cap.release()
                    cap = None
                    with state.lock: state.system_status["camera"] = f"Lost {active_index}"
                    continue

            # Mirror effect for natural interaction
            frame = cv2.flip(frame, 1)

            # Performance optimization: Resize to 640x360 for processing
            # (UI will scale it up but processing will be 4x faster)
            frame = cv2.resize(frame, (640, 360))
            h, w = frame.shape[:2]
            
            # ROI Definition (Expanded to 80% of frame for easier detection)
            roi_h, roi_w = int(h * 0.8), int(w * 0.8)
            roi_x1 = (w - roi_w) // 2
            roi_y1 = (h - roi_h) // 2
            roi_x2, roi_y2 = roi_x1 + roi_w, roi_y1 + roi_h

            # Visual ROI Guide (Semi-transparent)
            cv2.rectangle(frame, (roi_x1, roi_y1), (roi_x2, roi_y2), (0, 255, 0), 2)
            cv2.putText(frame, "DETECTION ZONE", (roi_x1 + 5, roi_y1 + 25), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

            # Only process AI if running
            if running:
                # Process every frame for better emotion capture (not every 3rd)
                if state.frame_count % 1 == 0:
                    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                    # More sensitive face detection (minNeighbors reduced from 6 to 4)
                    faces = face_cascade.detectMultiScale(gray, 1.1, 4)
                    roi_faces = []
                    for (x, y, fw, fh) in faces:
                        cx, cy = x + fw//2, y + fh//2
                        if roi_x1 < cx < roi_x2 and roi_y1 < cy < roi_y2:
                            roi_faces.append((x, y, fw, fh))
                        else:
                            # Draw faint box for feedback if face is outside zone
                            cv2.rectangle(frame, (x, y), (x+fw, y+fh), (100, 100, 100), 1)

                    now = time.time()
                    # Face Tracking Logic
                    target_face = None
                    now = time.time()
                    
                    if state.locked_face:
                        # Continue tracking the locked face
                        lx, ly, lw, lh = state.locked_face['box']
                        best_match = None
                        min_dist = float('inf')
                        
                        for f in roi_faces:
                            fx, fy, _, _ = f
                            dist = abs(fx - lx) + abs(fy - ly)
                            if dist < 150: # Threshold for tracking
                                if dist < min_dist:
                                    min_dist = dist
                                    best_match = f
                        
                        if best_match:
                            state.locked_face['box'] = best_match
                            target_face = best_match
                        else:
                            # Face lost
                            state.locked_face = None
                            state.analysis_buffer = []
                            state.analysis_complete = False
                    else:
                        # New face found
                        if roi_faces:
                            target_face = roi_faces[0]
                            state.locked_face = {'box': target_face, 'start_time': now}
                            state.analysis_buffer = []
                            state.analysis_complete = False
                            # Don't increment visitor here, wait for analysis completion

                    if target_face:
                        x, y, fw, fh = target_face
                        face_gray = gray[y:y+fh, x:x+fw]
                        # Accuracy Boost: Equalize histogram
                        face_gray = cv2.equalizeHist(face_gray)
                        face_resized = cv2.resize(face_gray, (48, 48)) / 255.0
                        face_input = np.reshape(face_resized, (1, 48, 48, 1))

                        elapsed = now - state.locked_face['start_time']
                        
                        # Speed up analysis for instant emotion capture
                        # Shorter time = better at catching fleeting emotions like Surprise
                        analysis_time = 0.8
                        
                        if not state.analysis_complete:
                            # PHASE 1: ANALYZING
                            if emotion_model:
                                pred = emotion_model.predict(face_input, verbose=0)
                                p = pred[0]
                                
                                # --- EMOTION SENSITIVITY CALIBRATION ---
                                # Balanced calibration to capture ALL emotions equally
                                # Including Surprise, Fear, Disgust, etc.
                                boost_factors = {
                                    0: 1.6, # Angry - Increased for better detection
                                    1: 1.8, # Disgust - Boosted significantly
                                    2: 1.7, # Fear - Boosted significantly
                                    3: 1.5, # Happy - Reduced from 2.0 for balance
                                    4: 1.6, # Sad - Increased for better detection
                                    5: 2.0, # Surprise - Kept high for "Wow" moments
                                    6: 0.85 # Neutral - Less penalty to avoid false positives
                                }
                                
                                boosted_p = []
                                for i, val in enumerate(p):
                                    boosted_p.append(val * boost_factors.get(i, 1.0))
                                
                                cur_emo_idx = np.argmax(boosted_p)
                                cur_emo = emotion_labels[cur_emo_idx]
                                state.analysis_buffer.append(cur_emo)
                            
                            # UI Updates during analysis
                            progress = min(int((elapsed / analysis_time) * 100), 100)
                            
                            with state.lock:
                                # Show the currently detected emotion LIVE while scanning
                                state.emotion = cur_emo if 'cur_emo' in locals() else "Analyzing..."
                                state.heatmap = EMOTION_HEATMAP.get(state.emotion, "amber")
                                state.message = f"Scanning... {progress}%"
                                state.age = "..."
                                state.gender = "..."

                            # Draw Scan Bar
                            p_w = int((elapsed / analysis_time) * fw)
                            cv2.rectangle(frame, (x, y+fh+10), (x+fw, y+fh+20), (50, 50, 50), -1)
                            cv2.rectangle(frame, (x, y+fh+10), (x+p_w, y+fh+20), (0, 255, 255), -1) 
                            
                            cv2.rectangle(frame, (x, y), (x+fw, y+fh), (0, 255, 255), 2)

                            if elapsed > analysis_time:
                                # PHASE 2: FINALIZE RESULT
                                from collections import Counter
                                if state.analysis_buffer:
                                    counts = Counter(state.analysis_buffer)
                                    final_emo = counts.most_common(1)[0][0]
                                else:
                                    final_emo = "Neutral"
                                
                                # Detect Age/Gender once
                                age, gender = detect_age_gender(frame[y:y+fh, x:x+fw])
                                
                                state.final_result = {
                                    "emotion": final_emo,
                                    "age": age,
                                    "gender": gender,
                                    "heatmap": EMOTION_HEATMAP.get(final_emo, 'amber'),
                                    "message": EMOTION_MESSAGES.get(final_emo, "Done")
                                }
                                state.analysis_complete = True
                                
                                with state.lock:
                                    state.emotion_stats[final_emo] += 1
                                    state.visitors += 1 # Visitor count now truly reflects "Processed Visitors"
                        
                        else:
                            # PHASE 3: SHOW RESULT (Keeps showing as long as face is locked)
                            res = state.final_result
                            with state.lock:
                                state.emotion = res["emotion"]
                                state.heatmap = res["heatmap"]
                                state.message = res["message"]
                                state.age = res["age"]
                                state.gender = res["gender"]
                            
                            # Draw Result Box (Green/Color)
                            color = (0, 255, 0) # Could be dynamic
                            cv2.rectangle(frame, (x, y), (x+fw, y+fh), color, 3)
                            cv2.putText(frame, res["emotion"], (x, y-10), 
                                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
                            
                            # Full bar to show complete
                            cv2.rectangle(frame, (x, y+fh+10), (x+fw, y+fh+20), (0, 255, 0), -1)

                    else:
                        # No face in zone
                        with state.lock:
                            state.emotion = "Ready"
                            state.heatmap = "amber"
                            state.message = "Please step into the Zone"

            else:
                # Reset display state if not running (AI Stopped)
                with state.lock:
                    state.emotion = "Paused"
                    state.heatmap = "slate"
                    state.message = "System Stopped"

            state.frame_count += 1
            _, buffer = cv2.imencode('.jpg', frame)
            with state.lock:
                state.current_frame = buffer.tobytes()

def serial_worker():
    """Background thread to listen for Arduino commands (START/STOP)"""
    if not SERIAL_AVAILABLE:
        print("[ERR] pyserial not installed. Run 'pip install pyserial' to use Arduino buttons.")
        return

    arduino_port = None
    
    while True:
        if arduino_port is None:
            # Try to auto-detect Arduino
            ports = list(serial.tools.list_ports.comports())
            for p in ports:
                if "Arduino" in p.description or "CH340" in p.description or "USB Serial" in p.description:
                    arduino_port = p.device
                    print(f"[OK] Found Arduino on {arduino_port}")
                    break
            
            if arduino_port is None:
                # If no Arduino found, wait and try again
                time.sleep(5)
                continue

        try:
            with serial.Serial(arduino_port, 9600, timeout=1) as ser:
                print(f"[INFO] Connected to Arduino on {arduino_port}")
                while True:
                    if ser.in_waiting > 0:
                        line = ser.readline().decode('utf-8').strip()
                        if line == "START":
                            print("🟢 [ARDUINO] START Button Pressed - Starting AI Detection")
                            with state.lock:
                                state.is_running = True
                                state.message = "🎮 Started by Arduino Button"
                                # Reset analysis state for fresh start
                                state.locked_face = None
                                state.analysis_buffer = []
                                state.analysis_complete = False
                        elif line == "STOP":
                            print("🔴 [ARDUINO] STOP Button Pressed - Stopping AI Detection")
                            with state.lock:
                                state.is_running = False
                                state.message = "🎮 Stopped by Arduino Button"
                                # Clear current detection
                                state.locked_face = None
                                state.analysis_buffer = []
                                state.analysis_complete = False
                    
                    time.sleep(0.1)
        except Exception as e:
            print(f"[ERR] Serial connection error: {e}")
            arduino_port = None
            time.sleep(5)

# ============================================================================
# SECTION 4: API ENDPOINTS
# ============================================================================

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])



@app.post("/reset_camera")
async def reset_camera():
    """Forces the camera worker to release current camera and re-scan"""
    print("[CMD] Received Camera Reset Command")
    # Quickest way: trigger a "connection lost" state logic if we could, 
    # but since camera_worker is a loop, we can just close the cap if it exists?
    # Actually, we can't easily reach into the thread variables.
    # ALTERNATIVE: Set a flag or better, just rely on our hot-plug logic which is now robust.
    # BUT, the user wants a manual button.
    # Let's add a `force_reset` flag to state?
    with state.lock:
        state.system_status["camera"] = "Resetting..."
    # We can't directly kill the cap from here without complex thread sharing.
    # Instead, we will kill the process and let the worker restart? No.
    # Simple hack: The worker is robust. We can add a 'reset_requested' flag to DetectionState.
    state.reset_requested = True
    return {"status": "Camera reset requested"}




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
    # Start Camera Thread only once
    t = threading.Thread(target=camera_worker, daemon=True)
    t.start()
    print("[INFO] Camera Thread Started")

    # Start Arduino Serial Thread
    ts = threading.Thread(target=serial_worker, daemon=True)
    ts.start()
    print("[INFO] Arduino Serial Thread Started")

    uvicorn.run(app, host="0.0.0.0", port=8000)
