# MAX7219 4×8×8 LED 点阵终端显示项目

一个基于树莓派 SPI 接口驱动级联 MAX7219 点阵模块的项目，支持从终端接收英文信息并滚动显示在 4 块 8×8 LED 点阵组成的长条屏幕上（总分辨率 32×8）。

![硬件接线与显示效果](imgs/hardware_wiring.jpg)

*树莓派 5 通过 SPI0 驱动四块级联 MAX7219 8×8 点阵模块*

![显示效果](imgs/display_text.jpg)

---

## 硬件要求

- 树莓派（测试于 Raspberry Pi 5，兼容 Pi 4/3）
- 4 块 MAX7219 驱动的 8×8 LED 点阵模块（级联）
- 杜邦线若干

## 接线图

![实物接线](imgs/hardware_wiring.jpg)

| 信号 | 树莓派 GPIO | 物理引脚 | 模块引脚 |
|------|------------|---------|---------|
| MOSI (DIN) | **GPIO10** | Pin 19 | DIN |
| SCLK (CLK) | **GPIO11** | Pin 23 | CLK |
| CE0 (CS) | **GPIO8** | Pin 24 | CS |
| 5V 电源 | 5V | Pin 2/4 | VCC |
| 地线 | GND | Pin 6/9/14/20/25/30/34/39 | GND |

**级联方式**：模块之间用 DIN→DOUT 串联
```
树莓派 MOSI ──► 模块1 DIN
模块1 DOUT ──► 模块2 DIN
模块2 DOUT ──► 模块3 DIN
模块3 DOUT ──► 模块4 DIN
```

> **注意**：所有模块的 VCC、GND、CLK、CS 都并联；只有 DIN→DOUT 是串联的。

## 树莓派 SPI 配置

1. 启用 SPI 接口：
```bash
sudo raspi-config
# Interface Options -> SPI -> Yes
```

2. 确认 SPI 设备存在：
```bash
ls /dev/spi*
# 预期输出：/dev/spidev0.0 或 /dev/spidev10.0（树莓派5）
```

3. 如果设备不存在，编辑 `/boot/firmware/config.txt`（Pi 5）或 `/boot/config.txt`（Pi 4/3）：
```ini
dtparam=spi=on
```
然后重启。

## 安装依赖

本项目仅需 Python 标准库 + `spidev`：

```bash
# 通常树莓派已预装
python3 -c "import spidev; print('OK')"

# 如未安装
pip3 install spidev
```

## 项目文件说明

| 文件 | 说明 |
|------|------|
| `main.py` | 交互式终端，持续接收输入并滚动显示 |
| `display.py` | 命令行工具，支持参数和管道输入，执行完自动退出 |
| `max7219.py` | MAX7219 SPI 驱动核心（含帧刷新、级联控制） |
| `font5x7.py` | 5×7 点阵字体（ASCII 32-126） |
| `diagnose.py` | 硬件诊断：全亮测试、单芯片测试 |
| `test_cascade.py` | 级联方向检测 |
| `test_frame.py` | 帧刷新测试：验证 4 个屏幕独立显示 |
| `test_render.py` | 离线 ASCII 渲染测试（无需硬件） |

## 使用指南

### 1. 交互式模式（main.py）

启动后持续等待输入，适合手动测试：

```bash
cd matrix8x8x4
sudo python3 main.py
```

交互命令：
```
> HELLO WORLD          # 滚动显示文字
> :speed 20            # 设置滚动速度（毫秒/帧）
> :bright 15           # 设置亮度 0-15
> :flip                # 垂直翻转
> :clear               # 清屏
> :quit                # 退出
```

### 2. 命令行工具（display.py）★ 推荐

![滚动显示效果](imgs/scroll_demo.jpg)

*长文本自动从右向左滚动经过四块屏幕*

支持命令行参数 + 管道输入，显示完自动退出：

