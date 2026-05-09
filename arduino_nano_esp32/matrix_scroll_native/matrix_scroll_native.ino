/*
 * MAX7219 4x8x8 LED Matrix - Native Bit-Bang Scroll
 * For Arduino Nano ESP32 (no external libraries)
 * 
 * Wiring:
 *   DIN -> D12
 *   CLK -> D10
 *   CS  -> D13
 *   VCC -> 5V
 *   GND -> GND
 */

#define DIN_PIN     12
#define CLK_PIN     10
#define CS_PIN      13
#define NUM_CHIPS   4
#define NUM_COLS    (NUM_CHIPS * 8)

#define REG_NOOP        0x00
#define REG_DIGIT0      0x01
#define REG_DECODEMODE  0x09
#define REG_INTENSITY   0x0A
#define REG_SCANLIMIT   0x0B
#define REG_SHUTDOWN    0x0C
#define REG_DISPLAYTEST 0x0F

struct Glyph { char c; uint8_t cols[5]; };

const Glyph FONT[] = {
    {' ', {0x00, 0x00, 0x00, 0x00, 0x00}},
    {'!', {0x00, 0x00, 0x5F, 0x00, 0x00}},
    {'0', {0x3E, 0x51, 0x49, 0x45, 0x3E}},
    {'1', {0x00, 0x42, 0x7F, 0x40, 0x00}},
    {'2', {0x42, 0x61, 0x51, 0x49, 0x46}},
    {'3', {0x21, 0x41, 0x45, 0x4B, 0x31}},
    {'4', {0x18, 0x14, 0x12, 0x7F, 0x10}},
    {'5', {0x27, 0x45, 0x45, 0x45, 0x39}},
    {'6', {0x3C, 0x4A, 0x49, 0x49, 0x30}},
    {'7', {0x01, 0x71, 0x09, 0x05, 0x03}},
    {'8', {0x36, 0x49, 0x49, 0x49, 0x36}},
    {'9', {0x06, 0x49, 0x49, 0x29, 0x1E}},
    {'A', {0x3E, 0x09, 0x09, 0x09, 0x3E}},
    {'B', {0x7F, 0x49, 0x49, 0x49, 0x36}},
    {'C', {0x3E, 0x41, 0x41, 0x41, 0x22}},
    {'D', {0x7F, 0x41, 0x41, 0x22, 0x1C}},
    {'E', {0x7F, 0x49, 0x49, 0x49, 0x41}},
    {'F', {0x7F, 0x09, 0x09, 0x09, 0x01}},
    {'G', {0x3E, 0x41, 0x49, 0x49, 0x7A}},
    {'H', {0x7F, 0x08, 0x08, 0x08, 0x7F}},
    {'I', {0x00, 0x41, 0x7F, 0x41, 0x00}},
    {'J', {0x20, 0x40, 0x41, 0x3F, 0x01}},
    {'K', {0x7F, 0x08, 0x14, 0x22, 0x41}},
    {'L', {0x7F, 0x40, 0x40, 0x40, 0x40}},
    {'M', {0x7F, 0x02, 0x0C, 0x02, 0x7F}},
    {'N', {0x7F, 0x04, 0x08, 0x10, 0x7F}},
    {'O', {0x3E, 0x41, 0x41, 0x41, 0x3E}},
    {'P', {0x7F, 0x09, 0x09, 0x09, 0x06}},
    {'Q', {0x3E, 0x41, 0x51, 0x21, 0x5E}},
    {'R', {0x7F, 0x09, 0x19, 0x29, 0x46}},
    {'S', {0x46, 0x49, 0x49, 0x49, 0x31}},
    {'T', {0x01, 0x01, 0x7F, 0x01, 0x01}},
    {'U', {0x3F, 0x40, 0x40, 0x40, 0x3F}},
    {'V', {0x1F, 0x20, 0x40, 0x20, 0x1F}},
    {'W', {0x3F, 0x40, 0x38, 0x40, 0x3F}},
    {'X', {0x63, 0x14, 0x08, 0x14, 0x63}},
    {'Y', {0x07, 0x08, 0x70, 0x08, 0x07}},
    {'Z', {0x61, 0x51, 0x49, 0x45, 0x43}},
    {'a', {0x20, 0x54, 0x54, 0x54, 0x78}},
    {'b', {0x7F, 0x48, 0x44, 0x44, 0x38}},
    {'c', {0x38, 0x44, 0x44, 0x44, 0x20}},
    {'d', {0x38, 0x44, 0x44, 0x48, 0x7F}},
    {'e', {0x38, 0x54, 0x54, 0x54, 0x18}},
    {'f', {0x08, 0x7E, 0x09, 0x01, 0x02}},
    {'g', {0x0C, 0x52, 0x52, 0x52, 0x3E}},
    {'h', {0x7F, 0x08, 0x04, 0x04, 0x78}},
    {'i', {0x00, 0x44, 0x7D, 0x40, 0x00}},
    {'j', {0x20, 0x40, 0x44, 0x3D, 0x00}},
    {'k', {0x7F, 0x10, 0x28, 0x44, 0x00}},
    {'l', {0x00, 0x41, 0x7F, 0x40, 0x00}},
    {'m', {0x7C, 0x04, 0x18, 0x04, 0x78}},
    {'n', {0x7C, 0x08, 0x04, 0x04, 0x78}},
    {'o', {0x38, 0x44, 0x44, 0x44, 0x38}},
    {'p', {0x7C, 0x14, 0x14, 0x14, 0x08}},
    {'q', {0x08, 0x14, 0x14, 0x18, 0x7C}},
    {'r', {0x7C, 0x08, 0x04, 0x04, 0x08}},
    {'s', {0x48, 0x54, 0x54, 0x54, 0x20}},
    {'t', {0x04, 0x3F, 0x44, 0x40, 0x20}},
    {'u', {0x3C, 0x40, 0x40, 0x20, 0x7C}},
    {'v', {0x1C, 0x20, 0x40, 0x20, 0x1C}},
    {'w', {0x3C, 0x40, 0x30, 0x40, 0x3C}},
    {'x', {0x44, 0x28, 0x10, 0x28, 0x44}},
    {'y', {0x0C, 0x50, 0x50, 0x50, 0x3C}},
    {'z', {0x44, 0x64, 0x54, 0x4C, 0x44}},
};
const int FONT_SIZE = sizeof(FONT) / sizeof(FONT[0]);

