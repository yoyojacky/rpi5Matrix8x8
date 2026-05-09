#!/usr/bin/env python3
"""
Offline test: render text to ASCII art to verify font & layout logic.
No SPI hardware required.
"""

import font5x7


def render_to_ascii(columns, width=32):
    """Render column bitmap to ASCII art."""
    lines = []
    for row in range(8):
        line = ""
        for c in range(width):
            if c < len(columns):
                pixel = (columns[c] >> row) & 1
                line += "██" if pixel else "  "
            else:
                line += "  "
        lines.append(line)
    return "\n".join(lines)


def test_scroll(text):
    columns = font5x7.text_to_columns(text, spacing=1)
    screen_width = 32
    padded = [0x00] * screen_width + columns + [0x00] * screen_width

    print("Text: '{}' ({} columns)\n".format(text, len(columns)))
    for offset in range(0, len(padded) - screen_width, 4):
        window = padded[offset:offset + screen_width]
        print("\033[H\033[J", end="")  # clear terminal
        print(render_to_ascii(window))
        print("-" * 64)
        import time
        time.sleep(0.08)

    print("\nFinal frame:")
    print(render_to_ascii(padded[-screen_width:]))


if __name__ == "__main__":
    import sys
    text = sys.argv[1] if len(sys.argv) > 1 else "HELLO"
    test_scroll(text)
