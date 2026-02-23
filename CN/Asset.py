import argparse
import sys
from datetime import datetime
import akshare as ak
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
matplotlib.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'SimHei', 'STHeiti']
matplotlib.rcParams['axes.unicode_minus'] = False

# --- 解析命令行参数 ---
parser = argparse.ArgumentParser(description="抓取股票资产负债表数据并绘制柱状图")
parser.add_argument("-yp", type=int, default=5, dest="years_past", help="过去多少年的数据（默认5）")
parser.add_argument("-latest", action="store_true", help="只显示最新一期")
parser.add_argument("-cols", action="store_true", help="打印资产负债表所有科目字段名及示例值")
args = parser.parse_args()

# 福耀玻璃 SH600660
#STOCK_CODE = "SH600660"
#STOCK_NAME = "福耀玻璃"

# 格力电器 SZ000651
#STOCK_CODE = "SZ000651"
#STOCK_NAME = "格力电器"

#青岛港
#STOCK_CODE = "SZ000022"
#STOCK_NAME = "青岛港"

#中国海油
#STOCK_CODE = "SH600938"
#STOCK_NAME = "中国海油"

#东阿阿胶
#STOCK_CODE = "SZ000423"
#STOCK_NAME = "东阿阿胶"

#牧原股份
#STOCK_CODE = "SZ002714"
#STOCK_NAME = "牧原股份"

#长江电力
#STOCK_CODE = "SH600900"
#STOCK_NAME = "长江电力"

#宁沪高速
#STOCK_CODE = "SH600018"
#STOCK_NAME = "宁沪高速"

#中国神华
#STOCK_CODE = "SH601088"
#STOCK_NAME = "中国神华"

#云天化
STOCK_CODE = "SH600096"
STOCK_NAME = "云天化"

CURRENT_YEAR = datetime.now().year
START_YEAR = CURRENT_YEAR - args.years_past
START_DATE = f"{START_YEAR}-01-01"

# --- 抓取资产负债表 ---
print(f"正在抓取 {STOCK_NAME}({STOCK_CODE}) 资产负债表数据...")
bs_df = ak.stock_balance_sheet_by_report_em(symbol=STOCK_CODE)
bs_df["REPORT_DATE"] = pd.to_datetime(bs_df["REPORT_DATE"])
bs_df = bs_df[bs_df["REPORT_DATE"] >= START_DATE].copy()
bs_df = bs_df.drop_duplicates(subset="REPORT_DATE", keep="first")
bs_df = bs_df.sort_values("REPORT_DATE")

# --- 打印所有科目字段名 ---
if args.cols:
    latest_row = bs_df.iloc[-1]
    print(f"\n{'='*80}")
    print(f"{STOCK_NAME}({STOCK_CODE}) 资产负债表所有科目（共 {len(bs_df.columns)} 列）")
    print(f"最新报告期: {latest_row['REPORT_DATE'].strftime('%Y-%m-%d')}")
    print(f"{'='*80}")
    print(f"{'序号':<6s}{'字段名':<35s}{'示例值':>20s}")
    print(f"{'-'*61}")
    for i, col in enumerate(bs_df.columns, 1):
        val = latest_row[col]
        if pd.notna(val):
            if isinstance(val, (int, float)):
                val_str = f"{val/1e8:.4f} 亿" if abs(val) > 1e6 else f"{val}"
            else:
                val_str = str(val)
        else:
            val_str = "NaN"
        print(f"{i:<6d}{col:<35s}{val_str:>20s}")
    print(f"\n共 {len(bs_df.columns)} 个字段")
    sys.exit(0)

if args.latest:
    bs_df = bs_df.tail(1)

# 选取资产负债表主要科目
# --- 资产类 ---
asset_cols = {
    "MONETARYFUNDS": "货币资金",
    "TRADE_FINASSET_NOTFVTPL": "交易性金融资产",
    "NOTE_ACCOUNTS_RECE": "应收票据及应收账款",
    "ACCOUNTS_RECE": "应收账款",
    "PREPAYMENT": "预付款项",
    "OTHER_RECE_SUM": "其他应收款合计",
    "INVENTORY": "存货",
    "CONTRACT_ASSET": "合同资产",
    "OTHER_CURRENT_ASSET": "其他流动资产",
    "TOTAL_CURRENT_ASSETS": "流动资产合计",
    "LONG_EQUITY_INVEST": "长期股权投资",
    "OTHER_EQUITY_INVEST": "其他权益工具投资",
    "FIXED_ASSET": "固定资产",
    "CIP": "在建工程",
    "USERIGHT_ASSET": "使用权资产",
    "INTANGIBLE_ASSET": "无形资产",
    "GOODWILL": "商誉",
    "LONG_PREPAID_EXPENSE": "长期待摊费用",
    "DEFER_TAX_ASSET": "递延所得税资产",
    "OTHER_NONCURRENT_ASSET": "其他非流动资产",
    "TOTAL_NONCURRENT_ASSETS": "非流动资产合计",
    "TOTAL_ASSETS": "资产总计",
}

