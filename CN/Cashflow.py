import argparse
import numpy as np
import matplotlib.pyplot as plt
import matplotlib
matplotlib.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'SimHei', 'STHeiti']
matplotlib.rcParams['axes.unicode_minus'] = False

# --- 解析命令行参数 ---
parser = argparse.ArgumentParser(description="绘制分析对象财务数据对比曲线")
parser.add_argument("-npnoc", action="store_true", help="绘制净利润 vs 经营现金流净额对比曲线")
parser.add_argument("-npfc", action="store_true", help="绘制净利润 vs 自由现金流对比曲线")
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
#    '16Q1', '16Q2', '16Q3', '16Q4', 
#    '17Q1', '17Q2', '17Q3', '17Q4',
#    '18Q1', '18Q2', '18Q3', '18Q4', 
#    '19Q1', '19Q2', '19Q3', '19Q4',
#    '20Q1', '20Q2', '20Q3', '20Q4', 
#    '21Q1', '21Q2', '21Q3', '21Q4',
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
    389.0, 427.3, 383.0, 288.1,    # 2022
    436.3, 416.5, 463.8, 297.6,    # 2023
    457.7, 430.4, 439.8, 318.9,    # 2024
    468.1, 371.9, 422.9,        # 2025 (to Q3)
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
    844.2, 1116.4, 1174.9, 802.2,    # 2022
    1263.8, 953.2, 1192.9, 1158.5,    # 2023
    1112.6, 1071.6, 1137.4, 743.7,    # 2024
    1394.4, 876.3, 1160.4,        # 2025 (to Q3)
]

free_cashflows = [
    325.3, 612.5, 615.0, -52.6,    # 2022
    754.9, 338.0, 565.4, 85.1,    # 2023
    560.2, 446.4, 441.2, -409.0,    # 2024
    818.2, 304.5, 531.7,        # 2025 (to Q3)
]

net_invest_cashflows = [
    -447.6, -449.4, -527.0, -905.7,    # 2022
    -709.7, -484.4, -458.7, -904.7,    # 2023
    -604.0, -809.7, -558.0, -1101.8,    # 2024
    -435.5, -776.1, -654.4,        # 2025 (to Q3)
]

net_finance_cashflows = [
    -55.6, -205.8, -552.7, -323.0,    # 2022
    -36.4, -750.5, -539.0, -142.7,    # 2023
    -654.4, -675.7, -446.1, -12.6,    # 2024
    -85.0, -464.1, -556.0,        # 2025 (to Q3)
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
    518.9, 503.9, 559.9, 854.8,    # 2022
    509.0, 615.2, 627.6, 1073.3,    # 2023
    552.4, 625.2, 696.2, 1152.8,    # 2024
    576.2, 571.8, 628.6,        # 2025 (to Q3)
]

cash_dividends = [
    43.3, 63.1, 532.2, 126.7,    # 2022
    50.7, 417.2, 470.1, 127.8,    # 2023
    70.5, 451.5, 489.0, 51.5,    # 2024
    59.9, 478.1, 462.3,        # 2025 (to Q3)
]

cash_balances = [
    1904.2, 2462.4, 2647.3, 2250.5,    # 2022
    2960.6, 2625.5, 2765.9, 2698.7,    # 2023
    2605.2, 2388.8, 2536.0, 2162.5,    # 2024
    2915.7, 2844.9, 2827.7,        # 2025 (to Q3)
]

interest_bearing_liabs = [
    4719.2, 4644.6, 4700.2, 4496.1,    # 2022
    4510.6, 4257.3, 4196.4, 4134.4,    # 2023
    3553.4, 3345.7, 3361.7, 3557.5,    # 2024
    3651.1, 3693.3, 3592.5,        # 2025 (to Q3)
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
    ax.set_title("分析对象 - 净利润 vs 经营现金流净额", fontsize=14, fontweight='bold')
    ax.legend(loc='upper left', fontsize=9)
    ax.grid(axis='y', alpha=0.3)

    plt.tight_layout()
    plt.show()
elif args.npfc:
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
    ax.set_title("分析对象 - 净利润 vs 自由现金流", fontsize=14, fontweight='bold')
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
    ax.set_title("分析对象 - 经营/投资/筹资现金流净额（季度）", fontsize=14, fontweight='bold')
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
    ax.set_title("分析对象 - 经营/投资/筹资现金流净额（年度）", fontsize=14, fontweight='bold')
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
    ax.set_title("分析对象 - 现金余额 / 投资支出 / 现金分红 / 有息负债", fontsize=14, fontweight='bold')
    ax.legend(loc='upper left', fontsize=9)
    ax.grid(axis='y', alpha=0.3)

    plt.tight_layout()
    plt.show()
else:
    parser.print_help()