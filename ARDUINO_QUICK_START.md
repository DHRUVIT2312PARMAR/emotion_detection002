# 🚀 Arduino Quick Start Guide

## ⚡ Quick Setup (5 Minutes)

### 1️⃣ Wire the Buttons
```
START Button (Green):  Pin 2 ──┤ ├── GND
STOP Button (Red):     Pin 3 ──┤ ├── GND
```

### 2️⃣ Upload Arduino Code
1. Open `arduino_controller.ino` in Arduino IDE
2. Select: **Tools → Board → Arduino Nano**
3. Select: **Tools → Port → COM# (Arduino Nano)**
4. Click **Upload** (→ button)

### 3️⃣ Test Arduino
1. Open **Tools → Serial Monitor**
2. Set baud rate to **9600**
3. Press START → See "START"
4. Press STOP → See "STOP"

### 4️⃣ Run Python Program
```powershell
# Make sure pyserial is installed
python -m pip install pyserial

# Run the program (choose one):
python main.py           # Standalone mode
python api_backend.py    # Web dashboard mode
```

### 5️⃣ Verify Connection
Look for these messages in console:
```
[OK] Found Arduino on COM#
[INFO] Connected to Arduino on COM#
```

## 🎮 Usage

- **Press START** → System starts emotion detection
- **Press STOP** → System pauses detection

## ⚠️ Troubleshooting

| Problem | Solution |
|---------|----------|
| Arduino not detected | Install CH340 driver, check USB cable |
| Buttons don't work | Check wiring, test in Serial Monitor |
| Python can't connect | Close Arduino IDE Serial Monitor first |
| Multiple triggers | Increase debounce delay in .ino file |

## 📍 Pin Configuration

| Component | Arduino Pin | Wire Color (Suggested) |
|-----------|-------------|------------------------|
| START Button | Pin 2 | Green |
| STOP Button | Pin 3 | Red |
| Ground (both) | GND | Black |

## ✅ System Status Messages

| Arduino → Python | Result |
|------------------|--------|
| `START` | `[ARDUINO] Start Command Received` |
| `STOP` | `[ARDUINO] Stop Command Received` |

---

**Full Documentation:** See `ARDUINO_SETUP_GUIDE.md` for detailed instructions.
