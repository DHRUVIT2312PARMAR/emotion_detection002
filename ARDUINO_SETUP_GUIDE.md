# Arduino Nano Setup Guide for Emotion Detection System

## 🎯 Overview
This guide will help you connect an Arduino Nano to control the START/STOP functionality of your emotion detection system using physical buttons.

## 📋 Hardware Requirements

### Components Needed:
1. **Arduino Nano** (or Arduino Uno/compatible board)
2. **2x Push Buttons** (momentary switches)
3. **Jumper Wires** (male-to-male or male-to-female depending on your setup)
4. **Breadboard** (optional, for easier connections)
5. **USB Cable** (for Arduino Nano - usually Mini USB or Micro USB)

## 🔌 Hardware Wiring

### Button Connections:

#### START Button (Green):
- One terminal → Arduino Pin 2
- Other terminal → GND (Ground)

#### STOP Button (Red):
- One terminal → Arduino Pin 3
- Other terminal → GND (Ground)

### Wiring Diagram:
```
Arduino Nano          Push Button
┌─────────────┐      
│             │      START BUTTON
│     Pin 2   ├──────┤ ├──────┐
│             │                │
│     Pin 3   ├──────┤ ├──────┤
│             │      STOP BUTTON│
│     GND     ├────────────────┘
│             │
│     USB     ├────── To Computer
└─────────────┘
```

**Note:** The Arduino code uses `INPUT_PULLUP` mode, so you don't need external resistors. The internal pull-up resistors are enabled automatically.

## 💻 Software Setup

### Step 1: Install Arduino IDE
1. Download from: https://www.arduino.cc/en/software
2. Install the Arduino IDE on your computer
3. Open the Arduino IDE

### Step 2: Upload Arduino Code
1. Connect your Arduino Nano to your computer via USB
2. Open `arduino_controller.ino` in Arduino IDE
3. Select your board:
   - Go to **Tools → Board → Arduino AVR Boards → Arduino Nano**
4. Select the processor (if using old bootloader):
   - Go to **Tools → Processor → ATmega328P (Old Bootloader)** or **ATmega328P**
5. Select the correct COM port:
   - Go to **Tools → Port → COM# (Arduino Nano)**
6. Click the **Upload** button (→ arrow icon)
7. Wait for "Done uploading" message

### Step 3: Verify Arduino is Working
1. Open **Tools → Serial Monitor** (or press Ctrl+Shift+M)
2. Set baud rate to **9600** in the bottom right
3. You should see: `Arduino Button Controller Ready`
4. Press the START button → Should display `START`
5. Press the STOP button → Should display `STOP`

### Step 4: Install Python Dependencies
Open PowerShell/Command Prompt and run:
```powershell
pip install pyserial
```

### Step 5: Test with Python
1. Keep Arduino connected via USB
2. Run either:
   - `python main.py` (standalone mode)
   - `python api_backend.py` (web dashboard mode)

3. You should see in the console:
   ```
   [OK] Found Arduino on COM# 
   [INFO] Connected to Arduino on COM#
   ```

4. Press the START button → Console shows: `[ARDUINO] Start Command Received`
5. Press the STOP button → Console shows: `[ARDUINO] Stop Command Received`

## 🎮 How It Works

### Arduino Side:
- Continuously monitors Pin 2 (START) and Pin 3 (STOP)
- When a button is pressed (HIGH → LOW transition), it sends the command via serial
- Uses debouncing to prevent multiple triggers

### Python Side:
- Background thread (`serial_worker()`) runs continuously
- Auto-detects Arduino by scanning COM ports for "Arduino", "CH340", or "USB Serial"
- Listens for "START" or "STOP" messages
- Updates `is_running` state accordingly

### System Behavior:
- **START Button**: 
  - Sets `is_running = True`
  - Emotion detection resumes
  - Camera feed processes faces
  
- **STOP Button**:
  - Sets `is_running = False`
  - Emotion detection pauses
  - Camera feed shows "SYSTEM STOPPED" message

## 🔧 Troubleshooting

### Arduino Not Detected:
1. **Check USB Connection**: Ensure cable is properly connected
2. **Install CH340 Driver** (if using clone Arduino):
   - Download from: http://www.wch.cn/downloads/CH341SER_ZIP.html
3. **Check Device Manager** (Windows):
   - Look for "Ports (COM & LPT)"
   - Arduino should appear as "USB-SERIAL CH340 (COM#)" or "Arduino Nano (COM#)"
4. **Try Different USB Port**: Some USB 3.0 ports may have issues

### Buttons Not Working:
1. **Check Wiring**: Verify connections match the diagram
2. **Test in Serial Monitor**: Open Arduino IDE Serial Monitor and press buttons
3. **Check Button Polarity**: Push buttons are usually non-polarized, but verify

### Python Not Receiving Commands:
1. **Close Arduino IDE Serial Monitor**: Only one program can use the serial port at a time
2. **Check pyserial Installation**: Run `pip list | findstr pyserial`
3. **Manual Port Specification**: If auto-detection fails, modify the code to specify the COM port

### Multiple Triggers:
- If one button press triggers multiple times, increase the debounce delay in `arduino_controller.ino` (line 37 and 44)

## 📝 Code Locations

- **Arduino Code**: `arduino_controller.ino`
- **Python Integration (Standalone)**: `main.py` (lines 119-157)
- **Python Integration (Web API)**: `api_backend.py` (lines 410-454)

## 🎨 Customization

### Change Button Pins:
Edit `arduino_controller.ino`:
```cpp
const int START_BUTTON = 2; // Change to your preferred pin
const int STOP_BUTTON = 3;  // Change to your preferred pin
```

### Add More Buttons:
You can add additional buttons for features like:
- Reset statistics
- Change camera
- Toggle voice feedback
- Take snapshot

### Add LED Indicators:
Add LEDs to show system status:
```cpp
const int LED_RUNNING = 13; // Built-in LED
digitalWrite(LED_RUNNING, HIGH); // Turn on when running
```

## ✅ Quick Test Checklist

- [ ] Arduino Nano connected via USB
- [ ] START button wired to Pin 2 and GND
- [ ] STOP button wired to Pin 3 and GND
- [ ] `arduino_controller.ino` uploaded successfully
- [ ] Serial Monitor shows "Arduino Button Controller Ready"
- [ ] Pressing START shows "START" in Serial Monitor
- [ ] Pressing STOP shows "STOP" in Serial Monitor
- [ ] `pyserial` installed (`pip install pyserial`)
- [ ] Python program detects Arduino on startup
- [ ] START button starts emotion detection
- [ ] STOP button pauses emotion detection

## 🚀 You're All Set!

Your Arduino Nano is now integrated with the emotion detection system. Press START to begin detection and STOP to pause it!

---

**Need Help?** Check the console output for error messages and refer to the troubleshooting section above.
