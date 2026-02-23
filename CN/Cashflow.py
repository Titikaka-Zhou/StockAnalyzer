import argparse
import numpy as np
import matplotlib.pyplot as plt
import matplotlib
matplotlib.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'SimHei', 'STHeiti']
matplotlib.rcParams['axes.unicode_minus'] = False

# --- 解析命令行参数 ---
parser = argparse.ArgumentParser(description="绘制福耀玻璃财务数据对比曲线")
parser.add_argument("-npnoc", action="store_true", help="绘制净利润 vs 经营现金流净额对比曲线")
parser.add_argument("-npfoc", action="store_true", help="绘制净利润 vs 自由现金流对比曲线")
parser.add_argument("-overview_q", action="store_true", help="绘制经营/投资/筹资现金流净额季度柱状图")
parser.add_argument("-overview_y", action="store_true", help="绘制经营/投资/筹资现金流净额年度柱状图")
parser.add_argument("-cashability", action="store_true", help="绘制现金余额/投资支出/现金分红/有息负债对比曲线")
parser.add_argument("-sm", action="store_true", help="对曲线进行平滑处理（移动平均，窗口=4）")
parser.add_argument("-disp", action="store_true", help="在曲线采样点上显示纵坐标数值")
args = parser.parse_args()

def annotate_points(ax, x_data, y_data, fontsize=6, fmt='.1f'):
    """在曲线采样点上方显示数值"""
    for i, (x, y) in enumerate(zip(x_data, y_data)):
        ax.annotate(f'{y:{fmt}}', (x, y), textcoords='offset points',
                    xytext=(0, 6), ha='center', fontsize=fontsize)

def smooth(data, window=4):
    """简单移动平均平滑"""
    kernel = np.ones(window) / window
    return np.convolve(data, kernel, mode='same').tolist()

# --- 数据 ---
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

revenues = [
    35.7, 40.2, 40.1, 50.3,    # 2016
    42.0, 45.2, 46.8, 53.2,    # 2017
    47.5, 53.4, 50.4, 51.0,    # 2018
    49.3, 53.5, 53.5, 54.7,    # 2019
    41.7, 39.5, 56.6, 61.3,    # 2020
    57.1, 58.4, 56.1, 64.5,    # 2021
    65.5, 63.6, 75.4, 76.6,    # 2022
    70.5, 79.8, 87.9, 93.4,    # 2023
    88.4, 95.0, 99.7, 109.4,    # 2024
    99.1, 115.4, 118.5,        # 2025 (to Q3)
]

net_profits = [
    5.8, 8.7, 7.2, 9.7,    # 2016
    6.9, 6.9, 7.6, 10.1,    # 2017
    5.6, 13.1, 13.9, 8.6,    # 2018
    6.1, 9.0, 8.4, 5.5,    # 2019
    4.6, 5.0, 7.6, 8.8,    # 2020
    8.6, 9.1, 8.3, 5.5,    # 2021
    8.7, 15.1, 15.2, 8.5,    # 2022
    9.1, 19.2, 12.9, 15.0,    # 2023
    13.9, 21.1, 19.8, 20.2,    # 2024
    20.3, 27.7, 22.6,        # 2025 (to Q3)
]

op_cashflows = [
    6.0, 8.9, 12.4, 9.1,    # 2016
    10.5, 6.7, 14.6, 17.4,    # 2017
    11.8, 14.9, 18.4, 12.9,    # 2018
    7.4, 13.3, 14.7, 15.9,    # 2019
    8.7, 5.5, 15.5, 23.1,    # 2020
    17.6, 15.0, 13.2, 11.0,    # 2021
    13.4, 16.5, 12.9, 16.1,    # 2022
    14.1, 17.2, 23.2, 21.8,    # 2023
    13.0, 20.3, 29.6, 22.8,    # 2024
    20.1, 33.5, 45.3,        # 2025 (to Q3)
]

