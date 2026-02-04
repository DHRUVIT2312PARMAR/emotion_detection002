"""
Arduino Connection Test Script
This script helps you verify that the Arduino is properly connected and sending commands.
"""

import serial
import serial.tools.list_ports
import time

def list_available_ports():
    """List all available COM ports"""
    print("\n" + "="*60)
    print("🔍 SCANNING FOR AVAILABLE COM PORTS")
    print("="*60)
    
    ports = list(serial.tools.list_ports.comports())
    
    if not ports:
        print("❌ No COM ports found!")
        return None
    
    print(f"\n✅ Found {len(ports)} port(s):\n")
    
    for i, port in enumerate(ports, 1):
        print(f"{i}. {port.device}")
        print(f"   Description: {port.description}")
        print(f"   Hardware ID: {port.hwid}")
        
        # Highlight Arduino ports
        if "Arduino" in port.description or "CH340" in port.description or "USB Serial" in port.description:
            print(f"   ⭐ ARDUINO DETECTED!")
        print()
    
    return ports

def test_arduino_connection(port_name):
    """Test connection to Arduino and listen for START/STOP commands"""
    print("\n" + "="*60)
    print(f"🔌 CONNECTING TO {port_name}")
    print("="*60)
    
    try:
        ser = serial.Serial(port_name, 9600, timeout=1)
        print(f"✅ Connected successfully!")
        print(f"\n📡 Listening for commands... (Press Ctrl+C to stop)")
        print("-"*60)
        
        time.sleep(2)  # Wait for Arduino to initialize
        
        while True:
            if ser.in_waiting > 0:
                line = ser.readline().decode('utf-8').strip()
                timestamp = time.strftime("%H:%M:%S")
                
                if line == "START":
                    print(f"[{timestamp}] ✅ START command received!")
                elif line == "STOP":
                    print(f"[{timestamp}] ⛔ STOP command received!")
                elif line:
                    print(f"[{timestamp}] 📨 {line}")
            
            time.sleep(0.1)
    
    except serial.SerialException as e:
        print(f"❌ Error: {e}")
        print("\n💡 Troubleshooting:")
        print("   1. Make sure Arduino is connected via USB")
        print("   2. Close Arduino IDE Serial Monitor if open")
        print("   3. Try a different USB port")
        print("   4. Install CH340 driver if using Arduino clone")
    
    except KeyboardInterrupt:
        print("\n\n⏹️  Test stopped by user")
    
    finally:
        if 'ser' in locals() and ser.is_open:
            ser.close()
            print("🔌 Connection closed")

def auto_detect_arduino():
    """Automatically detect and connect to Arduino"""
    print("\n" + "="*60)
    print("🤖 AUTO-DETECTING ARDUINO")
    print("="*60)
    
    ports = list(serial.tools.list_ports.comports())
    
    for port in ports:
        if "Arduino" in port.description or "CH340" in port.description or "USB Serial" in port.description:
            print(f"\n⭐ Found Arduino on {port.device}")
            return port.device
    
    print("\n❌ No Arduino detected automatically")
    return None

def main():
    print("\n" + "="*60)
    print("🎮 ARDUINO CONNECTION TEST TOOL")
    print("="*60)
    print("\nThis tool will help you:")
    print("  1. Find your Arduino's COM port")
    print("  2. Test the connection")
    print("  3. Verify START/STOP button functionality")
    
    # List all ports
    ports = list_available_ports()
    
    if not ports:
        print("\n❌ No COM ports available. Please connect your Arduino.")
        return
    
    # Try auto-detection first
    arduino_port = auto_detect_arduino()
    
    if arduino_port:
        print(f"\n🎯 Using auto-detected port: {arduino_port}")
        choice = input("\nPress ENTER to connect, or type a different COM port: ").strip()
        if choice:
            arduino_port = choice
    else:
        print("\n📝 Please enter the COM port manually (e.g., COM3, COM4):")
        arduino_port = input("COM port: ").strip()
    
    if not arduino_port:
        print("❌ No port specified. Exiting.")
        return
    
    # Test the connection
    print("\n" + "="*60)
    print("🧪 TESTING ARDUINO CONNECTION")
    print("="*60)
    print("\n📌 Instructions:")
    print("   1. Make sure your Arduino is connected")
    print("   2. Close Arduino IDE Serial Monitor if open")
    print("   3. Press the START button on your Arduino")
    print("   4. Press the STOP button on your Arduino")
    print("   5. Press Ctrl+C to exit when done")
    print("\n" + "="*60)
    
    input("\nPress ENTER to start the test...")
    
    test_arduino_connection(arduino_port)
    
    print("\n" + "="*60)
    print("✅ TEST COMPLETE")
    print("="*60)
    print("\nIf you saw START and STOP messages, your Arduino is working!")
    print("You can now run the main emotion detection program.")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
