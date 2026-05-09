/*
 * LedControl Test for MAX7219 on Arduino Nano ESP32
 * 
 * Wiring:
 *   DIN -> D12
 *   CLK -> D10
 *   CS  -> D13
 *   VCC -> 5V
 *   GND -> GND
 */

#include <LedControl.h>

// DIN, CLK, CS, number of devices
LedControl lc = LedControl(12, 10, 13, 4);

void setup() {
  Serial.begin(115200);
  delay(500);
  Serial.println("LedControl Test Starting...");

  // Wake up all 4 devices
  for (int i = 0; i < 4; i++) {
    lc.shutdown(i, false);
    lc.setIntensity(i, 1);   // Low brightness
    lc.clearDisplay(i);
  }

  Serial.println("All devices initialized");

  // Test 1: Light top row on device 0 (DIN side)
  Serial.println("Test 1: Device 0 top row");
  lc.setRow(0, 0, 0xFF);
  delay(1000);

  // Test 2: Light top row on device 3 (far end)
  Serial.println("Test 2: Device 3 top row");
  lc.setRow(3, 0, 0xFF);
  delay(1000);

  // Test 3: Checkerboard pattern on all
  Serial.println("Test 3: Checkerboard");
  for (int dev = 0; dev < 4; dev++) {
    for (int row = 0; row < 8; row++) {
      lc.setRow(dev, row, (row % 2 == 0) ? 0xAA : 0x55);
    }
  }
  delay(2000);

  // Clear
  for (int i = 0; i < 4; i++) {
    lc.clearDisplay(i);
  }
  
  Serial.println("Test complete. If you saw patterns, hardware is OK.");
}

void loop() {
  // Nothing
}
