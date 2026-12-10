#include <Arduino.h>
// Safe scaffold: no motor pins configured and no motion commands accepted.
void setup() { Serial.begin(115200); Serial.println("CineMotion simulation-only firmware scaffold"); }
void loop() {
  if (Serial.available()) {
    Serial.read();
    Serial.println("Motion disabled: hardware commissioning required");
  }
  delay(10);
}
