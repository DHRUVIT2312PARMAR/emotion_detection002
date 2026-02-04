/*
  Enhanced Arduino Button Controller for Emotion Detector
  - Non-blocking debounce logic
  - Sends command only once per press

  Connect two push buttons:
  - Button 1 (Start): One terminal to Pin 2, other to GND.
  - Button 2 (Stop): One terminal to Pin 3, other to GND.
*/

const int START_BUTTON = 2; // Green Button
const int STOP_BUTTON = 3;  // Red Button

// Variables to track button states
bool lastStartState = HIGH;
bool lastStopState = HIGH;

void setup() {
  // Start serial communication at 9600 baud
  Serial.begin(9600);

  // Initialize buttons as input with pull-up resistors
  pinMode(START_BUTTON, INPUT_PULLUP);
  pinMode(STOP_BUTTON, INPUT_PULLUP);

  Serial.println("Arduino Button Controller Ready");
}

void loop() {
  // Read current states
  bool currentStartState = digitalRead(START_BUTTON);
  bool currentStopState = digitalRead(STOP_BUTTON);

  // Check Start Button (Trigger on Falling Edge: HIGH -> LOW)
  if (currentStartState == LOW && lastStartState == HIGH) {
    Serial.println("START");
    delay(50); // Small debounce delay
  }
  lastStartState = currentStartState;

  // Check Stop Button (Trigger on Falling Edge: HIGH -> LOW)
  if (currentStopState == LOW && lastStopState == HIGH) {
    Serial.println("STOP");
    delay(50); // Small debounce delay
  }
  lastStopState = currentStopState;
}
