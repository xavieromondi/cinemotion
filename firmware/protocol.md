# Diagnostic protocol
USB serial 115200 baud, newline-delimited ASCII. PING returns PONG. STATUS returns JSON with motion_enabled false. Unknown or oversized commands rejected. Future protocol must include sequence IDs, watchdog, independent limits, fault latch, homing and explicit commissioning. Software stop is not an emergency stop.
