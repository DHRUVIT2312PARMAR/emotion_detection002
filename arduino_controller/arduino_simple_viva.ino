#define START_BTN 2
#define STOP_BTN 3

void setup() {
  pinMode(START_BTN, INPUT_PULLUP);
  pinMode(STOP_BTN, INPUT_PULLUP);
  Serial.begin(9600);
}

void loop() {
  if (digitalRead(START_BTN) == LOW) {
    Serial.println("START");
    delay(500);
  }

  if (digitalRead(STOP_BTN) == LOW) {
    Serial.println("STOP");
    delay(500);
  }
}
