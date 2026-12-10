#include <Arduino.h>
#include <cstring>
// No motor outputs configured. Diagnostic commands only.
char command[32];
size_t used = 0;
bool overflow = false;
void setup() { Serial.begin(115200); Serial.println("CineMotion Core: motion disabled"); }
void loop() {
  while (Serial.available()) {
    char c = static_cast<char>(Serial.read());
    if (c == '\r') continue;
    if (c == '\n') {
      command[used] = '\0';
      if (overflow) Serial.println("ERR line too long");
      else if (!strcmp(command, "PING")) Serial.println("PONG");
      else if (!strcmp(command, "STATUS")) Serial.println("{\"mode\":\"diagnostic\",\"motion_enabled\":false}");
      else Serial.println("ERR motion disabled or unknown command");
      used = 0; overflow = false;
    } else if (used < sizeof(command)-1 && !overflow) command[used++] = c;
    else overflow = true;
  }
  delay(5);
}