# --- 负债类 ---
liability_cols = {
    "SHORT_LOAN": "短期借款",
    "TRADE_FINLIAB_NOTFVTPL": "交易性金融负债",
    "NOTE_PAYABLE": "应付票据",
    "ACCOUNTS_PAYABLE": "应付账款",
    "ADVANCE_RECEIVABLES": "预收款项",
    "CONTRACT_LIAB": "合同负债",
    "STAFF_SALARY_PAYABLE": "应付职工薪酬",
    "TAX_PAYABLE": "应交税费",
    "DIVIDEND_PAYABLE": "应付股利",
    "OTHER_PAYABLE_SUM": "其他应付款合计",
    "NONCURRENT_LIAB_1YEAR": "长期债务的流动部分",
    "OTHER_CURRENT_LIAB": "其他流动负债",
    "TOTAL_CURRENT_LIAB": "流动负债合计",
    "LONG_LOAN": "长期借款",
    "BONDS_PAYABLE": "应付债券",
    "LEASE_LIAB": "租赁负债",
    "LONG_PAYABLE": "长期应付款",
    "DEFER_TAX_LIAB": "递延所得税负债",
    "OTHER_NONCURRENT_LIAB": "其他非流动负债",
    "TOTAL_NONCURRENT_LIAB": "非流动负债合计",
    "TOTAL_LIABILITIES": "负债合计",
}

# --- 所有者权益类 ---
equity_cols = {
    "SHARE_CAPITAL": "股本",
    "CAPITAL_RESERVE": "资本公积",
    "TREASURY_SHARES": "库存股",
    "OTHER_COMPRE_INCOME": "其他综合收益",
    "SURPLUS_RESERVE": "盈余公积",
    "UNASSIGN_RPOFIT": "未分配利润",
    "TOTAL_PARENT_EQUITY": "归属于母公司所有者权益",
    "MINORITY_EQUITY": "少数股东权益",
    "TOTAL_EQUITY": "所有者权益合计",
    "TOTAL_LIAB_EQUITY": "负债和所有者权益总计",
}

all_cols = {}
all_cols.update(asset_cols)
all_cols.update(liability_cols)
all_cols.update(equity_cols)

# 筛选在数据中实际存在的列
available_cols = {k: v for k, v in all_cols.items() if k in bs_df.columns}

# 构造绘图用的 DataFrame
report_dates = bs_df["REPORT_DATE"].dt.strftime("%Y-%m-%d").tolist()

# --- 打印数据表格 ---
print(f"\n{'='*80}")
print(f"{STOCK_NAME} 资产负债表（单位：亿元）")
print(f"{'='*80}")

for date_label, row in zip(report_dates, bs_df.itertuples()):
    print(f"\n--- {date_label} ---")
    for col_key, col_name in available_cols.items():
        val = getattr(row, col_key, None)
        if pd.notna(val):
            print(f"  {col_name:　<12s}: {val/1e8:>12.2f} 亿")

# --- 绘制柱状图 ---
# 分三组绘制：资产、负债、权益

