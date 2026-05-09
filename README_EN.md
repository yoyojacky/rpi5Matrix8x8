# MAX7219 4×8×8 LED Matrix Terminal Display

A Raspberry Pi SPI-based project for driving cascaded MAX7219 dot matrix modules. It receives English text from the terminal and scrolls it across four 8×8 LED matrices arranged in a 32×8 strip.

![Hardware wiring and display](imgs/hardware_wiring.jpg)

*Raspberry Pi 5 driving four cascaded MAX7219 8×8 matrix modules via SPI0*

![Display effect](imgs/display_text.jpg)

---

## Hardware Requirements

- Raspberry Pi (tested on Pi 5, compatible with Pi 4/3)
- 4× MAX7219-driven 8×8 LED matrix modules (cascaded)
- Dupont jumper wires

## Wiring Diagram

![Hardware wiring photo](imgs/hardware_wiring.jpg)

| Signal | Raspberry Pi GPIO | Physical Pin | Module Pin |
|--------|------------------|--------------|------------|
| MOSI (DIN) | **GPIO10** | Pin 19 | DIN |
| SCLK (CLK) | **GPIO11** | Pin 23 | CLK |
| CE0 (CS) | **GPIO8** | Pin 24 | CS |
| 5V Power | 5V | Pin 2/4 | VCC |
| Ground | GND | Pin 6/9/14/20/25/30/34/39 | GND |

**Cascade Wiring**: Chain modules via DIN→DOUT
```
Raspberry Pi MOSI ──► Module 1 DIN
Module 1 DOUT ──► Module 2 DIN
Module 2 DOUT ──► Module 3 DIN
Module 3 DOUT ──► Module 4 DIN
```

> **Note**: All modules share VCC, GND, CLK, and CS in parallel. Only DIN→DOUT is serial.

## Raspberry Pi SPI Configuration

1. Enable SPI interface:
```bash
sudo raspi-config
# Interface Options -> SPI -> Yes
```

2. Verify SPI device exists:
```bash
ls /dev/spi*
# Expected: /dev/spidev0.0 or /dev/spidev10.0 (on Pi 5)
```

3. If the device is missing, edit `/boot/firmware/config.txt` (Pi 5) or `/boot/config.txt` (Pi 4/3):
```ini
dtparam=spi=on
```
Then reboot.

## Dependencies

This project only requires Python standard library + `spidev`:

```bash
# Usually pre-installed on Raspberry Pi
python3 -c "import spidev; print('OK')"

# If not installed
pip3 install spidev
```

## File Structure

| File | Description |
|------|-------------|
| `main.py` | Interactive terminal mode for continuous input |
| `display.py` | CLI tool supporting arguments and pipe input, auto-exits |
| `max7219.py` | Core MAX7219 SPI driver (frame refresh, cascade control) |
| `font5x7.py` | 5×7 dot matrix font (ASCII 32-126) |
| `diagnose.py` | Hardware diagnostics: full-brightness test, per-chip test |
| `test_cascade.py` | Cascade direction detector |
| `test_frame.py` | Frame refresh test: verify 4 independent screens |
| `test_render.py` | Offline ASCII rendering test (no hardware needed) |

## Usage Guide

### 1. Interactive Mode (main.py)

Starts a persistent prompt for manual testing:

```bash
cd matrix8x8x4
sudo python3 main.py
```

Interactive commands:
```
> HELLO WORLD          # Scroll text
> :speed 20            # Set scroll speed (ms/frame)
> :bright 15           # Set brightness 0-15
> :flip                # Flip vertically
> :clear               # Clear screen
> :quit                # Exit
```

### 2. Command-Line Tool (display.py) ★ Recommended

![Scrolling text demo](imgs/scroll_demo.jpg)

*Long text automatically scrolls from right to left across all four screens*

Supports CLI arguments and pipe input; exits automatically after displaying:

