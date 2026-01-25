# 🎭 Enhanced Emotion Detection System - Setup Guide

## 📋 Overview

This enhanced emotion detection system extends your original project with 7 powerful features:

1. ✅ **Emotion Statistics Dashboard** - Live bar chart showing emotion counts
2. ✅ **Age & Gender Detection** - Displays age range and gender for each face
3. ✅ **Emotion-Based Messages** - Contextual messages based on detected emotion
4. ✅ **Visitor Counter** - Tracks unique visitors using face tracking
5. ✅ **Emotion Heatmap** - Dynamic border colors based on dominant emotion
6. ✅ **Voice Feedback** - Text-to-speech greetings for visitors

---

## 🚀 Installation Steps

### Step 1: Install Python Dependencies

```bash
pip install -r requirements.txt
```

**Required packages:**
- tensorflow==2.15.0
- opencv-python==4.8.1.78
- numpy==1.24.3
- matplotlib==3.8.0
- seaborn==0.13.0
- pyttsx3==2.90
- scipy==1.11.3

---

### Step 2: Download Age & Gender Models (Optional but Recommended)

The age and gender detection feature requires pre-trained Caffe models from OpenCV.

#### Option A: Manual Download

1. Create a `models` folder in your project directory:
   ```bash
   mkdir models
   ```

