#!/usr/bin/env python3
"""
MAX7219 4x8x8 LED Matrix Terminal Display

Displays scrolling English text received from the terminal on a cascaded
4-module MAX7219 8x8 dot matrix (32x8 total resolution).

Hardware: Raspberry Pi SPI0 -> MAX7219 DIN/CLK/CS
"""

import sys
import time
import threading

import font5x7
from max7219 import Matrix8x8x4, Scroller

# ---------------------------------------------------------------------------
# Default configuration
# ---------------------------------------------------------------------------
SPI_BUS = 0           # Raspberry Pi SPI0 bus
SPI_DEVICE = 0        # CE0 (GPIO8)
BRIGHTNESS = 8        # 0-15
SCROLL_SPEED = 40     # milliseconds between frames

WELCOME_TEXT = "HELLO"


class MatrixTerminal:
    def __init__(self):
        print("[INFO] Initializing MAX7219 8x8x4 matrix on SPI bus {}, device {} ...".format(SPI_BUS, SPI_DEVICE))
        try:
            self.matrix = Matrix8x8x4(
                bus=SPI_BUS,
                device=SPI_DEVICE,
                num_cascaded=4,
                brightness=BRIGHTNESS,
                flip_vertical=False,      # Set True if text appears upside down
                reverse_cascade=True,     # DIN module is on the RIGHT, so reverse cascade order
            )
        except Exception as e:
            print("[ERROR] Failed to open SPI: {}".format(e))
            sys.exit(1)

        self.scroller = Scroller(self.matrix, font5x7)
        self.speed_ms = SCROLL_SPEED
        self.running = True
        self._display_lock = threading.Lock()

        # Show startup sequence
        self._startup_anim()

    def _startup_anim(self):
        """Brief visual boot sequence."""
        # Light up each module one by one
        for chip in range(4):
            cols = [0x00] * 32
            for c in range(8):
                cols[chip * 8 + c] = 0xFF
            self.matrix.draw_frame(cols)
            time.sleep(0.15)

        time.sleep(0.2)
        self.matrix.clear()
        time.sleep(0.1)

        # Show welcome text statically then scroll it away
        self.scroller.static_text(WELCOME_TEXT)
        time.sleep(0.8)
        self.scroller.scroll_text(WELCOME_TEXT, speed_ms=self.speed_ms, repeats=1)
        self.matrix.clear()

    def show_text(self, text):
        """Scroll the given text across the matrix."""
        if not text:
            return
        with self._display_lock:
            print('[DISPLAY] "{}"'.format(text))
            self.scroller.scroll_text(text, speed_ms=self.speed_ms, repeats=1)
            self.matrix.clear()

    def set_brightness(self, level):
        level = max(0, min(15, int(level)))
        self.matrix.set_brightness(level)
        print("[OK] Brightness set to {}".format(level))

    def set_speed(self, ms):
        self.speed_ms = max(10, int(ms))
        print("[OK] Scroll speed set to {} ms".format(self.speed_ms))

    def run(self):
        print("\n" + "=" * 50)
        print("  MAX7219 4x8x8 LED Matrix Terminal Display")
        print("=" * 50)
        print("Type text and press Enter to display.")
        print("Commands:")
        print("  :quit          Exit program")
        print("  :clear         Clear screen")
        print("  :bright N      Set brightness 0-15")
        print("  :speed MS      Set scroll speed (ms)")
        print("  :flip          Toggle vertical flip")
        print("=" * 50 + "\n")

        while self.running:
            try:
                line = input("> ").strip()
            except (EOFError, KeyboardInterrupt):
                print()
                break

            if not line:
                continue

            # Handle commands
            if line.startswith(":"):
                self._handle_command(line)
                continue

            # Normal text -> scroll it
            self.show_text(line)

        self.shutdown()

    def _handle_command(self, cmd):
        parts = cmd[1:].split()
        action = parts[0].lower() if parts else ""

        if action in ("quit", "q", "exit"):
            self.running = False

        elif action == "clear":
            self.matrix.clear()
            print("[OK] Screen cleared")

        elif action == "bright":
            if len(parts) >= 2:
                self.set_brightness(parts[1])
            else:
                print("[USAGE] :bright N   (0-15)")

        elif action == "speed":
            if len(parts) >= 2:
                self.set_speed(parts[1])
            else:
                print("[USAGE] :speed MS   (e.g. 40)")

        elif action == "flip":
            self.matrix.flip_vertical = not self.matrix.flip_vertical
            print("[OK] Vertical flip: {}".format(self.matrix.flip_vertical))

        else:
            print("[UNKNOWN] Command: {}".format(cmd))

    def shutdown(self):
        print("[INFO] Shutting down matrix...")
        self.matrix.clear()
        time.sleep(0.1)
        self.matrix.close()
        print("[INFO] Done. Goodbye!")


def main():
    app = MatrixTerminal()
    app.run()


if __name__ == "__main__":
    main()