net_op_cashflows = [
    6.0, 8.9, 12.4, 9.1,    # 2016
    10.5, 6.7, 14.6, 17.4,    # 2017
    11.8, 14.9, 18.4, 12.9,    # 2018
    7.4, 13.3, 14.7, 15.9,    # 2019
    8.7, 5.5, 15.5, 23.1,    # 2020
    17.6, 15.0, 13.2, 11.0,    # 2021
    13.4, 16.5, 12.9, 16.1,    # 2022
    14.1, 17.2, 23.2, 21.8,    # 2023
    13.0, 20.3, 29.6, 22.8,    # 2024
    20.1, 33.5, 45.3,        # 2025 (to Q3)
]

net_invest_cashflows = [                                                                                                            
    -8.8, -8.6, -9.1, -5.3,    # 2016
    -9.8, -7.6, -8.9, -10.0,    # 2017
    -8.1, -4.4, -17.8, -3.1,    # 2018
    -30.7, -0.9, 1.9, -1.6,    # 2019
    -8.4, -12.3, 9.8, -0.8,    # 2020
    -4.9, -2.4, -5.9, -5.5,    # 2021
    -5.1, -7.3, -8.5, -55.7,    # 2022
    -12.3, -12.3, -11.8, -8.0,    # 2023
    -10.2, -28.8, -17.1, 56.7,    # 2024
    -12.1, -15.8, -16.6,        # 2025 (to Q3)
]

net_finance_cashflows = [
    9.3, 6.8, -6.5, -5.3,    # 2016
    0.6, -0.1, -10.1, -4.9,    # 2017
    15.1, -7.0, -6.9, -31.9,    # 2018
    42.4, -11.4, -7.8, -24.3,    # 2019
    29.9, 9.2, -47.0, -24.9,    # 2020
    5.4, 34.2, -7.6, -12.5,    # 2021
    11.0, -7.3, -3.8, -12.2,    # 2022
    23.9, -13.4, -12.1, -21.2,    # 2023
    17.1, -20.0, -11.1, -19.5,    # 2024
    8.6, -39.0, 8.1,        # 2025 (to Q3)
]

free_cashflows = [
    -2.9, -0.9, 3.5, 1.0,    # 2016
    3.6, -1.4, 2.2, 9.0,    # 2017
    3.6, 6.4, 8.0, 4.1,    # 2018
    -0.8, 7.7, 7.7, 8.8,    # 2019
    5.8, 0.2, 11.3, 17.6,    # 2020
    12.5, 9.2, 6.5, 5.4,    # 2021
    8.2, 7.9, 4.1, 7.5,    # 2022
    1.9, 4.5, 11.8, 13.4,    # 2023
    3.1, 6.7, 15.9, 5.1,    # 2024
    7.8, 17.2, 28.5,        # 2025 (to Q3)
]

all_receivables = [
    28.2, 29.5, 31.1, 37.9,    # 2016
    31.3, 32.9, 34.5, 41.0,    # 2017
    37.2, 41.7, 40.0, 38.1,    # 2018
    34.2, 36.6, 37.9, 46.4,    # 2019
    38.4, 44.6, 52.2, 52.1,    # 2020
    50.9, 55.3, 57.1, 61.3,    # 2021
    61.3, 59.0, 71.5, 69.5,    # 2022
    67.7, 77.8, 86.0, 87.9,    # 2023
    92.6, 98.3, 96.9, 104.1,    # 2024
    102.2, 108.6, 108.8,        # 2025 (to Q3)
]

inventories = [
    27.3, 27.1, 28.1, 27.9,    # 2016
    31.7, 29.8, 30.5, 29.7,    # 2017
    30.2, 28.9, 31.6, 32.4,    # 2018
    36.0, 34.2, 34.9, 32.8,    # 2019
    34.4, 35.4, 33.6, 32.8,    # 2020
    32.6, 34.0, 39.3, 43.3,    # 2021
    45.7, 49.3, 53.6, 54.0,    # 2022
    54.3, 52.2, 51.8, 51.4,    # 2023
    54.6, 55.5, 60.0, 59.7,    # 2024
    60.9, 61.8, 66.4,        # 2025 (to Q3)
]

