# FirstCrack / 一爆

[English](#english) | [中文](#chinese)

---

<a name="english"></a>
## English

### Overview

FirstCrack is a simple tool for monitoring coffee roasting and predicting when the first crack might happen. It helps track temperature changes, calculate Rate of Rise (RoR), and save roasting data.

**Note**: Currently only supports manual real-time temperature input.

### Features

- Record temperature during roasting
- Calculate and display Rate of Rise (RoR) in °C/min
- Predict when the first crack might occur
- Mark important roasting events (Yellow, 1st Crack, Drop, etc.)
- Save roasting data as CSV files
- Save charts as PNG images
- Real-time chart updates

### Installation

Requirements:
- Python 3.6+
- matplotlib
- numpy
- pandas

Install dependencies:
```bash
pip install matplotlib numpy pandas
```

### Usage

Run the program:
```bash
python coffee_roaster_with_better_prediction.py
```

Select mode:
1. **Test Mode**: Try it with sample data
2. **Interactive Mode**: Record your own roasting session

#### Interactive Mode Commands

- `[temperature]` - Record temperature (e.g., '180' for 180°C)
- `y` / `yellow` - Mark yellow point
- `f` / `fc` - Mark 1st crack start
- `e` / `end` - Mark 1st crack end
- `d` / `drop` - Mark drop (end of roast)
- `p` - Toggle prediction display on/off
- `s` - Save data to files
- `q` - Quit program
- `h` - Show help

### How Prediction Works

The prediction starts when bean temperature exceeds 150°C. It looks at:
- Recent temperature changes
- Rate of Rise (RoR) stability
- Simple confidence calculation

Prediction confidence levels:
- **High (>70%)**: Stable RoR
- **Medium (50-70%)**: Some RoR fluctuations
- **Low (<50%)**: Unstable conditions

### Output Files

- CSV file: Contains time, temperature, RoR, events, and prediction history
- PNG file: Chart of the roasting profile

---

<a name="chinese"></a>
## 中文

### 概述

FirstCrack(一爆)是一个简单的咖啡烘焙记录和预测工具,可以记录烘焙过程中的温度变化,计算升温速率,并预测第一次爆裂可能发生的时间。

**注意**: 目前只支持手动实时输入温度。

### 功能特点

- 记录烘焙过程中的温度
- 计算并显示每分钟升温速率(°C/min)
- 预测第一次爆裂可能发生的时间
- 标记烘焙事件(转黄、一爆、下豆等)
- 保存烘焙数据为CSV文件
- 保存图表为PNG图片
- 实时更新图表

### 安装要求

- Python 3.6或更高版本
- matplotlib
- numpy
- pandas

安装依赖:
```bash
pip install matplotlib numpy pandas
```

### 使用方法

运行程序:
```bash
python coffee_roaster_with_better_prediction.py
```

选择模式:
1. **测试模式**: 用示例数据试试
2. **交互模式**: 记录自己的烘焙过程

#### 交互模式命令

- `[温度值]` - 记录温度(例如输入'180'表示180°C)
- `y` / `yellow` - 标记转黄点
- `f` / `fc` - 标记一爆开始
- `e` / `end` - 标记一爆结束
- `d` / `drop` - 标记下豆(烘焙结束)
- `p` - 开启/关闭预测显示
- `s` - 保存数据到文件
- `q` - 退出程序
- `h` - 显示帮助

### 预测原理

当豆温超过150°C时,开始预测。它会考虑:
- 最近的温度变化
- 升温速率(RoR)的稳定性
- 简单的置信度计算

预测置信度等级:
- **高(>70%)**: RoR比较稳定
- **中(50-70%)**: RoR有些波动
- **低(<50%)**: 条件不太稳定

### 输出文件

- CSV文件: 包含时间、温度、RoR、事件和预测历史
- PNG文件: 烘焙曲线图表
