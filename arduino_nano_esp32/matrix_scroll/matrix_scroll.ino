/*
 * MAX7219 4x8x8 LED Matrix Scroll Display
 * For Arduino Nano ESP32
 * 
 * Uses SOFTWARE SPI to avoid ESP32-S3 hardware SPI pin conflicts.
 * 
 * Wiring:
 *   DIN -> D12
 *   CLK -> D10
 *   CS  -> D13
 *   VCC -> 5V
 *   GND -> GND
 * 
 * Libraries:
 *   - MD_MAX72XX by MajicDesigns
 *   - MD_Parola by MajicDesigns
 */

#include <MD_Parola.h>
#include <MD_MAX72xx.h>
#include <SPI.h>

// ---------------------------------------------------------------------------
// Pin definitions (Software SPI - any GPIO works)
// ---------------------------------------------------------------------------
#define DIN_PIN     12      // D12 -> DIN
#define CLK_PIN     10      // D10 -> CLK
#define CS_PIN      13      // D13 -> CS

#define HARDWARE_TYPE MD_MAX72XX::FC16_HW
#define MAX_DEVICES 4

const char SCROLL_TEXT[] = "Arduino NANO ESP32 Terminal Expension Base";

// Software SPI constructor: (type, data, clk, cs, num_devices)
MD_Parola P = MD_Parola(HARDWARE_TYPE, DIN_PIN, CLK_PIN, CS_PIN, MAX_DEVICES);

void setup() {
  Serial.begin(115200);
  delay(500);
  Serial.println("MAX7219 Matrix Scroll - Software SPI");
  Serial.print("Displaying: ");
  Serial.println(SCROLL_TEXT);

  P.begin();
  P.setIntensity(1);          // Low brightness for Arduino 5V power
  P.setTextAlignment(PA_CENTER);
  P.displayClear();

  P.displayScroll(SCROLL_TEXT, PA_CENTER, PA_SCROLL_LEFT, 50);
}

void loop() {
  if (P.displayAnimate()) {
    P.displayReset();
  }
}