invest_expenditures = [
    8.9, 9.8, 8.9, 8.1,    # 2016
    7.0, 8.1, 12.4, 8.4,    # 2017
    8.2, 8.6, 10.4, 8.8,    # 2018
    8.2, 5.6, 6.9, 7.1,    # 2019
    2.9, 5.3, 4.2, 5.4,    # 2020
    5.1, 5.8, 6.8, 5.6,    # 2021
    5.3, 8.6, 8.8, 8.6,    # 2022
    12.2, 12.7, 11.5, 8.4,    # 2023
    9.9, 13.6, 13.7, 17.7,    # 2024
    12.3, 16.3, 16.8,        # 2025 (to Q3)
]

cash_dividends = [
    0.3, 14.9, 4.9, 0.3,    # 2016
    0.3, 19.2, 0.9, 0.6,    # 2017
    0.8, 19.6, 1.5, 11.1,    # 2018
    1.0, 19.5, 1.4, 1.2,    # 2019
    0.9, 0.5, 19.6, 1.2,    # 2020
    0.9, 11.2, 10.0, 0.7,    # 2021
    0.9, 26.3, 1.2, 0.7,    # 2022
    0.8, 33.1, 1.4, 0.7,    # 2023
    0.8, 34.1, 1.5, 0.7,    # 2024
    0.9, 46.9, 2.0,        # 2025 (to Q3)
]

cash_balances = [
    65.3, 74.0, 73.3, 72.1,    # 2016
    76.2, 74.1, 65.6, 67.3,    # 2017
    84.2, 90.3, 85.9, 63.7,    # 2018
    81.8, 84.1, 94.4, 83.6,    # 2019
    114.9, 117.3, 93.3, 88.1,    # 2020
    106.5, 152.3, 152.3, 143.3,    # 2021
    162.0, 169.3, 176.0, 170.2,    # 2022
    194.1, 194.4, 193.8, 185.2,    # 2023
    206.3, 194.8, 197.6, 187.8,    # 2024
    204.5, 183.1, 218.6,        # 2025 (to Q3)
]

interest_bearing_liabs = [
    53.7, 69.5, 64.9, 66.4,    # 2016
    70.3, 92.4, 83.3, 79.0,    # 2017
    94.8, 110.2, 104.8, 81.3,    # 2018
    121.1, 122.0, 119.0, 114.5,    # 2019
    130.2, 140.4, 113.2, 102.1,    # 2020
    111.0, 114.8, 111.2, 104.7,    # 2021
    114.6, 126.7, 124.4, 117.7,    # 2022
    152.8, 176.7, 166.1, 146.0,    # 2023
    163.8, 175.2, 165.9, 150.5,    # 2024
    163.0, 166.2, 171.4,        # 2025 (to Q3)
]

# --- 绘图 ---
if args.npnoc:
    fig, ax = plt.subplots(figsize=(18, 7))

    plot_np = smooth(net_profits) if args.sm else net_profits
    plot_noc = smooth(net_op_cashflows) if args.sm else net_op_cashflows
    sm_label = '（平滑）' if args.sm else ''

    ax.plot(quarters, plot_np, marker='o', markersize=4, linewidth=1.5,
            label=f'净利润{sm_label}', color='royalblue')
    ax.plot(quarters, plot_noc, marker='s', markersize=4, linewidth=1.5,
            label=f'经营现金流净额{sm_label}', color='orangered')

    if args.disp:
        annotate_points(ax, range(len(quarters)), plot_np)
        annotate_points(ax, range(len(quarters)), plot_noc)

    # 填充差异区域：经营现金流 > 净利润 为绿色，反之为红色
    ax.fill_between(range(len(quarters)), plot_np, plot_noc,
                    where=[n >= p for n, p in zip(plot_noc, plot_np)],
                    alpha=0.15, color='green', interpolate=True, label='现金流 > 净利润')
    ax.fill_between(range(len(quarters)), plot_np, plot_noc,
                    where=[n < p for n, p in zip(plot_noc, plot_np)],
                    alpha=0.15, color='red', interpolate=True, label='现金流 < 净利润')

    # 每隔4个季度画年份分隔线
    for i in range(0, len(quarters), 4):
        ax.axvline(x=i, color='gray', linestyle='--', linewidth=0.5, alpha=0.5)

    ax.set_xticks(range(len(quarters)))
    ax.set_xticklabels(quarters, rotation=45, ha='right', fontsize=8)
    ax.set_ylabel("金额（亿元）", fontsize=11)
    ax.set_title("福耀玻璃 - 净利润 vs 经营现金流净额", fontsize=14, fontweight='bold')
    ax.legend(loc='upper left', fontsize=9)
    ax.grid(axis='y', alpha=0.3)

    plt.tight_layout()
    plt.show()
