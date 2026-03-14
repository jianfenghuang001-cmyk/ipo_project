import pandas as pd
import akshare as ak
import time

# 先测试前 30 家，成功后再跑全部
TEST_N = 30

print("开始读取清洗后的样本表...")
df = pd.read_excel(
    "ipo_master_2019_2023_cleaned.xlsx",
    dtype={"stock_code": str, "ts_code": str}
)

print("原始条数：", len(df))

# 修复股票代码前导 0 丢失的问题
df["stock_code"] = (
    df["stock_code"]
    .astype(str)
    .str.replace(".0", "", regex=False)
    .str.zfill(6)
)

# 先只取前 30 家测试
df_test = df.head(TEST_N).copy()

print("本次测试条数：", len(df_test))
print(df_test[["ts_code", "stock_code", "name", "list_date"]].head())

results = []

for i, row in df_test.iterrows():
    stock_code = row["stock_code"]
    name = row["name"]

    print(f"[{len(results)+1}/{len(df_test)}] 正在查询：{stock_code} {name}")

    try:
        temp_df = ak.stock_ipo_summary_cninfo(symbol=stock_code)

        if temp_df is not None and not temp_df.empty:
            temp_row = temp_df.iloc[0]

            result = {
                "stock_code": stock_code,
                "has_ipo_summary": 1,
                "招股公告日期": temp_row.get("招股公告日期"),
                "中签率公告日": temp_row.get("中签率公告日"),
                "上网发行日期": temp_row.get("上网发行日期"),
                "上市日期_巨潮": temp_row.get("上市日期"),
                "发行价格": temp_row.get("发行价格"),
                "总发行数量_万股": temp_row.get("总发行数量"),
                "募集资金净额_万元": temp_row.get("募集资金净额"),
                "主承销商": temp_row.get("主承销商"),
                "error_msg": ""
            }
        else:
            result = {
                "stock_code": stock_code,
                "has_ipo_summary": 0,
                "招股公告日期": None,
                "中签率公告日": None,
                "上网发行日期": None,
                "上市日期_巨潮": None,
                "发行价格": None,
                "总发行数量_万股": None,
                "募集资金净额_万元": None,
                "主承销商": None,
                "error_msg": "返回为空"
            }

    except Exception as e:
        result = {
            "stock_code": stock_code,
            "has_ipo_summary": 0,
            "招股公告日期": None,
            "中签率公告日": None,
            "上网发行日期": None,
            "上市日期_巨潮": None,
            "发行价格": None,
            "总发行数量_万股": None,
            "募集资金净额_万元": None,
            "主承销商": None,
            "error_msg": str(e)
        }

    results.append(result)

    # 稍微停一下，避免请求太快
    time.sleep(0.3)

result_df = pd.DataFrame(results)

# 合并回原表
final_df = df_test.merge(result_df, on="stock_code", how="left")

# 日期字段转成更容易看的格式
date_cols = ["招股公告日期", "中签率公告日", "上网发行日期", "上市日期_巨潮"]
for col in date_cols:
    if col in final_df.columns:
        final_df[col] = pd.to_datetime(final_df[col], errors="coerce").dt.strftime("%Y-%m-%d")

# 保存测试结果
output_file = "ipo_master_test_with_cninfo.xlsx"
final_df.to_excel(output_file, index=False)

print("测试完成！")
print("输出文件：", output_file)
print("成功匹配到 IPO 相关信息的条数：", final_df["has_ipo_summary"].fillna(0).sum())
print(final_df.head(10))