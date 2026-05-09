#!/usr/bin/env python3
"""
MAX7219 Cascade Direction Tester
Lights up each chip with a unique pattern to identify wiring issues.
"""

import spidev
import time

SPI_BUS = 0
SPI_DEVICE = 0
NUM_CHIPS = 4

REG_NOOP = 0x00
REG_DIGIT0 = 0x01
REG_DIGIT7 = 0x08
REG_DECODEMODE = 0x09
REG_INTENSITY = 0x0A
REG_SCANLIMIT = 0x0B
REG_SHUTDOWN = 0x0C
REG_DISPLAYTEST = 0x0F


def init_spi():
    spi = spidev.SpiDev()
    spi.open(SPI_BUS, SPI_DEVICE)
    spi.max_speed_hz = 1000000
    spi.mode = 0
    return spi


def send_all(spi, reg, data):
    spi.xfer2([reg, data] * NUM_CHIPS)


def clear_all(spi):
    for row in range(8):
        send_all(spi, REG_DIGIT0 + row, 0x00)


def light_chip_normal(spi, chip_index, pattern_byte):
    """
    Send payload assuming standard cascade direction.
    chip_index 0 = leftmost (first in visual order), 3 = rightmost.
    Payload order: chip4, chip3, chip2, chip1 (right to left)
    """
    payload = []
    for i in range(NUM_CHIPS - 1, -1, -1):
        if i == chip_index:
            payload.extend([REG_DIGIT0, pattern_byte])
        else:
            payload.extend([REG_NOOP, 0x00])
    spi.xfer2(payload)


def light_chip_reversed(spi, chip_index, pattern_byte):
    """
    Send payload with REVERSED cascade direction.
    chip_index 0 = leftmost, 3 = rightmost.
    Payload order: chip1, chip2, chip3, chip4 (left to right)
    """
    payload = []
    for i in range(NUM_CHIPS):
        if i == chip_index:
            payload.extend([REG_DIGIT0, pattern_byte])
        else:
            payload.extend([REG_NOOP, 0x00])
    spi.xfer2(payload)


def draw_pattern_on_all(spi, pattern):
    """Draw same pattern on all chips (like current behavior)."""
    for row in range(8):
        send_all(spi, REG_DIGIT0 + row, pattern[row])


def main():
    print("=" * 60)
    print("MAX7219 Cascade Direction Test")
    print("=" * 60)
    print()
    print("Expected wiring:")
    print("  Pi MOSI -> Module1 DIN")
    print("  Module1 DOUT -> Module2 DIN")
    print("  Module2 DOUT -> Module3 DIN")
    print("  Module3 DOUT -> Module4 DIN")
    print()

    spi = init_spi()

    # Init
    send_all(spi, REG_SHUTDOWN, 0x01)
    send_all(spi, REG_DECODEMODE, 0x00)
    send_all(spi, REG_SCANLIMIT, 0x07)
    send_all(spi, REG_INTENSITY, 0x0F)
    clear_all(spi)
    time.sleep(0.2)

    # Pattern definitions for each chip (unique so you can tell them apart)
    # Pattern for Digit0 (top row) only
    PATTERNS = [0x81, 0x42, 0x24, 0x18]  # Different bit patterns

    print("TEST A: Standard cascade direction")
    print("(Sending chip4 data first, chip1 data last)")
    print("If your DIN->DOUT chain goes left-to-right, this should work.")
    print()

    for i in range(NUM_CHIPS):
        clear_all(spi)
        time.sleep(0.2)
        print(f"  -> Lighting CHIP {i+1} (pattern: {hex(PATTERNS[i])})")
        light_chip_normal(spi, i, PATTERNS[i])
        time.sleep(2)

    clear_all(spi)
    time.sleep(0.5)

    print()
    print("TEST B: Reversed cascade direction")
    print("(Sending chip1 data first, chip4 data last)")
    print("If your DIN->DOUT chain goes right-to-left, this should work.")
    print()

    for i in range(NUM_CHIPS):
        clear_all(spi)
        time.sleep(0.2)
        print(f"  -> Lighting CHIP {i+1} (pattern: {hex(PATTERNS[i])})")
        light_chip_reversed(spi, i, PATTERNS[i])
        time.sleep(2)

    clear_all(spi)
    time.sleep(0.5)

    print()
    print("TEST C: All chips same pattern (your current issue)")
    print("  -> Drawing same pattern on ALL chips")
    pattern = [0xFF, 0x81, 0x81, 0x81, 0x81, 0x81, 0x81, 0xFF]
    draw_pattern_on_all(spi, pattern)
    time.sleep(3)

    clear_all(spi)
    send_all(spi, REG_SHUTDOWN, 0x00)
    spi.close()

    print()
    print("=" * 60)
    print("DIAGNOSIS:")
    print()
    print("  If TEST A worked (light moved left-to-right):")
    print("    -> Your cascade direction is STANDARD. No code change needed.")
    print()
    print("  If TEST B worked (light moved left-to-right):")
    print("    -> Your cascade direction is REVERSED. I will fix the code.")
    print()
    print("  If ALL screens lit together in BOTH tests:")
    print("    -> Your modules are PARALLEL, not cascaded!")
    print("       Check: Module1 DOUT must connect to Module2 DIN, etc.")
    print("       If modules have no DOUT connection, they can't cascade.")
    print("=" * 60)


if __name__ == "__main__":
    main()
