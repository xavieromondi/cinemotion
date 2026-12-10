# CineMotion Core
ESP32 Arduino/PlatformIO firmware. This is a diagnostic scaffold, not a motor controller.
Run from firmware/: pio run. Upload only to an unconnected development board with pio run -t upload; monitor with pio device monitor.
Serial commands: STATUS, PING. No motor outputs or movement commands. Future commissioning requires independently verified safety hardware and a reviewed pinout.
