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
parser.add_argument("-noc", action="store_true", dest="net_op_cashflow", help="抓取经营现金流净额数据")
parser.add_argument("-fc", action="store_true", dest="free_cashflow", help="抓取自由现金流数据")
parser.add_argument("-nic", action="store_true", dest="net_invest_cashflow", help="抓取投资现金流净额数据")
parser.add_argument("-nfc", action="store_true", dest="net_finance_cashflow", help="抓取筹资现金流净额数据")
parser.add_argument("-ar", action="store_true", dest="all_receivable", help="抓取所有应收科目总额")
parser.add_argument("-inv", action="store_true", dest="inventory", help="抓取存货数据")
parser.add_argument("-cb", action="store_true", dest="cash_balance", help="抓取现金余额数据")
parser.add_argument("-ie", action="store_true", dest="invest_expenditure", help="抓取投资支出数据")
parser.add_argument("-cd", action="store_true", dest="cash_dividend", help="抓取现金分红数据")
parser.add_argument("-ibl", action="store_true", dest="interest_bearing_liab", help="抓取有息负债数据")
parser.add_argument("-eps", action="store_true", help="抓取每股收益数据")
parser.add_argument("-yp", type=int, default=10, dest="years_past", help="过去多少年的数据（默认10）")
args = parser.parse_args()

# 如果没有指定任何参数，默认全部抓取
if not (args.s or args.r or args.net_profit or args.op_cashflow or args.eps
        or args.net_op_cashflow or args.free_cashflow or args.net_invest_cashflow
        or args.net_finance_cashflow or args.all_receivable or args.inventory
        or args.cash_balance or args.invest_expenditure or args.cash_dividend
        or args.interest_bearing_liab):
    args.s = args.r = args.net_profit = args.op_cashflow = args.eps = True

# 判断是否需要利润表（营收、净利润或每股收益）
need_profit = args.r or args.net_profit or args.eps
# 判断是否需要现金流量表
need_cashflow = (args.op_cashflow or args.net_op_cashflow or args.free_cashflow
                 or args.net_invest_cashflow or args.net_finance_cashflow
                 or args.invest_expenditure or args.cash_dividend)
# 判断是否需要资产负债表
need_balance = (args.all_receivable or args.inventory or args.cash_balance
                or args.interest_bearing_liab)

#福耀玻璃
#TICKER = "600660.SS"
#STOCK_CODE = "SH600660"  # akshare 用带市场前缀的代码（SH/SZ）

#格力电器
#TICKER = "000651.SZ"
#STOCK_CODE = "SZ000651"

#伊利股份
#TICKER = "600887.SS"
#STOCK_CODE = "SH600887"

#五粮液
#TICKER = "000858.SZ"
#STOCK_CODE = "SZ000858"

#青岛港
#TICKER = "601298.SS"
#STOCK_CODE = "SH601298"

#中国海油
TICKER = "601857.SS"
STOCK_CODE = "SH601857"

#东阿阿胶
#TICKER = "000423.SZ"
#STOCK_CODE = "SZ000423"

#牧原股份
#TICKER = "002714.SZ"
#STOCK_CODE = "SZ002714"

#长江电力
#TICKER = "600900.SS"
#STOCK_CODE = "SH600900"

#宁沪高速
#TICKER = "600018.SS"
#STOCK_CODE = "SH600018"

#中国神华
#TICKER = "601088.SS"
#STOCK_CODE = "SH601088"

#云天化
#TICKER = "600096.SS"
#STOCK_CODE = "SH600096"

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