const char SCROLL_TEXT[] = "Arduino NANO ESP32 Terminal Expension Base";

// ---------------------------------------------------------------------------
// Bit-bang SPI with sufficient CS settle time
// ---------------------------------------------------------------------------
void shiftOut16(uint16_t data) {
    for (int i = 15; i >= 0; i--) {
        digitalWrite(CLK_PIN, LOW);
        digitalWrite(DIN_PIN, (data >> i) & 1);
        delayMicroseconds(1);
        digitalWrite(CLK_PIN, HIGH);
        delayMicroseconds(1);
    }
}

void csSettle() {
    delay(2);  // CRITICAL: 2ms CS high time for MAX7219 latch
}

void sendAll(uint8_t reg, uint8_t data) {
    digitalWrite(CS_PIN, LOW);
    for (int i = 0; i < NUM_CHIPS; i++) {
        shiftOut16(((uint16_t)reg << 8) | data);
    }
    digitalWrite(CS_PIN, HIGH);
    csSettle();
}

// Reverse cascade: chip1 data first (DIN on right side modules)
void writeRow(int row, uint8_t chipData[NUM_CHIPS]) {
    uint8_t rowReg = REG_DIGIT0 + row;
    digitalWrite(CS_PIN, LOW);
    for (int i = 0; i < NUM_CHIPS; i++) {
        shiftOut16(((uint16_t)rowReg << 8) | chipData[i]);
    }
    digitalWrite(CS_PIN, HIGH);
    csSettle();
}

