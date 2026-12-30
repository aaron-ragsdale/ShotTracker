# Rev A bring-up firmware

This initial Arduino sketch uses the same GPIO assignments for both Rev A and Rev B. Rev B moves the ESP32 to the back of the board without changing its electrical pin map. It is a bench-level diagnostic, not the shot detection classifier. It captures JPEG frames and measures left-channel INMP441 I2S amplitude, printing per-second capture counts, bytes, and a peak level. No raw audio is stored or transmitted.

Use Arduino IDE 2.x with Espressif Arduino-ESP32 3.x board package, select ESP32S3 Dev Module, match flash to the N8R8/N16R8 board, select OPI PSRAM, and use its USB/UART serial port. Serial monitor 115200 baud. For the first test disconnect J6 external power and use USB. Start at QVGA, then test VGA once stable. Verify the breakout's XCLK jumper is EXT.

The sketch is intentionally a minimal starting point and has not been compiled or run on hardware in this workspace. Measure sustained camera+audio throughput and dropped frames on the physical PCB. Actual peak levels depend on the module and gain; do not interpret them directly as shot outcomes. Next step: add timestamped event fusion, web calibration and BLE results.