elif args.npfoc:
    fig, ax = plt.subplots(figsize=(18, 7))

    plot_np = smooth(net_profits) if args.sm else net_profits
    plot_fc = smooth(free_cashflows) if args.sm else free_cashflows
    sm_label = '（平滑）' if args.sm else ''

    ax.plot(quarters, plot_np, marker='o', markersize=4, linewidth=1.5,
            label=f'净利润{sm_label}', color='royalblue')
    ax.plot(quarters, plot_fc, marker='s', markersize=4, linewidth=1.5,
            label=f'自由现金流{sm_label}', color='orangered')

    if args.disp:
        annotate_points(ax, range(len(quarters)), plot_np)
        annotate_points(ax, range(len(quarters)), plot_fc)

    # 填充差异区域：自由现金流 > 净利润 为绿色，反之为红色
    ax.fill_between(range(len(quarters)), plot_np, plot_fc,
                    where=[f >= p for f, p in zip(plot_fc, plot_np)],
                    alpha=0.15, color='green', interpolate=True, label='自由现金流 > 净利润')
    ax.fill_between(range(len(quarters)), plot_np, plot_fc,
                    where=[f < p for f, p in zip(plot_fc, plot_np)],
                    alpha=0.15, color='red', interpolate=True, label='自由现金流 < 净利润')

    # 每隔4个季度画年份分隔线
    for i in range(0, len(quarters), 4):
        ax.axvline(x=i, color='gray', linestyle='--', linewidth=0.5, alpha=0.5)

    ax.set_xticks(range(len(quarters)))
    ax.set_xticklabels(quarters, rotation=45, ha='right', fontsize=8)
    ax.set_ylabel("金额（亿元）", fontsize=11)
    ax.set_title("福耀玻璃 - 净利润 vs 自由现金流", fontsize=14, fontweight='bold')
    ax.legend(loc='upper left', fontsize=9)
    ax.grid(axis='y', alpha=0.3)

    plt.tight_layout()
    plt.show()
elif args.overview_q:
    fig, ax = plt.subplots(figsize=(20, 8))

    x = np.arange(len(quarters))
    width = 0.25

    ax.bar(x - width, net_op_cashflows, width, label='经营现金流净额', color='royalblue', alpha=0.85)
    ax.bar(x, net_invest_cashflows, width, label='投资现金流净额', color='orangered', alpha=0.85)
    ax.bar(x + width, net_finance_cashflows, width, label='筹资现金流净额', color='seagreen', alpha=0.85)

    if args.disp:
        for bars in [ax.containers[0], ax.containers[1], ax.containers[2]]:
            for bar in bars:
                val = bar.get_height()
                va = 'bottom' if val >= 0 else 'top'
                ax.text(bar.get_x() + bar.get_width() / 2, val, f'{val:.1f}',
                        ha='center', va=va, fontsize=5)

    # 零线
    ax.axhline(y=0, color='black', linewidth=0.8)

    # 每隔4个季度画年份分隔线
    for i in range(0, len(quarters), 4):
        ax.axvline(x=i - 0.5, color='gray', linestyle='--', linewidth=0.5, alpha=0.5)

    ax.set_xticks(x)
    ax.set_xticklabels(quarters, rotation=45, ha='right', fontsize=8)
    ax.set_ylabel("金额（亿元）", fontsize=11)
    ax.set_title("福耀玻璃 - 经营/投资/筹资现金流净额（季度）", fontsize=14, fontweight='bold')
    ax.legend(loc='upper left', fontsize=9)
    ax.grid(axis='y', alpha=0.3)

    plt.tight_layout()
    plt.show()