# --- 通过 akshare 抓取现金流量表数据 ---
if need_cashflow:
    cf_df = ak.stock_cash_flow_sheet_by_report_em(symbol=STOCK_CODE)
    cf_df["REPORT_DATE"] = pd.to_datetime(cf_df["REPORT_DATE"])
    cf_df = cf_df[cf_df["REPORT_DATE"] >= START_DATE].copy()
    cf_df = cf_df.drop_duplicates(subset="REPORT_DATE", keep="first")
    cf_df = cf_df.sort_values("REPORT_DATE")

    # 经营现金流（原有 -oc）
    if args.op_cashflow:
        cf_op = cf_df[["REPORT_DATE", "NETCASH_OPERATE"]].dropna()
        cf_op = cf_op.drop_duplicates(subset="REPORT_DATE", keep="first")
        cf_op = cf_op.set_index("REPORT_DATE").sort_index()
        op_cashflow, cf_dates = cum_to_quarterly(cf_op["NETCASH_OPERATE"])

    # 经营现金流净额（-noc）：经营活动现金流入 - 经营活动现金流出
    if args.net_op_cashflow:
        cf_noc = cf_df[["REPORT_DATE", "NETCASH_OPERATE"]].dropna()
        cf_noc = cf_noc.drop_duplicates(subset="REPORT_DATE", keep="first")
        cf_noc = cf_noc.set_index("REPORT_DATE").sort_index()
        net_op_cashflow, noc_dates = cum_to_quarterly(cf_noc["NETCASH_OPERATE"])

    # 投资现金流净额（-nic）
    if args.net_invest_cashflow:
        cf_nic = cf_df[["REPORT_DATE", "NETCASH_INVEST"]].dropna()
        cf_nic = cf_nic.drop_duplicates(subset="REPORT_DATE", keep="first")
        cf_nic = cf_nic.set_index("REPORT_DATE").sort_index()
        net_invest_cashflow, nic_dates = cum_to_quarterly(cf_nic["NETCASH_INVEST"])

    # 筹资现金流净额（-nfc）
    if args.net_finance_cashflow:
        cf_nfc = cf_df[["REPORT_DATE", "NETCASH_FINANCE"]].dropna()
        cf_nfc = cf_nfc.drop_duplicates(subset="REPORT_DATE", keep="first")
        cf_nfc = cf_nfc.set_index("REPORT_DATE").sort_index()
        net_finance_cashflow, nfc_dates = cum_to_quarterly(cf_nfc["NETCASH_FINANCE"])

    # 投资支出（-ie）：购建固定资产、无形资产和其他长期资产支付的现金
    if args.invest_expenditure:
        capex_col = "CONSTRUCT_LONG_ASSET"
        if capex_col not in cf_df.columns:
            for alt_col in ["BUY_FIX_ASSET_INTANGIBLE", "PURCHASE_FIXEDASSET"]:
                if alt_col in cf_df.columns:
                    cf_df[capex_col] = cf_df[alt_col]
                    break
        if capex_col in cf_df.columns:
            cf_ie = cf_df[["REPORT_DATE", capex_col]].dropna()
            cf_ie = cf_ie.drop_duplicates(subset="REPORT_DATE", keep="first")
            cf_ie = cf_ie.set_index("REPORT_DATE").sort_index()
            invest_expenditure, ie_dates = cum_to_quarterly(cf_ie[capex_col])
        else:
            print("错误: 无法获取投资支出，缺少资本支出字段")
            args.invest_expenditure = False

    # 现金分红（-cd）：分配股利、利润或偿付利息支付的现金
    if args.cash_dividend:
        div_col = "ASSIGN_DIVIDEND_PORFIT"
        if div_col not in cf_df.columns:
            for alt_col in ["DISTRIBUTION_DIVIDEND_PROFIT", "PAY_DIVIDEND_PROFIT"]:
                if alt_col in cf_df.columns:
                    cf_df[div_col] = cf_df[alt_col]
                    break
        if div_col in cf_df.columns:
            cf_cd = cf_df[["REPORT_DATE", div_col]].dropna()
            cf_cd = cf_cd.drop_duplicates(subset="REPORT_DATE", keep="first")
            cf_cd = cf_cd.set_index("REPORT_DATE").sort_index()
            cash_dividend, cd_dates = cum_to_quarterly(cf_cd[div_col])
        else:
            print("错误: 无法获取现金分红，缺少相关字段")
            print("可用的现金流量表字段:")
            for c in cf_df.columns:
                print(f"  {c}")
            args.cash_dividend = False

    # 自由现金流（-fc）：经营活动现金流净额 - 购建固定资产、无形资产和其他长期资产支付的现金
    if args.free_cashflow:
        # NETCASH_OPERATE: 经营活动现金流净额
        # CONSTRUCT_LONG_ASSET: 购建固定资产、无形资产和其他长期资产支付的现金
        fc_cols = ["REPORT_DATE", "NETCASH_OPERATE", "CONSTRUCT_LONG_ASSET"]
        fc_available = [c for c in fc_cols if c in cf_df.columns]
        if "CONSTRUCT_LONG_ASSET" not in cf_df.columns:
            print("警告: 未找到 CONSTRUCT_LONG_ASSET 字段，尝试使用其他字段名...")
            # 备选字段名
            for alt_col in ["BUY_FIX_ASSET_INTANGIBLE", "PURCHASE_FIXEDASSET"]:
                if alt_col in cf_df.columns:
                    cf_df["CONSTRUCT_LONG_ASSET"] = cf_df[alt_col]
                    print(f"  使用 {alt_col} 替代")
                    break

        if "CONSTRUCT_LONG_ASSET" in cf_df.columns:
            cf_fc = cf_df[["REPORT_DATE", "NETCASH_OPERATE", "CONSTRUCT_LONG_ASSET"]].dropna()
            cf_fc = cf_fc.drop_duplicates(subset="REPORT_DATE", keep="first")
            cf_fc = cf_fc.set_index("REPORT_DATE").sort_index()

            op_vals, fc_op_dates = cum_to_quarterly(cf_fc["NETCASH_OPERATE"])
            capex_vals, _ = cum_to_quarterly(cf_fc["CONSTRUCT_LONG_ASSET"])

            # 自由现金流 = 经营现金流净额 - 资本支出（CONSTRUCT_LONG_ASSET 已经是正数，表示支出）
            free_cashflow = [op - capex for op, capex in zip(op_vals, capex_vals)]
            fc_dates = fc_op_dates
        else:
            print("错误: 无法计算自由现金流，缺少资本支出字段")
            print("可用的现金流量表字段:")
            for c in cf_df.columns:
                print(f"  {c}")
            args.free_cashflow = False

