#!/usr/bin/env python3
"""
MAX7219 4x8x8 LED Matrix CLI Display Tool

Supports command-line arguments and pipe input.

Examples:
    # Direct text
    sudo python3 display.py "HELLO WORLD"

    # Pipe from echo
    echo "Pi 5" | sudo python3 display.py

    # Pipe from system commands
    uptime | sudo python3 display.py
    python3 ../.agents/skills/pi-system-monitor/scripts/system_status.py | sudo python3 display.py

    # Adjust speed and brightness
    sudo python3 display.py -s 20 -b 15 "FAST AND BRIGHT"

    # Repeat scroll 3 times
    sudo python3 display.py -r 3 "AGAIN"
"""

import argparse
import sys
import time

import font5x7
from max7219 import Matrix8x8x4, Scroller


def parse_args():
    parser = argparse.ArgumentParser(
        description="Display scrolling text on MAX7219 4x8x8 LED matrix"
    )
    parser.add_argument(
        "text",
        nargs="?",
        default=None,
        help="Text to display. If omitted, reads from stdin.",
    )
    parser.add_argument(
        "-s", "--speed",
        type=int,
        default=40,
        help="Scroll speed in milliseconds per frame (default: 40)",
    )
    parser.add_argument(
        "-b", "--brightness",
        type=int,
        default=8,
        help="LED brightness 0-15 (default: 8)",
    )
    parser.add_argument(
        "-r", "--repeat",
        type=int,
        default=1,
        help="Number of times to repeat the scroll (default: 1)",
    )
    parser.add_argument(
        "--bus",
        type=int,
        default=0,
        help="SPI bus number (default: 0)",
    )
    parser.add_argument(
        "--device",
        type=int,
        default=0,
        help="SPI device number (default: 0)",
    )
    parser.add_argument(
        "--flip",
        action="store_true",
        help="Flip display vertically",
    )
    parser.add_argument(
        "--reverse",
        action="store_true",
        default=True,
        help="Reverse cascade direction (DIN on the right side) (default: enabled)",
    )
    parser.add_argument(
        "--std-cascade",
        action="store_true",
        help="Use standard cascade direction (disable reverse)",
    )
    parser.add_argument(
        "--static",
        action="store_true",
        help="Static display (no scrolling), text is left-aligned",
    )
    parser.add_argument(
        "--wait",
        type=int,
        default=2,
        help="Seconds to wait after scrolling before exit (default: 2)",
    )
    return parser.parse_args()


def read_input(args_text):
    """Get text from argument or stdin pipe."""
    if args_text is not None:
        return args_text.strip()

    # Check if stdin has data (pipe mode)
    if not sys.stdin.isatty():
        text = sys.stdin.read().strip()
        return text

    return None


def main():
    args = parse_args()
    text = read_input(args.text)

    if not text:
        print("Error: No text provided.", file=sys.stderr)
        print("Usage: sudo python3 display.py 'HELLO'", file=sys.stderr)
        print("       echo 'HELLO' | sudo python3 display.py", file=sys.stderr)
        sys.exit(1)

    # Clean up text: replace tabs/newlines with spaces
    text = text.replace("\n", " ").replace("\r", " ").replace("\t", " ")
    # Collapse multiple spaces
    while "  " in text:
        text = text.replace("  ", " ")

    print(f"[INFO] Displaying: '{text[:60]}{'...' if len(text) > 60 else ''}'")
    print(f"[INFO] Speed: {args.speed}ms | Brightness: {args.brightness} | Repeat: {args.repeat}")

    try:
        matrix = Matrix8x8x4(
            bus=args.bus,
            device=args.device,
            num_cascaded=4,
            brightness=args.brightness,
            flip_vertical=args.flip,
            reverse_cascade=args.reverse and not args.std_cascade,
        )
    except Exception as e:
        print(f"[ERROR] Failed to open SPI: {e}", file=sys.stderr)
        sys.exit(1)

    scroller = Scroller(matrix, font5x7)

    try:
        if args.static:
            scroller.static_text(text)
            time.sleep(args.wait)
        else:
            scroller.scroll_text(text, speed_ms=args.speed, repeats=args.repeat)
    except KeyboardInterrupt:
        pass
    finally:
        matrix.clear()
        time.sleep(0.2)
        matrix.close()

    print("[INFO] Done")


if __name__ == "__main__":
    main()
