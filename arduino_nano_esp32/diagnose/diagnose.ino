/*
 * MAX7219 Raw Diagnostic - Low Brightness Version
 * Tests cascade chain without overloading Arduino 5V
 */

#define DIN_PIN  11
#define CLK_PIN  13
#define CS_PIN   10
#define NUM_CHIPS 4

#define REG_DECODEMODE  0x09
#define REG_INTENSITY   0x0A
#define REG_SCANLIMIT   0x0B
#define REG_SHUTDOWN    0x0C
#define REG_DISPLAYTEST 0x0F
#define REG_DIGIT0      0x01

void shiftOut16(uint16_t data) {
  for (int i = 15; i >= 0; i--) {
    digitalWrite(CLK_PIN, LOW);
    digitalWrite(DIN_PIN, (data >> i) & 1);
    delayMicroseconds(1);
    digitalWrite(CLK_PIN, HIGH);
    delayMicroseconds(1);
  }
}

void sendAll(uint8_t reg, uint8_t data) {
  digitalWrite(CS_PIN, LOW);
  for (int i = 0; i < NUM_CHIPS; i++) {
    shiftOut16(((uint16_t)reg << 8) | data);
  }
  digitalWrite(CS_PIN, HIGH);
  delayMicroseconds(10);
}

void lightChip(int chipIndex, uint8_t pattern) {
  // Send NOOP to all chips except target
  // chipIndex 0 = first chip (DIN side), 3 = last chip
  digitalWrite(CS_PIN, LOW);
  for (int i = NUM_CHIPS - 1; i >= 0; i--) {
    if (i == chipIndex) {
      shiftOut16(((uint16_t)REG_DIGIT0 << 8) | pattern);
    } else {
      shiftOut16(((uint16_t)0x00 << 8) | 0x00);  // NOOP
    }
  }
  digitalWrite(CS_PIN, HIGH);
  delayMicroseconds(10);
}

void setup() {
  Serial.begin(115200);
  delay(500);
  
  pinMode(DIN_PIN, OUTPUT);
  pinMode(CLK_PIN, OUTPUT);
  pinMode(CS_PIN, OUTPUT);
  digitalWrite(CS_PIN, HIGH);
  digitalWrite(CLK_PIN, HIGH);
  
  Serial.println("=== MAX7219 Low-Brightness Diagnostic ===");
  
  sendAll(REG_SHUTDOWN, 0x01);
  delay(50);
  sendAll(REG_DECODEMODE, 0x00);
  delay(50);
  sendAll(REG_SCANLIMIT, 0x07);
  delay(50);
  
  // LOW brightness to save power
  sendAll(REG_INTENSITY, 0x01);
  delay(50);
  
  // Clear
  for (int r = 0; r < 8; r++) {
    sendAll(REG_DIGIT0 + r, 0x00);
  }
  delay(200);
  
  Serial.println("TEST 1: All 4 chips low-brightness test");
  sendAll(REG_DISPLAYTEST, 0x01);
  delay(3000);
  sendAll(REG_DISPLAYTEST, 0x00);
  
  Serial.println("TEST 2: Light up chip 1 (DIN side)");
  lightChip(0, 0xFF);
  delay(1500);
  
  Serial.println("TEST 3: Light up chip 2");
  lightChip(1, 0xFF);
  delay(1500);
  
  Serial.println("TEST 4: Light up chip 3");
  lightChip(2, 0xFF);
  delay(1500);
  
  Serial.println("TEST 5: Light up chip 4 (far end)");
  lightChip(3, 0xFF);
  delay(1500);
  
  // Clear and shutdown
  for (int r = 0; r < 8; r++) {
    sendAll(REG_DIGIT0 + r, 0x00);
  }
  sendAll(REG_SHUTDOWN, 0x00);
  
  Serial.println("Done.");
  Serial.println("If only chip 1 lit: cascade DOUT->DIN chain may be broken.");
  Serial.println("If none lit: check wiring/power.");
}

void loop() {}
