import pandas as pd

print("正在读取数据，这可能需要1-2分钟...")

# 读取主数据（路径根据你的实际情况调整）
df = pd.read_csv('WDICSV.csv')   # 如果文件不在同一文件夹，请修改路径

# 我们选择的4个关键指标
indicators = [
    'NY.GDP.PCAP.CD',   # GDP per capita (current US$)
    'SP.DYN.LE00.IN',   # Life expectancy at birth
    'EN.ATM.CO2E.PC',   # CO2 emissions (metric tons per capita)
    'SP.POP.TOTL'       # Population, total
]

df_selected = df[df['Indicator Code'].isin(indicators)].copy()

# 读取国家元数据
countries = pd.read_csv('WDICountry.csv')
# 统一列名，避免 CSV 文件中的空格版本和脚本内部名称不一致
countries = countries.rename(columns={
    'Income Group': 'IncomeGroup',
    'Table Name': 'TableName'
})
countries = countries[['Country Code', 'Region', 'IncomeGroup']]

# 合并国家信息
df_merged = df_selected.merge(countries, left_on='Country Code', right_on='Country Code', how='left')

# 转成长格式再转宽格式（适合可视化）
years = [col for col in df_merged.columns if col.isdigit() and 1960 <= int(col) <= 2023]

id_vars = ['Country Name', 'Country Code', 'Indicator Name', 'Indicator Code', 'Region', 'IncomeGroup']
df_long = pd.melt(df_merged, id_vars=id_vars, value_vars=years, var_name='Year', value_name='Value')

# 转成宽格式（每个指标一列）
df_wide = df_long.pivot_table(
    index=['Country Name', 'Country Code', 'Year', 'Region', 'IncomeGroup'],
    columns='Indicator Code',
    values='Value'
).reset_index()

# 重命名列（更易读）
df_wide.rename(columns={
    'NY.GDP.PCAP.CD': 'gdp_per_capita',
    'SP.DYN.LE00.IN': 'life_expectancy',
    'EN.ATM.CO2E.PC': 'co2_per_capita',
    'SP.POP.TOTL': 'population'
}, inplace=True)

df_wide['Year'] = df_wide['Year'].astype(int)

# 只保留有完整信息的行（可选：减少数据量）
df_wide = df_wide.dropna(subset=['gdp_per_capita', 'life_expectancy'])

# 保存清洗后的数据
df_wide.to_csv('data/wdi_clean.csv', index=False)

print("数据清洗完成！")
print(f"总行数: {len(df_wide)}")
print(f"年份范围: {df_wide['Year'].min()} - {df_wide['Year'].max()}")
print("\n前5行预览：")
print(df_wide.head())