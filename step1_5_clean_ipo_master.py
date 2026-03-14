import pandas as pd

print("开始读取原始样本表...")
df = pd.read_excel("ipo_master_2019_2023.xlsx")

print("原始样本条数：", len(df))
print(df.head())

# -----------------------------------
# 1. 统一板块名称
# -----------------------------------
def clean_board(x):
    x = str(x).strip()
    if x == "主板":
        return "深交所主板"
    return x

df["board"] = df["board"].apply(clean_board)

# -----------------------------------
# 2. 只保留 A 股常见板块
# -----------------------------------
valid_boards = ["上交所主板", "深交所主板", "科创板", "创业板", "北交所"]
df = df[df["board"].isin(valid_boards)].copy()

# -----------------------------------
# 3. 去掉明显不是研究里常见 IPO 的样本
#    这里只做“温和排除”
# -----------------------------------
exclude_names = [
    "招商南油",   # 重新上市常见例子
]

df = df[~df["name"].isin(exclude_names)].copy()

# -----------------------------------
# 4. 去重
# -----------------------------------
df = df.drop_duplicates(subset=["ts_code"]).copy()

# -----------------------------------
# 5. 日期处理
# -----------------------------------
df["list_date"] = pd.to_datetime(df["list_date"], errors="coerce")
df = df[df["list_date"].notna()].copy()

df = df[
    (df["list_date"] >= pd.Timestamp("2019-01-01")) &
    (df["list_date"] <= pd.Timestamp("2023-12-31"))
].copy()

df["list_year"] = df["list_date"].dt.year
df["list_date"] = df["list_date"].dt.strftime("%Y-%m-%d")

# -----------------------------------
# 6. 排序
# -----------------------------------
df = df.sort_values(by=["list_date", "ts_code"]).reset_index(drop=True)

# -----------------------------------
# 7. 保存
# -----------------------------------
output_file = "ipo_master_2019_2023_cleaned.xlsx"
df.to_excel(output_file, index=False)

print("清洗完成！")
print("清洗后样本条数：", len(df))
print("文件名：", output_file)
print(df.head(20))