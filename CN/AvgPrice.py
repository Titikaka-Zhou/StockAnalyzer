
import argparse
import sys
from datetime import datetime
import yfinance as yf
import akshare as ak
import pandas as pd

# --- 解析命令行参数 ---
parser = argparse.ArgumentParser(description="抓取股票季度数据")
parser.add_argument("-s",  action="store_true", help="抓取股价数据")
parser.add_argument("-r",  action="store_true", help="抓取营收数据")
parser.add_argument("-np", action="store_true", dest="net_profit", help="抓取净利润数据")
parser.add_argument("-oc", action="store_true", dest="op_cashflow", help="抓取经营现金流数据")
parser.add_argument("-eps", action="store_true", help="抓取每股收益数据")
parser.add_argument("-yp", type=int, default=10, dest="years_past", help="过去多少年的数据（默认10）")
args = parser.parse_args()

# 如果没有指定任何参数，默认全部抓取
if not (args.s or args.r or args.net_profit or args.op_cashflow or args.eps):
    args.s = args.r = args.net_profit = args.op_cashflow = args.eps = True

# 判断是否需要利润表（营收、净利润或每股收益）
need_profit = args.r or args.net_profit or args.eps
# 判断是否需要现金流量表
need_cashflow = args.op_cashflow

TICKER = "600941.SS"
STOCK_CODE = "SH600941"  # akshare 用带市场前缀的代码（SH/SZ）

CURRENT_YEAR = datetime.now().year
START_YEAR = CURRENT_YEAR - args.years_past
START_DATE = f"{START_YEAR}-01-01"
END_DATE = f"{CURRENT_YEAR + 1}-01-01"

# --- 抓取股价数据 ---
if args.s:
    df = yf.download(
        TICKER,
        start=START_DATE,
        end=END_DATE,
        auto_adjust=True
    )

    # 转为季度频率并取平均
    quarterly_avg_price = (
        df["Close"]
        .resample("QE")
        .mean()
    )

    # 转为一维数组（flatten nested lists）
    price = quarterly_avg_price.squeeze().tolist()

# 累计值转单季值：Q1直接用，Q2-Q4 需要减去上一期累计
def cum_to_quarterly(series):
    quarterly_vals = []
    q_dates = []
    for yr in sorted(series.index.year.unique()):
        yr_data = series[series.index.year == yr].sort_index()
        prev = 0
        for dt, val in yr_data.items():
            quarterly_vals.append(val - prev)
            q_dates.append(dt)
            prev = val
    return quarterly_vals, pd.DatetimeIndex(q_dates)

# --- 通过 akshare 抓取利润表数据（营收 / 净利润）---
if need_profit:
    profit_df = ak.stock_profit_sheet_by_report_em(symbol=STOCK_CODE)
    profit_df["REPORT_DATE"] = pd.to_datetime(profit_df["REPORT_DATE"])
    profit_df = profit_df[profit_df["REPORT_DATE"] >= START_DATE].copy()
    profit_df = profit_df.sort_values("REPORT_DATE")

    if args.r:
        profit_rev = profit_df[["REPORT_DATE", "OPERATE_INCOME"]].dropna()
        profit_rev = profit_rev.drop_duplicates(subset="REPORT_DATE", keep="first")
        profit_rev = profit_rev.set_index("REPORT_DATE").sort_index()
        revenue, rev_dates = cum_to_quarterly(profit_rev["OPERATE_INCOME"])

    if args.net_profit:
        profit_np = profit_df[["REPORT_DATE", "PARENT_NETPROFIT"]].dropna()
        profit_np = profit_np.drop_duplicates(subset="REPORT_DATE", keep="first")
        profit_np = profit_np.set_index("REPORT_DATE").sort_index()
        net_profit, np_dates = cum_to_quarterly(profit_np["PARENT_NETPROFIT"])

    if args.eps:
        profit_eps = profit_df[["REPORT_DATE", "BASIC_EPS"]].dropna()
        profit_eps = profit_eps.drop_duplicates(subset="REPORT_DATE", keep="first")
        profit_eps = profit_eps.set_index("REPORT_DATE").sort_index()
        eps, eps_dates = cum_to_quarterly(profit_eps["BASIC_EPS"])

# --- 通过 akshare 抓取经营活动现金流数据 ---
if need_cashflow:
    cf_df = ak.stock_cash_flow_sheet_by_report_em(symbol=STOCK_CODE)
    cf_df["REPORT_DATE"] = pd.to_datetime(cf_df["REPORT_DATE"])
    cf_df = cf_df[cf_df["REPORT_DATE"] >= START_DATE].copy()
    cf_df = cf_df.sort_values("REPORT_DATE")

    cf_op = cf_df[["REPORT_DATE", "NETCASH_OPERATE"]].dropna()
    cf_op = cf_op.drop_duplicates(subset="REPORT_DATE", keep="first")
    cf_op = cf_op.set_index("REPORT_DATE").sort_index()

    op_cashflow, cf_dates = cum_to_quarterly(cf_op["NETCASH_OPERATE"])

# --- 格式化输出函数 ---
def print_formatted(name, data, dates, fmt=".2f", scale=1):
    """按年份分组打印，每4个一行"""
    print(f"{name} = [")
    i = 0
    while i < len(data):
        year = dates[i].year
        # 收集同一年份的数据
        chunk = []
        while i < len(data) and dates[i].year == year:
            chunk.append(data[i] / scale)
            i += 1
        values = ", ".join(f"{v:{fmt}}" for v in chunk)
        if i == len(data) and len(chunk) < 4:
            padding = " " * (4 - len(chunk)) * 7
            print(f"    {values},{padding} # {year} (to Q{len(chunk)})")
        else:
            print(f"    {values},    # {year}")
    print("]")

# --- 输出股价 ---
if args.s:
    print("stock_prices = [")
    for i in range(0, len(price), 4):
        chunk = price[i:i+4]
        year = START_YEAR + i // 4
        values = ", ".join(f"{v:.2f}" for v in chunk)
        if len(chunk) < 4:
            padding = " " * (4 - len(chunk)) * 7
            print(f"    {values},{padding} # {year} (to Q{len(chunk)})")
        else:
            print(f"    {values},    # {year}")
    print("]")
    print()

# --- 输出营收（单位：亿元，即除以1亿）---
if args.r:
    print_formatted("revenues", revenue, rev_dates, fmt=".1f", scale=1e8)
    print()

# --- 输出归母净利润（单位：亿元）---
if args.net_profit:
    print_formatted("net_profits", net_profit, np_dates, fmt=".1f", scale=1e8)
    print()

# --- 输出经营活动现金流净额（单位：亿元）---
if args.op_cashflow:
    print_formatted("op_cashflows", op_cashflow, cf_dates, fmt=".1f", scale=1e8)
    print()

# --- 输出每股收益（单位：元）---
if args.eps:
    print_formatted("eps", eps, eps_dates, fmt=".2f", scale=1)
