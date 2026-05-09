#!/usr/bin/env python3
"""
MAX7219 driver for cascaded 8x8 LED matrices on Raspberry Pi SPI.

Wiring (SPI0):
    MAX7219 DIN  ->  GPIO10 (MOSI)
    MAX7219 CLK  ->  GPIO11 (SCLK)
    MAX7219 CS   ->  GPIO8  (CE0)
    MAX7219 VCC  ->  3.3V or 5V
    MAX7219 GND  ->  GND

For 4 cascaded modules, data shifts through DIN->DOUT chain.
"""

import spidev
import time


class Matrix8x8x4:
    # MAX7219 register addresses
    REG_NOOP        = 0x00
    REG_DIGIT0      = 0x01
    REG_DIGIT7      = 0x08
    REG_DECODEMODE  = 0x09
    REG_INTENSITY   = 0x0A
    REG_SCANLIMIT   = 0x0B
    REG_SHUTDOWN    = 0x0C
    REG_DISPLAYTEST = 0x0F

    def __init__(self, bus=0, device=0, num_cascaded=4, brightness=8, flip_vertical=False, reverse_cascade=False):
        """
        Initialize MAX7219 cascaded display.

        Args:
            bus: SPI bus number
            device: SPI chip-select (0 = CE0, 1 = CE1)
            num_cascaded: Number of 8x8 modules in the chain
            brightness: 0 (dim) to 15 (bright)
            flip_vertical: Flip display top-to-bottom if text appears upside down
        """
        self.num_cascaded = num_cascaded
        self.num_cols = num_cascaded * 8
        self.flip_vertical = flip_vertical
        self.reverse_cascade = reverse_cascade

        self.spi = spidev.SpiDev()
        self.spi.open(bus, device)
        self.spi.max_speed_hz = 1000000   # 1 MHz stable for cascaded modules
        self.spi.mode = 0

        self._init_display(brightness)
        self.clear()

    def _init_display(self, brightness):
        """Send initialization sequence to all chips."""
        self._write_all(self.REG_DECODEMODE,  0x00)   # No BCD decode (matrix mode)
        self._write_all(self.REG_SCANLIMIT,   0x07)   # Scan all 8 rows
        self._write_all(self.REG_INTENSITY,   brightness & 0x0F)
        self._write_all(self.REG_DISPLAYTEST, 0x00)   # Normal operation
        self._write_all(self.REG_SHUTDOWN,    0x01)   # Exit shutdown mode

    def _write_all(self, reg, data):
        """Broadcast same register+data to every chip in the chain."""
        payload = [reg, data] * self.num_cascaded
        self.spi.xfer2(payload)

    def _write_row(self, row, chip_data):
        """
        Write a single row across all cascaded chips.

        Args:
            row: 0-7 (display row index)
            chip_data: list of 1-byte values, chip_data[0] = leftmost chip
        """
        row_reg = self.REG_DIGIT0 + row
        payload = []
        if self.reverse_cascade:
            # Reverse: leftmost chip data first, rightmost last
            for i in range(self.num_cascaded):
                payload.extend([row_reg, chip_data[i]])
        else:
            # Standard: rightmost chip data first, leftmost last
            for i in range(self.num_cascaded - 1, -1, -1):
                payload.extend([row_reg, chip_data[i]])
        self.spi.xfer2(payload)

    def clear(self):
        """Turn off all LEDs."""
        for r in range(8):
            self._write_all(self.REG_DIGIT0 + r, 0x00)

    def set_brightness(self, level):
        """Set global brightness, 0-15."""
        self._write_all(self.REG_INTENSITY, level & 0x0F)

    def draw_frame(self, columns):
        """
        Render a frame from a column bitmap.

        Args:
            columns: list of 32 integers (one per column).
                     Bit 0 = top row, bit 7 = bottom row.
        """
        if len(columns) != self.num_cols:
            raise ValueError(f"Expected {self.num_cols} columns, got {len(columns)}")

        for row in range(8):
            chip_data = []
            for chip in range(self.num_cascaded):
                col_start = chip * 8
                byte_val = 0
                for c in range(8):
                    col_idx = col_start + c
                    if columns[col_idx] & (1 << row):
                        byte_val |= (1 << (7 - c))  # MSB left on the chip
                chip_data.append(byte_val)

            if self.flip_vertical:
                self._write_row(7 - row, chip_data)
            else:
                self._write_row(row, chip_data)

            # CRITICAL: short delay between rows so MAX7219 CS has time to settle
            time.sleep(0.001)

    def close(self):
        """Shutdown and release SPI."""
        self.clear()
        self._write_all(self.REG_SHUTDOWN, 0x00)
        self.spi.close()


class Scroller:
    """Scroll text across the Matrix8x8x4 display."""

    def __init__(self, matrix, font_module):
        self.matrix = matrix
        self.font = font_module

    def scroll_text(self, text, speed_ms=40, repeats=1):
        """
        Scroll a text string from right to left.

        Args:
            text: string to display
            speed_ms: delay between frames in milliseconds
            repeats: how many times to repeat the scroll
        """
        columns = self.font.text_to_columns(text, spacing=1)
        text_width = len(columns)
        screen_width = self.matrix.num_cols

        # Pad with blank screen on both sides for smooth entry/exit
        padded = [0x00] * screen_width + columns + [0x00] * screen_width

        for _ in range(repeats):
            # Slide window from right to left
            for offset in range(len(padded) - screen_width):
                window = padded[offset:offset + screen_width]
                self.matrix.draw_frame(window)
                time.sleep(speed_ms / 1000.0)

    def static_text(self, text):
        """Display text left-aligned (truncated or padded to fit)."""
        columns = self.font.text_to_columns(text, spacing=1)
        screen_width = self.matrix.num_cols

        if len(columns) < screen_width:
            columns = columns + [0x00] * (screen_width - len(columns))
        else:
            columns = columns[:screen_width]

        self.matrix.draw_frame(columns)