// ---------------------------------------------------------------------------
// Font & Frame
// ---------------------------------------------------------------------------
const uint8_t* getGlyph(char c) {
    for (int i = 0; i < FONT_SIZE; i++) {
        if (FONT[i].c == c) return FONT[i].cols;
    }
    return FONT[0].cols;
}

void drawFrame(const uint8_t columns[NUM_COLS]) {
    for (int row = 0; row < 8; row++) {
        uint8_t chipData[NUM_CHIPS];
        for (int chip = 0; chip < NUM_CHIPS; chip++) {
            uint8_t byteVal = 0;
            int colStart = chip * 8;
            for (int c = 0; c < 8; c++) {
                int colIdx = colStart + c;
                if (columns[colIdx] & (1 << row)) {
                    byteVal |= (1 << (7 - c));
                }
            }
            chipData[chip] = byteVal;
        }
        writeRow(row, chipData);
    }
}

void clearDisplay() {
    for (int r = 0; r < 8; r++) {
        sendAll(REG_DIGIT0 + r, 0x00);
    }
}

// ---------------------------------------------------------------------------
// Scroll
// ---------------------------------------------------------------------------
void scrollText(const char* text, int speedMs) {
    int textLen = strlen(text);
    int maxCols = textLen * 6 + NUM_COLS * 2;
    uint8_t* padded = (uint8_t*)calloc(maxCols, sizeof(uint8_t));
    
    int idx = NUM_COLS;
    for (int i = 0; i < textLen; i++) {
        const uint8_t* glyph = getGlyph(text[i]);
        for (int c = 0; c < 5; c++) {
            padded[idx++] = glyph[c];
        }
        if (i < textLen - 1) padded[idx++] = 0x00;
    }
    int totalCols = idx + NUM_COLS;
    
    for (int offset = 0; offset <= totalCols - NUM_COLS; offset++) {
        uint8_t window[NUM_COLS];
        for (int c = 0; c < NUM_COLS; c++) {
            int src = offset + c;
            window[c] = (src < totalCols) ? padded[src] : 0x00;
        }
        drawFrame(window);
        delay(speedMs);
    }
    
    free(padded);
}

// Static test: draw text left-aligned without scrolling
void staticText(const char* text) {
    int textLen = strlen(text);
    uint8_t columns[NUM_COLS];
    memset(columns, 0, sizeof(columns));
    
    int idx = 0;
    for (int i = 0; i < textLen && idx < NUM_COLS; i++) {
        const uint8_t* glyph = getGlyph(text[i]);
        for (int c = 0; c < 5 && idx < NUM_COLS; c++) {
            columns[idx++] = glyph[c];
        }
        if (idx < NUM_COLS) columns[idx++] = 0x00;
    }
    drawFrame(columns);
}

// ---------------------------------------------------------------------------
// Setup & Loop
// ---------------------------------------------------------------------------
void setup() {
    Serial.begin(115200);
    delay(500);
    
    pinMode(DIN_PIN, OUTPUT);
    pinMode(CLK_PIN, OUTPUT);
    pinMode(CS_PIN, OUTPUT);
    digitalWrite(CS_PIN, HIGH);
    digitalWrite(CLK_PIN, HIGH);
    
    Serial.println("Native MAX7219 Starting...");
    
    sendAll(REG_SHUTDOWN, 0x01);
    sendAll(REG_DECODEMODE, 0x00);
    sendAll(REG_SCANLIMIT, 0x07);
    sendAll(REG_INTENSITY, 0x01);
    clearDisplay();
    
    Serial.println("Init done.");
    
    // STATIC TEST: show "TEST" for 3 seconds to verify display works
    Serial.println("Static test: displaying TEST");
    staticText("TEST");
    delay(3000);
    clearDisplay();
    delay(500);
    
    Serial.println("Starting scroll...");
}

void loop() {
    scrollText(SCROLL_TEXT, 80);  // slower speed for visibility
    delay(300);
}
