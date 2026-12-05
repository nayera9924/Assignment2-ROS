#include <Servo.h>

#define SERVO1_PIN 9
#define SERVO2_PIN 10

Servo servo1;
Servo servo2;

String inputLine = "";

void setup() {
  Serial.begin(115200);

  servo1.attach(SERVO1_PIN);
  servo2.attach(SERVO2_PIN);

  servo1.write(90);
  servo2.write(90);

  inputLine.reserve(64);
}

void parseAndMove(const String &line) {
  int commaIndex = line.indexOf(',');
  if (commaIndex <= 0) {
    return; 
  }

  String s1 = line.substring(0, commaIndex);
  String s2 = line.substring(commaIndex + 1);

  s1.trim();
  s2.trim();

  if (s1.length() == 0 || s2.length() == 0) {
    return;
  }

  float deg1 = s1.toFloat();
  float deg2 = s2.toFloat();

  int angle1 = constrain((int)round(deg1), 0, 180);
  int angle2 = constrain((int)round(deg2), 0, 180);

  servo1.write(angle1);
  servo2.write(angle2);
}

void loop() {
  while (Serial.available() > 0) {
    char c = (char)Serial.read();
    if (c == '\n') {
      inputLine.trim();
      if (inputLine.length() > 0) {
        parseAndMove(inputLine);
      }
      inputLine = "";
    } else if (c != '\r') {
      inputLine += c;
      if (inputLine.length() > 60) {
        inputLine = ""; 
      }
    }
  }
}