2. Download the following files from [OpenCV GitHub](https://github.com/opencv/opencv/tree/master/samples/dnn/face_detector):

   **Age Detection:**
   - `age_net.caffemodel`
   - `age_deploy.prototxt`

   **Gender Detection:**
   - `gender_net.caffemodel`
   - `gender_deploy.prototxt`

3. Place all 4 files in the `models` folder

#### Option B: Direct Download Links

```bash
# Age model
curl -o models/age_net.caffemodel https://github.com/GilLevi/AgeGenderDeepLearning/raw/master/models/age_net.caffemodel
curl -o models/age_deploy.prototxt https://github.com/GilLevi/AgeGenderDeepLearning/raw/master/models/age_deploy.prototxt

# Gender model
curl -o models/gender_net.caffemodel https://github.com/GilLevi/AgeGenderDeepLearning/raw/master/models/gender_net.caffemodel
curl -o models/gender_deploy.prototxt https://github.com/GilLevi/AgeGenderDeepLearning/raw/master/models/gender_deploy.prototxt
```

**Note:** If you skip this step, the system will still work but age/gender detection will be disabled.

---

## 📁 Project Structure

```
Emotion Detector/
├── main.py                    # Enhanced main application
├── requirements.txt           # Python dependencies
├── model/
│   └── emotion_model.h5      # Your trained emotion model
├── models/                    # Age/Gender models (optional)
│   ├── age_net.caffemodel
│   ├── age_deploy.prototxt
│   ├── gender_net.caffemodel
│   └── gender_deploy.prototxt
├── haarcascade/
│   └── haarcascade_frontalface_default.xml
└── SETUP_GUIDE.md            # This file
```

---

## ▶️ Running the Application

```bash
python main.py
```

### Controls:
- **ESC** - Exit the application
- The system will automatically detect faces and display all features

---

## 🎨 Features Explanation

### 1. Emotion Statistics Dashboard
- **Location:** Top-right corner of the screen
- **Update Frequency:** Every ~1 second (30 frames)
- **Display:** Bar chart showing count of each detected emotion
- **Colors:** Each emotion has a unique color matching the heatmap

### 2. Age & Gender Detection
- **Display:** Shown on face bounding box label
- **Format:** `Emotion | Gender Age`
- **Example:** `Happy | Female (25-32)`
- **Performance:** Runs every 5 frames to maintain FPS

### 3. Emotion-Based Messages
- **Location:** Below each detected face
- **Messages:**
  - Happy → "Keep smiling! 😄"
  - Sad → "Everything will be okay 🌱"
  - Angry → "Take a deep breath 💨"
  - Surprise → "What a surprise! 😮"
  - Fear → "Stay calm, you're safe 🛡️"
  - Disgust → "Stay positive! ✨"
  - Neutral → "Have a great day! 👋"

### 4. Visitor Counter
- **Location:** Top-left corner
- **Algorithm:** Tracks face center positions
- **Uniqueness:** Uses Euclidean distance threshold (100 pixels)
- **Display:** `Visitors: X`

### 5. Emotion Heatmap (Border Colors)
- **Implementation:** Colored border around entire frame
- **Logic:** Changes based on dominant emotion in current frame
- **Colors:**
  - Happy → Green
  - Sad → Blue
  - Angry → Red
  - Neutral → Yellow
  - Surprise → Magenta
  - Fear → Purple
  - Disgust → Teal

### 6. Voice Feedback
- **Engine:** pyttsx3 (offline TTS)
- **Trigger:** New visitor detection
- **Message:** "Welcome! You look [emotion]. [Emotion message]"
- **Threading:** Runs in background to avoid blocking video
- **Frequency:** Once per visitor (no repetition)

---

## ⚙️ Performance Optimization Tips

### Current Optimizations:
1. **Frame Skipping:** Age/gender detection runs every 5 frames
2. **Chart Update Interval:** Statistics chart updates every 30 frames
3. **Threading:** TTS runs in separate thread
4. **Limited Tracking:** Only tracks last 20 visitors to save memory
5. **Prediction Verbosity:** Disabled TensorFlow verbose output

### If You Experience Low FPS:

#### Option 1: Reduce Camera Resolution
```python
# In main.py, line ~270
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)   # Default: 1280
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)  # Default: 720
```

#### Option 2: Increase Chart Update Interval
```python
# In main.py, line ~275
chart_update_interval = 60  # Default: 30 (update every 2 seconds instead of 1)
```

#### Option 3: Disable Age/Gender Detection
```python
# In main.py, line ~320
if AGE_GENDER_ENABLED and frame_count % 10 == 0:  # Default: 5 (run every 10 frames)
```

#### Option 4: Disable Voice Feedback
```python
# In main.py, line ~337-340
# Comment out the speak_async call:
# speak_async(greeting)
```

---

## 🎯 Code Architecture

### Modular Sections:

1. **Section 1:** Initialization & Configuration
2. **Section 2:** Emotion-Based Messages
3. **Section 3:** Emotion Heatmap Colors
4. **Section 4:** Statistics & Visitor Tracking
5. **Section 5:** Text-to-Speech Setup
6. **Section 6:** Visitor Tracking Functions
7. **Section 7:** Age & Gender Detection
8. **Section 8:** Statistics Visualization
9. **Section 9:** Main Detection Loop

### Key Functions:

- `speak_async(text)` - Non-blocking TTS
- `is_new_visitor(face_center, tracked_faces)` - Visitor uniqueness check
- `get_face_center(x, y, w, h)` - Calculate face center point
- `detect_age_gender(frame, face_roi)` - Age/gender prediction
- `create_stats_chart(emotion_stats)` - Generate statistics visualization
- `main()` - Main application loop

---

## 🐛 Troubleshooting

### Issue: Age/Gender models not loading
**Solution:** 
- Check if `models` folder exists
- Verify all 4 model files are present
- The app will still work without them (feature disabled)

### Issue: TTS not working
**Solution:**
- On Windows: Should work out of the box
- On Linux: Install `espeak`: `sudo apt-get install espeak`
- On Mac: Should work with built-in voices

### Issue: Low FPS
**Solution:**
- Follow performance optimization tips above
- Close other applications
- Reduce camera resolution
- Increase update intervals

### Issue: Visitor counter incrementing too fast
**Solution:**
- Increase `FACE_DISTANCE_THRESHOLD` in line ~77
- Default: 100 pixels
- Try: 150-200 pixels for stricter matching

### Issue: Chart not visible
**Solution:**
- Check if matplotlib is installed
- Verify chart overlay coordinates match your resolution
- Adjust `x_offset` and `y_offset` in lines ~394-395

---

## 📊 Session Summary

When you exit the application (press ESC), you'll see a summary:

```
============================================================
📊 SESSION SUMMARY
============================================================
Total Visitors: 15

Emotion Statistics:
  Happy: 245
  Neutral: 189
  Surprise: 67
  Sad: 23
  Angry: 12
  Fear: 8
  Disgust: 3
============================================================
```

---

## 🎓 Understanding the Code Flow

### Frame Processing Pipeline:

```
1. Capture frame from webcam
   ↓
2. Convert to grayscale
   ↓
3. Detect faces (Haar Cascade)
   ↓
4. For each face:
   ├─ Predict emotion (original model)
   ├─ Detect age/gender (every 5 frames)
   ├─ Check if new visitor
   ├─ Update statistics
   ├─ Draw bounding box (emotion color)
   ├─ Display labels & messages
   └─ Trigger TTS (if new visitor)
   ↓
5. Update dominant emotion
   ↓
6. Draw emotion heatmap border
   ↓
7. Display visitor count
   ↓
8. Update statistics chart (every 30 frames)
   ↓
9. Overlay chart on frame
   ↓
10. Display final frame
```

---

## 🎪 Exhibition Setup Recommendations

### Hardware:
- **Camera:** HD webcam (720p minimum)
- **Display:** Large monitor/TV for better visibility
- **Lighting:** Good ambient lighting for better face detection
- **Distance:** 1-2 meters from camera for optimal detection

### Software Settings:
- Run in fullscreen mode (optional)
- Disable screen saver
- Set power settings to "Never sleep"
- Close unnecessary background applications

### Best Practices:
- Test with different lighting conditions
- Calibrate visitor distance threshold
- Adjust TTS volume for environment
- Monitor FPS and adjust settings accordingly

---

## 📝 Customization Guide

### Change Emotion Messages:
```python
# Line ~60
EMOTION_MESSAGES = {
    'Happy': "Your custom message here! 😄",
    # ... modify as needed
}
```

### Change Border Colors:
```python
# Line ~70
EMOTION_COLORS = {
    'Happy': (0, 255, 0),  # BGR format
    # ... modify as needed
}
```

### Change TTS Voice/Speed:
```python
# Line ~95
tts_engine.setProperty('rate', 150)    # Speed (default: 150)
tts_engine.setProperty('volume', 0.9)  # Volume (0.0 to 1.0)
```

### Change Visitor Greeting:
```python
# Line ~337
greeting = f"Your custom greeting for {emotion} emotion"
```

---

## 📞 Support

If you encounter any issues:
1. Check the troubleshooting section
2. Verify all dependencies are installed
3. Ensure your emotion_model.h5 is in the correct location
4. Check Python version (3.11.10 recommended)

---

## 🎉 You're All Set!

Your enhanced emotion detection system is ready for exhibition use. Enjoy! 🚀
