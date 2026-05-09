#!/usr/bin/env python3
"""
MAX7219 Hardware Diagnostic - Non-interactive version
"""

import spidev
import time
import sys

SPI_BUS = 0
SPI_DEVICE = 0
NUM_CHIPS = 4

REG_NOOP = 0x00
REG_DIGIT0 = 0x01
REG_DECODEMODE = 0x09
REG_INTENSITY = 0x0A
REG_SCANLIMIT = 0x0B
REG_SHUTDOWN = 0x0C
REG_DISPLAYTEST = 0x0F


def send_cmd(spi, reg, data):
    spi.xfer2([reg, data] * NUM_CHIPS)


def main():
    print("=" * 50)
    print("MAX7219 Diagnostic")
    print("=" * 50)

    try:
        spi = spidev.SpiDev()
        spi.open(SPI_BUS, SPI_DEVICE)
        spi.max_speed_hz = 1000000  # 1 MHz
        spi.mode = 0
        print("[OK] SPI opened")
    except Exception as e:
        print(f"[FAIL] SPI: {e}")
        return

    # Initialize
    send_cmd(spi, REG_SHUTDOWN, 0x01)
    send_cmd(spi, REG_DECODEMODE, 0x00)
    send_cmd(spi, REG_SCANLIMIT, 0x07)
    send_cmd(spi, REG_INTENSITY, 0x0F)
    time.sleep(0.05)
    print("[OK] Initialized")

    # TEST 1: All LEDs ON (Display Test mode)
    print("\n>>> TEST 1: DISPLAY TEST (all LEDs should light up for 3 seconds)")
    send_cmd(spi, REG_DISPLAYTEST, 0x01)
    time.sleep(3)

    # TEST 2: Clear, then light up row 0 on all chips
    print(">>> TEST 2: Row 0 on all chips (top row should light up)")
    send_cmd(spi, REG_DISPLAYTEST, 0x00)
    for row in range(8):
        send_cmd(spi, REG_DIGIT0 + row, 0x00)
    time.sleep(0.2)
    send_cmd(spi, REG_DIGIT0, 0xFF)
    time.sleep(2)

    # TEST 3: Light up chip 1 only (leftmost)
    print(">>> TEST 3: Chip 1 only (leftmost 8x8 block)")
    for row in range(8):
        send_cmd(spi, REG_DIGIT0 + row, 0x00)
    time.sleep(0.2)
    # Payload: chip4 NOOP, chip3 NOOP, chip2 NOOP, chip1 DIGIT0=0xFF
    spi.xfer2([REG_NOOP, 0x00, REG_NOOP, 0x00, REG_NOOP, 0x00, REG_DIGIT0, 0xFF])
    time.sleep(2)

    # TEST 4: Light up chip 4 only (rightmost)
    print(">>> TEST 4: Chip 4 only (rightmost 8x8 block)")
    for row in range(8):
        send_cmd(spi, REG_DIGIT0 + row, 0x00)
    time.sleep(0.2)
    # Payload: chip4 DIGIT0=0xFF, chip3 NOOP, chip2 NOOP, chip1 NOOP
    spi.xfer2([REG_DIGIT0, 0xFF, REG_NOOP, 0x00, REG_NOOP, 0x00, REG_NOOP, 0x00])
    time.sleep(2)

    # Cleanup
    print("\n>>> Cleaning up...")
    for row in range(8):
        send_cmd(spi, REG_DIGIT0 + row, 0x00)
    send_cmd(spi, REG_SHUTDOWN, 0x00)
    spi.close()
    print("[OK] Done")
    print()
    print("=" * 50)
    print("RESULT GUIDE:")
    print("  Test 1 all lit     -> SPI/wiring/power GOOD")
    print("  Test 1 nothing     -> Check GND common, CS wire, chip orientation")
    print("  Test 3/4 reversed  -> Swap DIN/DOUT direction between modules")
    print("=" * 50)


if __name__ == "__main__":
    main()