# --- 通过 akshare 抓取资产负债表数据（应收科目 / 存货）---
if need_balance:
    bs_df = ak.stock_balance_sheet_by_report_em(symbol=STOCK_CODE)
    bs_df["REPORT_DATE"] = pd.to_datetime(bs_df["REPORT_DATE"])
    bs_df = bs_df[bs_df["REPORT_DATE"] >= START_DATE].copy()
    bs_df = bs_df.drop_duplicates(subset="REPORT_DATE", keep="first")
    bs_df = bs_df.sort_values("REPORT_DATE")

    bs_dates = bs_df["REPORT_DATE"].tolist()

    # 所有应收科目总额（-ar）
    if args.all_receivable:
        # 应收科目：应收票据、应收账款、应收款项融资、预付款项、其他应收款
        receivable_cols = [
            "NOTE_RECEIVABLE",          # 应收票据
            "ACCOUNTS_RECE",            # 应收账款
            "FINANCE_RECE",             # 应收款项融资
            "PREPAYMENT",               # 预付款项
            "OTHER_RECE_SUM",           # 其他应收款合计
            "LONG_RECE",                # 长期应收款
            "CONTRACT_ASSET",           # 合同资产
        ]
        available_rece_cols = [c for c in receivable_cols if c in bs_df.columns]
        print(f"应收科目包含: {', '.join(available_rece_cols)}")

        all_receivable = []
        ar_dates = []
        for _, row in bs_df.iterrows():
            total = 0
            for col in available_rece_cols:
                val = row.get(col, 0)
                if pd.notna(val):
                    total += val
            all_receivable.append(total)
            ar_dates.append(row["REPORT_DATE"])
        ar_dates = pd.DatetimeIndex(ar_dates)

    # 现金余额（-cb）
    if args.cash_balance:
        # 货币资金 + 交易性金融资产（如有）
        cash_cols = ["MONETARYFUNDS"]
        available_cash_cols = [c for c in cash_cols if c in bs_df.columns]
        if not available_cash_cols:
            # 备选字段名
            for alt in ["CURRENCY_FUNDS", "CASH_EQUIVALENTS"]:
                if alt in bs_df.columns:
                    available_cash_cols.append(alt)
                    break
        if available_cash_cols:
            cash_balance = []
            cb_dates = []
            for _, row in bs_df.iterrows():
                total = 0
                for col in available_cash_cols:
                    val = row.get(col, 0)
                    if pd.notna(val):
                        total += val
                cash_balance.append(total)
                cb_dates.append(row["REPORT_DATE"])
            cb_dates = pd.DatetimeIndex(cb_dates)
        else:
            print("错误: 无法获取现金余额，缺少相关字段")
            args.cash_balance = False

    # 有息负债（-ibl）
    if args.interest_bearing_liab:
        ibl_cols = [
            "SHORT_LOAN",               # 短期借款
            "NONCURRENT_LIAB_1YEAR",    # 一年内到期的非流动负债
            "LONG_LOAN",                # 长期借款
            "BOND_PAYABLE",             # 应付债券
            "LONG_PAYABLE",             # 长期应付款
            "LEASE_LIAB",               # 租赁负债
        ]
        available_ibl_cols = [c for c in ibl_cols if c in bs_df.columns]
        print(f"有息负债科目包含: {', '.join(available_ibl_cols)}")

        interest_bearing_liab = []
        ibl_dates = []
        for _, row in bs_df.iterrows():
            total = 0
            for col in available_ibl_cols:
                val = row.get(col, 0)
                if pd.notna(val):
                    total += val
            interest_bearing_liab.append(total)
            ibl_dates.append(row["REPORT_DATE"])
        ibl_dates = pd.DatetimeIndex(ibl_dates)

    # 存货（-inv）
    if args.inventory:
        inv_data = bs_df[["REPORT_DATE", "INVENTORY"]].dropna()
        inventory = inv_data["INVENTORY"].tolist()
        inv_dates = pd.DatetimeIndex(inv_data["REPORT_DATE"].tolist())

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

