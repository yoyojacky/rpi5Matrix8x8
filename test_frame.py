#!/usr/bin/env python3
"""
Frame refresh test: draw 4 different patterns on the 4 screens.
If cascading + CS timing is correct, each screen shows a unique pattern.
"""

import spidev
import time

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


def init():
    spi = spidev.SpiDev()
    spi.open(SPI_BUS, SPI_DEVICE)
    spi.max_speed_hz = 1000000
    spi.mode = 0

    def write_all(reg, data):
        spi.xfer2([reg, data] * NUM_CHIPS)

    write_all(REG_SHUTDOWN, 0x01)
    write_all(REG_DECODEMODE, 0x00)
    write_all(REG_SCANLIMIT, 0x07)
    write_all(REG_INTENSITY, 0x0F)

    for row in range(8):
        write_all(REG_DIGIT0 + row, 0x00)

    return spi


def draw_frame(spi, columns):
    """Same logic as max7219.py draw_frame"""
    for row in range(8):
        chip_data = []
        for chip in range(NUM_CHIPS):
            col_start = chip * 8
            byte_val = 0
            for c in range(8):
                col_idx = col_start + c
                if columns[col_idx] & (1 << row):
                    byte_val |= (1 << (7 - c))
            chip_data.append(byte_val)

        # Standard cascade: chip4 data first, chip1 data last
        row_reg = REG_DIGIT0 + row
        payload = []
        for i in range(NUM_CHIPS - 1, -1, -1):
            payload.extend([row_reg, chip_data[i]])
        spi.xfer2(payload)

        # CS settle delay
        time.sleep(0.001)


def main():
    print("Frame refresh test: 4 different patterns on 4 screens")
    spi = init()

    # Build a 32-column frame:
    # Chip1 (cols 0-7)  : pattern 0x01 (top stripe)
    # Chip2 (cols 8-15) : pattern 0x02 (2nd stripe)
    # Chip3 (cols 16-23): pattern 0x04 (3rd stripe)
    # Chip4 (cols 24-31): pattern 0x08 (4th stripe)
    columns = []
    for chip in range(NUM_CHIPS):
        pattern = 1 << chip  # 0x01, 0x02, 0x04, 0x08
        for c in range(8):
            columns.append(pattern)

    print("Drawing frame... (should see 4 different horizontal stripes)")
    draw_frame(spi, columns)
    time.sleep(3)

    # Now draw digits '1','2','3','4' on each chip using font-like patterns
    digit_patterns = [
        (0x00,0x42,0x7F,0x40,0x00,0x00,0x00,0x00),  # '1' on chip1 cols
        (0x42,0x61,0x51,0x49,0x46,0x00,0x00,0x00),  # '2' on chip2 cols
        (0x21,0x41,0x45,0x4B,0x31,0x00,0x00,0x00),  # '3' on chip3 cols
        (0x18,0x14,0x12,0x7F,0x10,0x00,0x00,0x00),  # '4' on chip4 cols
    ]

    # Interleave: each chip gets its own 8 columns of digit data
    columns2 = []
    for chip in range(NUM_CHIPS):
        pat = digit_patterns[chip]
        # Pad or truncate to 8 columns
        cols = list(pat) + [0x00] * (8 - len(pat))
        columns2.extend(cols[:8])

    print("Drawing digits 1-2-3-4...")
    draw_frame(spi, columns2)
    time.sleep(3)

    # Clear
    for row in range(8):
        spi.xfer2([REG_DIGIT0 + row, 0x00] * NUM_CHIPS)
        time.sleep(0.001)
    spi.xfer2([REG_SHUTDOWN, 0x00] * NUM_CHIPS)
    spi.close()
    print("Done.")


if __name__ == "__main__":
    main()