def plot_group(group_cols, title, bs_data, dates):
    """绘制一组科目的柱状图"""
    cols_in_data = {k: v for k, v in group_cols.items() if k in bs_data.columns}
    if not cols_in_data:
        print(f"  {title}: 无可用数据")
        return

    # 过滤掉全为 NaN 或全为 0 的列
    valid_cols = {}
    for k, v in cols_in_data.items():
        series = bs_data[k]
        if series.notna().any() and (series.fillna(0) != 0).any():
            valid_cols[k] = v

    if not valid_cols:
        print(f"  {title}: 所有科目数据为空")
        return

    # 识别合计类科目
    total_keys = {k for k in valid_cols if "TOTAL" in k}

    n_dates = len(dates)
    n_cols = len(valid_cols)

    fig, ax = plt.subplots(figsize=(max(14, n_cols * 1.2), 8))

    x = range(n_cols)
    width = 0.8 / n_dates  # 每组柱子的宽度

    colors = plt.cm.tab10.colors if n_dates <= 10 else plt.cm.tab20.colors

    for i, (date_label, row_idx) in enumerate(zip(dates, bs_data.index)):
        values = []
        bar_colors = []
        for col_key in valid_cols:
            val = bs_data.loc[row_idx, col_key]
            values.append(val / 1e8 if pd.notna(val) else 0)
            # 合计科目用红色，其他用默认颜色
            if col_key in total_keys:
                bar_colors.append('red')
            else:
                bar_colors.append(colors[i % len(colors)])

        offsets = [xi - 0.4 + width * i + width / 2 for xi in x]
        bars = ax.bar(offsets, values, width=width, label=date_label,
                      color=bar_colors, edgecolor='white', linewidth=0.5)

        # 在柱子上方标注数值（只在柱子数量不多时）
        if n_dates <= 3:
            for bar, val in zip(bars, values):
                if abs(val) > 0.01:
                    ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height(),
                            f'{val:.1f}', ha='center', va='bottom', fontsize=6, rotation=45)

    ax.set_xticks(range(n_cols))
    # 合计科目的标签也用红色
    col_keys_list = list(valid_cols.keys())
    col_labels = list(valid_cols.values())
    ax.set_xticklabels(col_labels, rotation=45, ha='right', fontsize=9)
    for idx, tick_label in enumerate(ax.get_xticklabels()):
        if col_keys_list[idx] in total_keys:
            tick_label.set_color('red')
            tick_label.set_fontweight('bold')

    ax.set_ylabel("金额（亿元）", fontsize=11)
    ax.set_title(f"{STOCK_NAME} - {title}", fontsize=14, fontweight='bold')
    ax.legend(loc='upper right', fontsize=8)
    ax.grid(axis='y', alpha=0.3)
    ax.axhline(y=0, color='black', linewidth=0.5)

    plt.tight_layout()
    plt.show()


print("\n正在绘制柱状图...")

# 合并资产和负债科目到一个图中
asset_liability_cols = {}
asset_liability_cols.update(asset_cols)
asset_liability_cols.update(liability_cols)
plot_group(asset_liability_cols, "资产与负债类科目", bs_df.set_index(bs_df.index), report_dates)

plot_group(equity_cols, "所有者权益类科目", bs_df.set_index(bs_df.index), report_dates)

# --- 绘制资产负债结构总览饼图（最新一期）---
latest = bs_df.iloc[-1]
latest_date = report_dates[-1]

fig, axes = plt.subplots(1, 2, figsize=(16, 7))

# 资产结构
asset_items = {}
for k, v in asset_cols.items():
    if k in ["TOTAL_CURRENT_ASSETS", "TOTAL_NONCURRENT_ASSETS", "TOTAL_ASSETS"]:
        continue
    val = latest.get(k, 0)
    if pd.notna(val) and val > 0:
        asset_items[v] = val / 1e8

if asset_items:
    # 只显示占比 > 2% 的，其余归入"其他"
    total = sum(asset_items.values())
    main_items = {k: v for k, v in asset_items.items() if v / total > 0.02}
    other = total - sum(main_items.values())
    if other > 0.01:
        main_items["其他"] = other
    axes[0].pie(main_items.values(), labels=main_items.keys(), autopct='%1.1f%%',
                startangle=90, textprops={'fontsize': 9})
    axes[0].set_title(f"资产结构 ({latest_date})", fontsize=13, fontweight='bold')

# 负债+权益结构
le_items = {}
for k, v in liability_cols.items():
    if "TOTAL" in k:
        continue
    val = latest.get(k, 0)
    if pd.notna(val) and val > 0:
        le_items[v] = val / 1e8
for k, v in equity_cols.items():
    if "TOTAL" in k:
        continue
    val = latest.get(k, 0)
    if pd.notna(val) and val > 0:
        le_items[v] = val / 1e8

if le_items:
    total = sum(le_items.values())
    main_items = {k: v for k, v in le_items.items() if v / total > 0.02}
    other = total - sum(main_items.values())
    if other > 0.01:
        main_items["其他"] = other
    axes[1].pie(main_items.values(), labels=main_items.keys(), autopct='%1.1f%%',
                startangle=90, textprops={'fontsize': 9})
    axes[1].set_title(f"负债与权益结构 ({latest_date})", fontsize=13, fontweight='bold')

plt.suptitle(f"{STOCK_NAME} 资产负债结构总览", fontsize=15, fontweight='bold')
plt.tight_layout()
plt.show()

print("\n完成！")
