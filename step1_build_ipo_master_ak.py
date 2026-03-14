import pandas as pd
import akshare as ak

print("开始获取上交所股票列表...")
sh_main = ak.stock_info_sh_name_code(symbol="主板A股")
sh_kcb = ak.stock_info_sh_name_code(symbol="科创板")

print("开始获取深交所股票列表...")
sz = ak.stock_info_sz_name_code(symbol="A股列表")

print("开始获取北交所股票列表...")
bj = ak.stock_info_bj_name_code()

print("开始获取上交所退市/暂停上市列表...")
sh_delist = ak.stock_info_sh_delist(symbol="全部")

print("开始获取深交所退市/暂停上市列表...")
sz_delist = ak.stock_info_sz_delist(symbol="终止上市公司")

# -----------------------------
# 1. 整理上交所主板
# -----------------------------
sh_main = sh_main.rename(columns={
    "证券代码": "stock_code",
    "证券简称": "name",
    "公司全称": "company_full_name",
    "上市日期": "list_date"
})
sh_main["exchange"] = "SH"
sh_main["board"] = "上交所主板"

# -----------------------------
# 2. 整理科创板
# -----------------------------
sh_kcb = sh_kcb.rename(columns={
    "证券代码": "stock_code",
    "证券简称": "name",
    "公司全称": "company_full_name",
    "上市日期": "list_date"
})
sh_kcb["exchange"] = "SH"
sh_kcb["board"] = "科创板"

# -----------------------------
# 3. 整理深交所
# -----------------------------
sz = sz.rename(columns={
    "A股代码": "stock_code",
    "A股简称": "name",
    "A股上市日期": "list_date"
})
sz["exchange"] = "SZ"

# 深交所板块直接用原字段
# 原字段名字叫“板块”
sz["board"] = sz["板块"]

# -----------------------------
# 4. 整理北交所
# -----------------------------
bj = bj.rename(columns={
    "证券代码": "stock_code",
    "证券简称": "name",
    "上市日期": "list_date"
})
bj["exchange"] = "BJ"
bj["board"] = "北交所"

# -----------------------------
# 5. 整理上交所退市样本
# -----------------------------
sh_delist = sh_delist.rename(columns={
    "公司代码": "stock_code",
    "公司简称": "name",
    "上市日期": "list_date"
})
sh_delist["exchange"] = "SH"

def judge_sh_board(code):
    code = str(code)
    if code.startswith("688"):
        return "科创板"
    elif code.startswith(("600", "601", "603", "605")):
        return "上交所主板"
    else:
        return None  # 过滤B股等

sh_delist["board"] = sh_delist["stock_code"].apply(judge_sh_board)

# -----------------------------
# 6. 整理深交所退市样本
# -----------------------------
sz_delist = sz_delist.rename(columns={
    "证券代码": "stock_code",
    "证券简称": "name",
    "上市日期": "list_date"
})
sz_delist["exchange"] = "SZ"

def judge_sz_board(code):
    code = str(code)
    if code.startswith("300"):
        return "创业板"
    elif code.startswith(("000", "001", "002", "003")):
        return "深交所主板"
    else:
        return None

sz_delist["board"] = sz_delist["stock_code"].apply(judge_sz_board)

# -----------------------------
# 7. 统一保留字段
# -----------------------------
def keep_cols(df):
    cols = ["stock_code", "name", "list_date", "exchange", "board"]
    for c in cols:
        if c not in df.columns:
            df[c] = None
    return df[cols].copy()

dfs = [
    keep_cols(sh_main),
    keep_cols(sh_kcb),
    keep_cols(sz),
    keep_cols(bj),
    keep_cols(sh_delist),
    keep_cols(sz_delist),
]

ipo_master = pd.concat(dfs, ignore_index=True)

# 去掉无效板块
ipo_master = ipo_master[ipo_master["board"].notna()].copy()

# 股票代码补成6位
ipo_master["stock_code"] = ipo_master["stock_code"].astype(str).str.zfill(6)

# 生成 ts_code
def make_ts_code(row):
    if row["exchange"] == "SH":
        return row["stock_code"] + ".SH"
    elif row["exchange"] == "SZ":
        return row["stock_code"] + ".SZ"
    elif row["exchange"] == "BJ":
        return row["stock_code"] + ".BJ"
    return None

ipo_master["ts_code"] = ipo_master.apply(make_ts_code, axis=1)

# 日期转为标准格式
ipo_master["list_date"] = pd.to_datetime(ipo_master["list_date"], errors="coerce")

# 只保留 2019-01-01 到 2023-12-31 上市的公司
ipo_master = ipo_master[
    (ipo_master["list_date"] >= pd.Timestamp("2019-01-01")) &
    (ipo_master["list_date"] <= pd.Timestamp("2023-12-31"))
].copy()

# 去重：同一股票代码保留一条
ipo_master = ipo_master.drop_duplicates(subset=["ts_code"]).copy()

# 排序
ipo_master = ipo_master.sort_values(by=["list_date", "ts_code"]).reset_index(drop=True)

# 增加年份列
ipo_master["list_year"] = ipo_master["list_date"].dt.year

# 把日期转回字符串，方便看
ipo_master["list_date"] = ipo_master["list_date"].dt.strftime("%Y-%m-%d")

# 调整列顺序
ipo_master = ipo_master[
    ["ts_code", "stock_code", "name", "exchange", "board", "list_date", "list_year"]
]

# 保存
output_file = "ipo_master_2019_2023.xlsx"
ipo_master.to_excel(output_file, index=False)

print("完成！")
print("文件名：", output_file)
print("样本条数：", len(ipo_master))
print(ipo_master.head(10))