```bash
# 直接传参
sudo python3 display.py "HELLO"

# 管道输入
echo "Raspberry Pi" | sudo python3 display.py
uptime | sudo python3 display.py

# 调整速度和亮度
sudo python3 display.py -s 20 -b 15 "FAST"

# 重复滚动 3 次
sudo python3 display.py -r 3 "AGAIN"

# 静态显示（不滚动）
sudo python3 display.py --static "CPU 45C"
```

**结合系统监控 skill 使用**：
```bash
python3 ../.agents/skills/pi-system-monitor/scripts/system_status.py | sudo python3 display.py -s 30
```

### 3. 参数说明

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `text` | 要显示的文字 | 从 stdin 读取 |
| `-s, --speed` | 滚动速度（毫秒/帧） | 40 |
| `-b, --brightness` | 亮度 0-15 | 8 |
| `-r, --repeat` | 重复滚动次数 | 1 |
| `--flip` | 垂直翻转 | 关 |
| `--std-cascade` | 标准级联方向（DIN 在左侧） | 关（默认反向） |
| `--static` | 静态显示不滚动 | 关 |
| `--wait` | 退出前等待秒数 | 2 |

---

## 核心设计思路

### MAX7219 级联原理

MAX7219 通过 DIN/DOUT 引脚串联。SPI 发送数据时，数据依次移位：
- 第 1 字节进入模块 1
- 第 2 字节进入模块 1，第 1 字节被推到模块 2
- 依此类推...

因此，**先发出去的数据最终会到达最远的模块**。

### 为什么需要帧内延时？

`draw_frame()` 需要刷新 8 行（8 次 SPI 传输）。在树莓派 5 上，硬件 CS 在两次 `xfer2()` 之间拉高时间极短，MAX7219 可能来不及锁存，导致数据在级联链中继续传播，造成**屏幕内容重叠/重复**。

**解决方法**：在每次行刷新后插入 `time.sleep(0.001)`（1 毫秒），确保 CS 有足够的高电平时间让芯片正确锁存。

### 级联方向问题

如果你的 DIN 接在**最右侧**模块（数据从右向左推），那么从左到右看，模块顺序是反的。本代码默认启用 `reverse_cascade=True` 来适配这种最常见的接法。

如果你的 DIN 接在**最左侧**模块，请使用 `--std-cascade` 参数。

### 字体渲染

屏幕高度为 8 像素，采用 5×7 点阵字体，字符宽度 5 列 + 1 列间距 = 6 列/字符。32 列宽度的屏幕最多同时显示约 5 个字符，更长文本会自动滚动。

---

## 常见问题排查

### 1. 完全不亮
- 检查 SPI 是否启用：`ls /dev/spi*`
- 检查供电：4 块模块建议用 **5V**，3.3V 可能驱动不足
- 检查共地：树莓派 GND 必须和模块 GND 连通
- 检查 DIN 是否接 MOSI（GPIO10），不是 MISO（GPIO9）
- 检查树莓派 5 的 SPI 总线号：可能是 `spidev10.0` 而不是 `spidev0.0`

### 2. 四个屏幕显示内容一样（重叠/重复）
- 这是 **CS 锁存时间不足** 导致的，代码已在 `draw_frame()` 中加入 1ms 延时修复
- 如果仍有此问题，尝试降低 SPI 速度（已设为 1MHz）

### 3. 屏幕顺序反了 / 镜像
- DIN 接在右侧是常见接法，代码默认 `reverse_cascade=True`
- 如果显示顺序反了，尝试 `--std-cascade` 参数

### 4. 文字上下颠倒
- 使用 `--flip` 参数或在代码中设置 `flip_vertical=True`

### 5. 管道输入乱码
- 程序会自动过滤换行符和制表符，但如果输入包含中文或特殊字符会显示为空白（字体仅支持 ASCII 32-126）

---

## 开发调试

### 离线测试（无需硬件）
```bash
python3 test_render.py "HELLO"
```

### 硬件诊断
```bash
# 全亮测试 + 单芯片测试
sudo python3 diagnose.py

# 级联方向检测
sudo python3 test_cascade.py

# 帧刷新测试（4 个屏幕独立显示）
sudo python3 test_frame.py
```

---

## 许可证

MIT License

## 效果图
![image01](./display.py)