elif args.overview_y:
    # 按年汇总季度数据
    def sum_by_year(data, quarters_list):
        year_sums = {}
        for q, v in zip(quarters_list, data):
            year = '20' + q[:2]
            year_sums[year] = year_sums.get(year, 0) + v
        return list(year_sums.keys()), list(year_sums.values())

    years, y_op = sum_by_year(net_op_cashflows, quarters)
    _, y_inv = sum_by_year(net_invest_cashflows, quarters)
    _, y_fin = sum_by_year(net_finance_cashflows, quarters)

    fig, ax = plt.subplots(figsize=(14, 7))

    x = np.arange(len(years))
    width = 0.25

    bars_op = ax.bar(x - width, y_op, width, label='经营现金流净额', color='royalblue', alpha=0.85)
    bars_inv = ax.bar(x, y_inv, width, label='投资现金流净额', color='orangered', alpha=0.85)
    bars_fin = ax.bar(x + width, y_fin, width, label='筹资现金流净额', color='seagreen', alpha=0.85)

    # 在柱子上方显示数值
    if args.disp:
        for bars in [bars_op, bars_inv, bars_fin]:
            for bar in bars:
                val = bar.get_height()
                y_pos = val if val >= 0 else val
                va = 'bottom' if val >= 0 else 'top'
                ax.text(bar.get_x() + bar.get_width() / 2, y_pos, f'{val:.1f}',
                        ha='center', va=va, fontsize=7)

    ax.axhline(y=0, color='black', linewidth=0.8)
    ax.set_xticks(x)
    ax.set_xticklabels(years, fontsize=10)
    ax.set_ylabel("金额（亿元）", fontsize=11)
    ax.set_title("福耀玻璃 - 经营/投资/筹资现金流净额（年度）", fontsize=14, fontweight='bold')
    ax.legend(loc='upper left', fontsize=9)
    ax.grid(axis='y', alpha=0.3)

    plt.tight_layout()
    plt.show()
elif args.cashability:
    fig, ax = plt.subplots(figsize=(18, 7))

    sm_label = '（平滑）' if args.sm else ''
    plot_cb = smooth(cash_balances) if args.sm else cash_balances
    plot_ie = smooth(invest_expenditures) if args.sm else invest_expenditures
    plot_cd = smooth(cash_dividends) if args.sm else cash_dividends
    plot_ibl = smooth(interest_bearing_liabs) if args.sm else interest_bearing_liabs

    ax.plot(quarters, plot_cb, marker='o', markersize=4, linewidth=1.5,
            label=f'现金余额{sm_label}', color='royalblue')
    ax.plot(quarters, plot_ie, marker='s', markersize=4, linewidth=1.5,
            label=f'投资支出{sm_label}', color='orangered')
    ax.plot(quarters, plot_cd, marker='^', markersize=4, linewidth=1.5,
            label=f'现金分红{sm_label}', color='seagreen')
    ax.plot(quarters, plot_ibl, marker='D', markersize=4, linewidth=1.5,
            label=f'有息负债{sm_label}', color='darkorange')

    if args.disp:
        annotate_points(ax, range(len(quarters)), plot_cb)
        annotate_points(ax, range(len(quarters)), plot_ie)
        annotate_points(ax, range(len(quarters)), plot_cd)
        annotate_points(ax, range(len(quarters)), plot_ibl)

    # 每隔4个季度画年份分隔线
    for i in range(0, len(quarters), 4):
        ax.axvline(x=i, color='gray', linestyle='--', linewidth=0.5, alpha=0.5)

    ax.set_xticks(range(len(quarters)))
    ax.set_xticklabels(quarters, rotation=45, ha='right', fontsize=8)
    ax.set_ylabel("金额（亿元）", fontsize=11)
    ax.set_title("福耀玻璃 - 现金余额 / 投资支出 / 现金分红 / 有息负债", fontsize=14, fontweight='bold')
    ax.legend(loc='upper left', fontsize=9)
    ax.grid(axis='y', alpha=0.3)

    plt.tight_layout()
    plt.show()
else:
    parser.print_help()