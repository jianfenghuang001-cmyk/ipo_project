import pandas as pd
import tushare as ts

# =========================
# 这里填入你自己的 Tushare Token
# =========================
TOKEN = "8fd6ffd81eb5560a2934976599a01dc3b29dcb219e8a955f1eaf5dd0"

# 初始化
pro = ts.pro_api(TOKEN)

print("开始下载 IPO 新股列表...")

# 取 2019-2023 的 IPO 新股数据
ipo = pro.new_share(start_date="20190101", end_date="20231231")

print("IPO 原始数据条数：", len(ipo))
print(ipo.head())

# 为了保险，再做一层日期过滤
ipo = ipo[
    (ipo["issue_date"] >= "20190101") &
    (ipo["issue_date"] <= "20231231")
].copy()

# 增加几个辅助字段
ipo["stock_code"] = ipo["ts_code"].str.split(".").str[0]
ipo["exchange"] = ipo["ts_code"].str.split(".").str[1]

def judge_board(code: str) -> str:
    if pd.isna(code):
        return ""
    if code.startswith("688"):
        return "科创板"
    if code.startswith("300"):
        return "创业板"
    if code.startswith("600") or code.startswith("601") or code.startswith("603") or code.startswith("605"):
        return "上交所主板"
    if code.startswith("000") or code.startswith("001") or code.startswith("002"):
        return "深交所主板"
    if code.startswith("430") or code.startswith("831") or code.startswith("832") or code.startswith("833") or code.startswith("835") or code.startswith("836") or code.startswith("837") or code.startswith("838") or code.startswith("839"):
        return "北交所/新三板相关"
    if code.startswith("8"):
        return "北交所"
    return "其他"

ipo["board"] = ipo["stock_code"].apply(judge_board)

# 调整列顺序
cols = [
    "ts_code", "stock_code", "name",
    "exchange", "board",
    "ipo_date", "issue_date",
    "amount", "market_amount", "price",
    "pe", "funds", "ballot"
]

ipo = ipo[cols]

# 保存为 Excel
output_file = "ipo_master_2019_2023.xlsx"
ipo.to_excel(output_file, index=False)

print(f"完成！文件已经保存为：{output_file}")
print("最终样本条数：", len(ipo))