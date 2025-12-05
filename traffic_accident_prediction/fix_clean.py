import pandas as pd

# Read the file
with open('src/data_preprocessing.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Find the method
start = content.find('    def clean_data(self, df: pd.DataFrame) -> pd.DataFrame:')
end = content.find('\n    def ', start + 1)

print(f'Found method at position {start} to {end}')

# New method
new_method = '''    def clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        清洗資料，移除遺漏或錯誤的樣本

        Args:
            df: 原始資料框

        Returns:
            清洗後的資料框
        """
        print("正在清洗資料...")

        initial_count = len(df)
        
        # 先轉換數值欄位型別
        if '年齡' in df.columns:
            df['年齡'] = pd.to_numeric(df['年齡'], errors='coerce')
        
        if '速限' in df.columns:
            df['速限'] = pd.to_numeric(df['速限'], errors='coerce')

        # 只移除關鍵欄位的遺漏值
        required_columns = ['受傷程度名稱名稱', '年齡', '性別', '車種大類']
        existing_required = [col for col in required_columns if col in df.columns]
        df_cleaned = df.dropna(subset=existing_required)

        # 移除年齡異常值（例如：小於0或大於120）
        if '年齡' in df_cleaned.columns:
            df_cleaned = df_cleaned[(df_cleaned['年齡'] >= 0) & (df_cleaned['年齡'] <= 120)]

        # 移除速限異常值
        if '速限' in df_cleaned.columns:
            df_cleaned = df_cleaned[(df_cleaned['速限'] >= 0) & (df_cleaned['速限'] <= 120)]

        final_count = len(df_cleaned)
        print(f"清洗前: {initial_count} 筆，清洗後: {final_count} 筆，移除: {initial_count - final_count} 筆")

        return df_cleaned
'''

# Replace
new_content = content[:start] + new_method + content[end:]

# Write back
with open('src/data_preprocessing.py', 'w', encoding='utf-8') as f:
    f.write(new_content)

print(' clean_data method updated successfully!')