```bash
# Direct argument
sudo python3 display.py "HELLO"

# Pipe input
echo "Raspberry Pi" | sudo python3 display.py
uptime | sudo python3 display.py

# Adjust speed and brightness
sudo python3 display.py -s 20 -b 15 "FAST"

# Repeat scroll 3 times
sudo python3 display.py -r 3 "AGAIN"

# Static display (no scrolling)
sudo python3 display.py --static "CPU 45C"
```

**Combine with system monitor skill**:
```bash
python3 ../.agents/skills/pi-system-monitor/scripts/system_status.py | sudo python3 display.py -s 30
```

### 3. Parameter Reference

| Parameter | Description | Default |
|-----------|-------------|---------|
| `text` | Text to display | Read from stdin |
| `-s, --speed` | Scroll speed in ms/frame | 40 |
| `-b, --brightness` | Brightness 0-15 | 8 |
| `-r, --repeat` | Number of scroll repeats | 1 |
| `--flip` | Flip display vertically | Off |
| `--std-cascade` | Standard cascade (DIN on left) | Off (reverse is default) |
| `--static` | Static display without scrolling | Off |
| `--wait` | Seconds to wait before exit | 2 |

---

## Core Design Concepts

### MAX7219 Cascade Principle

MAX7219 modules are chained via DIN/DOUT pins. During SPI transmission, data shifts through the chain:
- Byte 1 enters Module 1
- Byte 2 enters Module 1, pushing Byte 1 to Module 2
- And so on...

Therefore, **the first byte sent ends up at the farthest module**.

### Why Frame Delay is Required

`draw_frame()` refreshes 8 rows (8 SPI transfers). On Raspberry Pi 5, the hardware CS pin may not stay high long enough between `xfer2()` calls. The MAX7219 can fail to latch the data, causing it to continue shifting through the cascade chain, resulting in **overlapping/repeated content across screens**.

**Solution**: Insert `time.sleep(0.001)` (1 ms) after each row refresh to ensure sufficient CS high time for proper latching.

### Cascade Direction

If your DIN is connected to the **rightmost** module (data pushes from right to left), the visual order is reversed. This code defaults to `reverse_cascade=True` to match this most common wiring.

If your DIN is on the **leftmost** module, use the `--std-cascade` flag.

### Font Rendering

The display height is 8 pixels. A 5×7 font is used: 5 columns per character + 1 column spacing = 6 columns/char. The 32-column screen fits about 5 characters simultaneously; longer text scrolls automatically.

---

## Troubleshooting

### 1. No LEDs Light Up
- Check SPI is enabled: `ls /dev/spi*`
- Check power supply: **5V recommended** for 4 modules; 3.3V may be insufficient
- Check common ground: Raspberry Pi GND must connect to module GND
- Check DIN is wired to MOSI (GPIO10), not MISO (GPIO9)
- Check SPI bus number on Pi 5: may be `spidev10.0` instead of `spidev0.0`

### 2. All Four Screens Show Identical Content (Overlap)
- This is caused by **insufficient CS latch time**. The code already includes a 1 ms delay in `draw_frame()`.
- If the issue persists, try lowering SPI speed (already set to 1 MHz).

### 3. Screen Order Reversed / Mirrored
- DIN on the right is the most common layout; `reverse_cascade=True` is the default.
- If the order is wrong, try the `--std-cascade` parameter.

### 4. Text Upside Down
- Use the `--flip` flag or set `flip_vertical=True` in the code.

### 5. Garbled Pipe Input
- The program automatically filters newlines and tabs. Non-ASCII characters (e.g., Chinese) will display as blanks since the font only supports ASCII 32-126.

---

## Development & Debugging

### Offline Test (No Hardware)
```bash
python3 test_render.py "HELLO"
```

### Hardware Diagnostics
```bash
# Full-brightness test + per-chip test
sudo python3 diagnose.py

# Cascade direction detection
sudo python3 test_cascade.py

# Frame refresh test (4 independent screens)
sudo python3 test_frame.py
```

---

## License

MIT License