# --- 输出经营现金流净额（单位：亿元）---
if args.net_op_cashflow:
    print_formatted("net_op_cashflows", net_op_cashflow, noc_dates, fmt=".1f", scale=1e8)
    print()

# --- 输出自由现金流（单位：亿元）---
if args.free_cashflow:
    print_formatted("free_cashflows", free_cashflow, fc_dates, fmt=".1f", scale=1e8)
    print()

# --- 输出投资现金流净额（单位：亿元）---
if args.net_invest_cashflow:
    print_formatted("net_invest_cashflows", net_invest_cashflow, nic_dates, fmt=".1f", scale=1e8)
    print()

# --- 输出筹资现金流净额（单位：亿元）---
if args.net_finance_cashflow:
    print_formatted("net_finance_cashflows", net_finance_cashflow, nfc_dates, fmt=".1f", scale=1e8)
    print()

# --- 输出投资支出（单位：亿元）---
if args.invest_expenditure:
    print_formatted("invest_expenditures", invest_expenditure, ie_dates, fmt=".1f", scale=1e8)
    print()

# --- 输出现金分红（单位：亿元）---
if args.cash_dividend:
    print_formatted("cash_dividends", cash_dividend, cd_dates, fmt=".1f", scale=1e8)
    print()

# --- 输出所有应收科目总额（单位：亿元）---
if args.all_receivable:
    print_formatted("all_receivables", all_receivable, ar_dates, fmt=".1f", scale=1e8)
    print()

# --- 输出存货（单位：亿元）---
if args.inventory:
    print_formatted("inventories", inventory, inv_dates, fmt=".1f", scale=1e8)
    print()

# --- 输出现金余额（单位：亿元）---
if args.cash_balance:
    print_formatted("cash_balances", cash_balance, cb_dates, fmt=".1f", scale=1e8)
    print()

# --- 输出有息负债（单位：亿元）---
if args.interest_bearing_liab:
    print_formatted("interest_bearing_liabs", interest_bearing_liab, ibl_dates, fmt=".1f", scale=1e8)
    print()

# --- 输出每股收益（单位：元）---
if args.eps:
    print_formatted("eps", eps, eps_dates, fmt=".2f", scale=1)
