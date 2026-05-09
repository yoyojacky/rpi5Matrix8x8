# Arduino Nano ESP32 + MAX7219 4×8×8 点阵屏幕

将树莓派上使用的四块级联 MAX7219 8×8 点阵屏幕接到 **Arduino Nano ESP32** 上，实现滚动文字显示。

---

## 接线图

| MAX7219 | Arduino Nano ESP32 | 说明 |
|---------|-------------------|------|
| **VCC** | **5V (VUSB)** | 4 块矩阵建议用 5V 供电 |
| **GND** | **GND** | 共地 |
| **DIN** | **D11 (MOSI)** | 硬件 SPI 数据输出 |
| **CLK** | **D13 (SCK)** | 硬件 SPI 时钟 |
| **CS** | **D10 (SS)** | 片选信号 |

**级联方式不变**：
```
Arduino D11 ──► 模块1 DIN
模块1 DOUT ──► 模块2 DIN
模块2 DOUT ──► 模块3 DIN
模块3 DOUT ──► 模块4 DIN
```

> ⚠️ **供电注意**：Arduino Nano ESP32 通过 USB 供电时，5V 引脚（VUSB）约能提供 500mA。4 块矩阵在全亮高亮度下可能超出此电流，建议降低亮度（`setIntensity(4-8)`）或使用外部 5V 电源。

---

## 依赖库安装

在树莓派终端通过 `arduino-cli` 安装：

```bash
arduino-cli lib install "MD_MAX72XX"
arduino-cli lib install "MD_Parola"
```

或在 Arduino IDE 中搜索并安装：
- `MD_MAX72XX` by MajicDesigns
- `MD_Parola` by MajicDesigns

---

## 编译与烧录

```bash
cd matrix8x8x4/arduino_nano_esp32/matrix_scroll

# 编译
arduino-cli compile --fqbn esp32:esp32:nano_nora .

# 烧录（确认端口正确）
arduino-cli upload --fqbn esp32:esp32:nano_nora -p /dev/ttyACM0 .
```

---

## 使用说明

烧录后，打开串口监视器（115200 波特率）：

```bash
arduino-cli monitor -p /dev/ttyACM0 --config baudrate=115200
```

输入任意英文文字并回车，点阵屏幕会立即滚动显示。

---

## 如果显示乱码/方向反了

修改代码中的 `HARDWARE_TYPE`：

```cpp
// 尝试以下三种类型，看哪种显示正常
#define HARDWARE_TYPE MD_MAX72XX::FC16_HW      // 最常见
// #define HARDWARE_TYPE MD_MAX72XX::PAROLA_HW
// #define HARDWARE_TYPE MD_MAX72XX::GENERIC_HW
```

如果文字左右镜像，在 `setup()` 中添加：
```cpp
P.setInvert(false);   // 或 true
```

---

## 与树莓派的接线对比

| 信号 | 树莓派接线 | Arduino Nano ESP32 接线 |
|------|-----------|------------------------|
| MOSI (DIN) | GPIO10 | **D11** |
| SCK (CLK) | GPIO11 | **D13** |
| CS | GPIO8 | **D10** |
| VCC | 5V | **5V** |
| GND | GND | **GND** |

**核心区别**：Arduino 使用 `D11/D13/D10` 作为默认硬件 SPI，树莓派使用 `GPIO10/11/8`。
