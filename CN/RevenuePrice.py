import argparse
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Patch

# --- 解析命令行参数 ---
parser = argparse.ArgumentParser(description="绘制股票指标图表")
parser.add_argument("-s",  action="store_true", help="绘制股价")
parser.add_argument("-r",  action="store_true", help="绘制营收")
parser.add_argument("-np", action="store_true", dest="net_profit", help="绘制净利润")
parser.add_argument("-oc", action="store_true", dest="op_cashflow", help="绘制经营现金流")
parser.add_argument("-eps", action="store_true", help="绘制每股收益")
args = parser.parse_args()

# 如果没有指定任何参数，默认全部绘制
if not (args.s or args.r or args.net_profit or args.op_cashflow or args.eps):
    args.s = args.r = args.net_profit = args.op_cashflow = args.eps = True

# --- 用户数据输入区 ---
# 请确保两个列表的长度一致（按季度顺序排列）
quarters = [
    '16Q1', '16Q2', '16Q3', '16Q4', 
    '17Q1', '17Q2', '17Q3', '17Q4',
    '18Q1', '18Q2', '18Q3', '18Q4', 
    '19Q1', '19Q2', '19Q3', '19Q4',
    '20Q1', '20Q2', '20Q3', '20Q4', 
    '21Q1', '21Q2', '21Q3', '21Q4',
    '22Q1', '22Q2', '22Q3', '22Q4', 
    '23Q1', '23Q2', '23Q3', '23Q4',
    '24Q1', '24Q2', '24Q3', '24Q4', 
    '25Q1', '25Q2', '25Q3'
]
stock_prices = [
    7.94, 7.83, 7.45, 7.68,    # 2016
    7.83, 6.47, 6.89, 6.57,    # 2017
    6.02, 5.38, 4.43, 4.23,    # 2018
    5.12, 5.60, 4.79, 4.42,    # 2019
    4.59, 4.19, 4.55, 4.65,    # 2020
    6.14, 8.58, 17.26, 20.34,    # 2021
    18.23, 23.25, 22.97, 18.55,    # 2022
    18.78, 15.96, 15.69, 14.24,    # 2023
    15.48, 18.69, 18.67, 21.13,    # 2024
    20.48, 21.56, 25.04,
]

revenues = [
    55.8, 104.5, 115.8, 254.0,    # 2016
    162.0, 136.8, 160.9, 100.0,    # 2017
    101.5, 130.2, 135.5, 162.6,    # 2018
    137.9, 146.2, 126.8, 128.9,    # 2019
    111.6, 144.9, 142.5, 122.0,    # 2020
    132.1, 177.2, 167.0, 156.2,    # 2021
    149.6, 216.6, 198.4, 188.5,    # 2022
    158.9, 193.3, 180.8, 157.6,    # 2023
    138.6, 181.4, 147.3, 148.1,    # 2024
    130.0, 119.9, 126.1,        # 2025 (to Q3)
]

net_profits = [
    5.4, 2.8, 4.0, 6.3,    # 2016
    6.0, 3.0, 3.5, 8.0,    # 2017
    6.1, 2.5, 3.6, 8.6,    # 2018
    3.9, -2.0, 0.2, -6.6,    # 2019
    -0.8, -0.0, 0.6, 0.6,    # 2020
    0.6, 0.9, 1.5, 1.4,    # 2021
    1.1, 1.9, 2.0, 2.7,    # 2022
    2.3, 3.0, 2.5, 3.7,    # 2023
    3.5, 3.9, 4.1, 4.0,    # 2024
    4.2, 3.9, 4.6,        # 2025 (to Q3)
]

op_cashflows = [
    -6.8, -2.3, 1.9, 13.4,    # 2016
    1.4, -7.4, 1.5, 22.0,    # 2017
    -3.9, -4.9, -2.9, 21.8,    # 2018
    -6.3, -3.4, -1.1, -0.4,    # 2019
    2.2, 1.4, -3.3, 7.7,    # 2020
    11.1, 9.3, 3.5, 4.2,    # 2021
    4.5, 2.6, 5.8, 8.6,    # 2022
    6.8, 0.7, 5.4, 6.7,    # 2023
    6.4, 2.8, 5.1, 7.4,    # 2024
    -3.0, 12.7, 3.4,        # 2025 (to Q3)
]

eps = [

    -6.8, -2.3, 1.9, 13.4,    # 2016
    1.4, -7.4, 1.5, 22.0,    # 2017
    0.35, 0.29, 0.27, 0.53,    # 2018
    0.46, 0.41, 0.33, 0.76,    # 2019
    0.39, 0.50, 0.53, 0.95,    # 2020
    0.55, 0.58, 0.69, 1.05,    # 2021
    0.79, 0.27, 0.70, 0.31,    # 2022
    0.52, 0.73, 0.62, 1.14,    # 2023
    0.76, 1.02, 0.75, 1.40,    # 2024
    0.99, 1.03, 0.57,        # 2025 (to Q3)
]

# --- 绘图逻辑 ---
x = np.arange(len(quarters))

# 收集需要绘制的柱状图数据
bar_series = []
if args.r:
    bar_series.append(('Revenue', revenues, 'tab:red'))
if args.net_profit:
    bar_series.append(('Net Profit', net_profits, 'tab:green'))
if args.op_cashflow:
    bar_series.append(('Op Cashflow', op_cashflows, 'tab:orange'))
if args.eps:
    bar_series.append(('EPS', eps, 'tab:purple'))

num_bars = len(bar_series)
bar_width = 0.25 if num_bars > 0 else 0

# 计算柱状图偏移，使其居中分布
total_width = num_bars * bar_width
bar_offsets = [i * bar_width - total_width / 2 + bar_width / 2 for i in range(num_bars)]

fig, ax1 = plt.subplots(figsize=(14, 6))

# 构建标题
title_parts = []
if args.s:
    title_parts.append('Stock Price')
if args.r:
    title_parts.append('Revenue')
if args.net_profit:
    title_parts.append('Net Profit')
if args.op_cashflow:
    title_parts.append('Cashflow')
if args.eps:
    title_parts.append('EPS')
plt.title(' vs '.join(title_parts), fontsize=14)

# 绘制股价 (左侧 Y 轴)
line1 = []
color1 = 'tab:blue'
ax1.set_xlabel('Time (Quarterly)')
if args.s:
    ax1.set_ylabel('Stock Price (CNY)', color=color1, fontsize=12)
    line1 = ax1.plot(x, stock_prices, color=color1, marker='o', linewidth=2, label='Stock Price')
    ax1.tick_params(axis='y', labelcolor=color1)
ax1.set_xticks(x)
ax1.set_xticklabels(quarters, rotation=45, ha='right', fontsize=8)
ax1.grid(True, linestyle='--', alpha=0.6)

# 绘制柱状图 (右侧 Y 轴)
bar_legend = []
if num_bars > 0:
    ax2 = ax1.twinx()
    label_parts = [name for name, _, _ in bar_series]
    ax2.set_ylabel(' / '.join(label_parts) + ' (亿元)', fontsize=12)
    for i, (name, data, color) in enumerate(bar_series):
        ax2.bar(x + bar_offsets[i], data, width=bar_width, color=color, alpha=0.5, label=name)
        bar_legend.append(Patch(facecolor=color, alpha=0.5, label=name))

# 合并图例
lns = line1 + bar_legend
if lns:
    labs = [l.get_label() for l in lns]
    ax1.legend(lns, labs, loc='upper left')

fig.tight_layout()
plt.show()
