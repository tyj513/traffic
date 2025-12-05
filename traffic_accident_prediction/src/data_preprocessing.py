"""
資料預處理模組
處理臺南市交通事故資料，包括資料讀取、合併、清洗和變數定義
"""

import pandas as pd
import numpy as np
import json
import os
from typing import Tuple, Dict, List


class DataPreprocessor:
    """交通事故資料預處理類別"""
    
    def __init__(self):
        """初始化預處理器"""
        self.raw_data = None
        self.processed_data = None
        
        # 變數映射定義（根據論文表2）
        self.variable_mapping = {
            'weather': {'晴': 1, '陰': 2, '雨': 3, '雪': 3, '霧': 2},
            'road_type': {'交叉路口': 1, '路段': 2, '其他': 3, '交岔路': 1},
            'sign': {
                '無號誌': 1,
                '行車管制號誌': 2,
                '行車管制號誌(附設行人專用號誌)': 3,
                '閃光號誌': 4
            },
            'gender': {'男': 1, '女': 2},
            'vehicle': {
                '小客車': 1, '小貨車': 1, '小客貨車': 1,
                '機車': 2, '普通重型': 2, '輕型': 2, '普通輕型': 2,
                '行人': 3,
                '大客車': 4, '大貨車': 4, '連結車': 4, '曳引車': 4, '特種車': 4
            },
            # 三分類 (根據論文): 1=死亡, 2=受傷, 3=未受傷
            'injury': {
                '死亡': 1,
                '24小時內死亡': 1,
                '2-30日內死亡': 1,
                '30日後死亡': 1,
                '受傷': 2,
                '輕傷': 2,
                '重傷': 2,  # 重傷歸為受傷類
                '未受傷': 3,
                '無人傷亡': 3,
                '不明': 3,
                '': 3  # 空白視為未受傷
            }
        }
        
        # 肇因分類映射（整合為10大類）
        self.reason_mapping = {
            '超速': 1,
            '闖紅燈': 2,
            '跟車過近': 3,
            '車道錯誤': 4,
            '未禮讓': 5,
            '其他駕駛相關': 6,
            '機件故障': 7,
            '行人或乘客過失': 8,
            '交通管制缺陷': 9,
            '其他': 10
        }
        
    def load_data(self, cause_injury_path: str, party_path: str) -> pd.DataFrame:
        """
        載入原因傷亡統計和當事者區分統計資料
        
        Args:
            cause_injury_path: 原因傷亡統計資料路徑
            party_path: 當事者區分統計資料路徑
            
        Returns:
            合併後的資料框
        """
        print("正在載入資料...")
        
        # 載入原因傷亡統計（以事件為單位）
        cause_injury_files = []
        for file in os.listdir(cause_injury_path):
            if file.endswith('.csv'):
                file_path = os.path.join(cause_injury_path, file)
                df = pd.read_csv(file_path, encoding='utf-8-sig')
                cause_injury_files.append(df)
        
        df_cause = pd.concat(cause_injury_files, ignore_index=True)
        
        # 載入當事者區分統計（以當事人為單位）
        party_files = []
        for file in os.listdir(party_path):
            if file.endswith('.csv'):
                file_path = os.path.join(party_path, file)
                df = pd.read_csv(file_path, encoding='utf-8-sig')
                party_files.append(df)
        
        df_party = pd.concat(party_files, ignore_index=True)
        
        print(f"原因傷亡統計資料: {len(df_cause)} 筆")
        print(f"當事者區分統計資料: {len(df_party)} 筆")
        
        # 根據案件編號合併兩個資料集
        self.raw_data = self._merge_datasets(df_cause, df_party)
        
        print(f"合併後資料: {len(self.raw_data)} 筆")
        
        return self.raw_data
    
    def _merge_datasets(self, df_cause: pd.DataFrame, df_party: pd.DataFrame) -> pd.DataFrame:
        """
        合併原因傷亡統計和當事者區分統計資料
        
        Args:
            df_cause: 原因傷亡統計資料框
            df_party: 當事者區分統計資料框
            
        Returns:
            合併後的資料框
        """
        # 根據案件編號進行合併
        # 注意：這裡需要根據實際資料欄位名稱調整
        merged_df = pd.merge(
            df_party,
            df_cause,
            on='案件編號',
            how='left'
        )
        
        return merged_df
    
    def clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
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
        required_columns = ['受傷程度', '年齡', '性別', '車種大類']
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

    def encode_variables(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        編碼變數，將類別變數轉換為數值
        
        Args:
            df: 資料框
            
        Returns:
            編碼後的資料框
        """
        print("正在編碼變數...")
        
        df_encoded = df.copy()
        
        # 提取月份
        if '發生日期' in df_encoded.columns:
            # 日期格式為 YYYYMMDD,先轉換為字串並清除非數字字元
            df_encoded['發生日期'] = df_encoded['發生日期'].astype(str).str.replace('.', '', regex=False).str.replace('-', '', regex=False)
            # 確保長度至少為6位數
            df_encoded['month'] = df_encoded['發生日期'].str[4:6].apply(lambda x: int(x) if x.isdigit() and len(x) == 2 else 1)
        
        # 提取小時
        if '發生時間' in df_encoded.columns:
            # 時間格式為 HHMMSS,先轉換為字串並清除非數字字元
            df_encoded['發生時間'] = df_encoded['發生時間'].astype(str).str.replace('.', '', regex=False).str.replace(':', '', regex=False)
            # 提取小時部分,處理空值和無效值
            def extract_hour(time_str):
                try:
                    # 移除空白和非數字字元
                    time_str = str(time_str).strip()
                    # 如果是空字串或長度不足,返回預設值12(中午)
                    if not time_str or len(time_str) < 2:
                        return 12
                    # 提取前兩位作為小時
                    hour_str = time_str[0:2]
                    # 檢查是否為數字
                    if hour_str.isdigit():
                        hour = int(hour_str)
                        # 確保小時在0-23範圍內
                        if 0 <= hour <= 23:
                            return hour
                    return 12
                except:
                    return 12
            
            df_encoded['time'] = df_encoded['發生時間'].apply(extract_hour)
        
        # 編碼天氣
        if '天候' in df_encoded.columns:
            df_encoded['weather'] = df_encoded['天候'].map(self.variable_mapping['weather'])
            # 處理未映射的值
            df_encoded['weather'] = df_encoded['weather'].fillna(1)  # 預設為晴天
        
        # 編碼道路類型
        if '事故位置' in df_encoded.columns:
            df_encoded['road_type'] = df_encoded['事故位置'].map(self.variable_mapping['road_type'])
            # 處理未映射的值
            df_encoded['road_type'] = df_encoded['road_type'].fillna(3)  # 預設為其他
        
        # 編碼號誌類型
        if '號誌種類' in df_encoded.columns:
            df_encoded['sign'] = df_encoded['號誌種類'].map(self.variable_mapping['sign'])
            # 處理未映射的值
            df_encoded['sign'] = df_encoded['sign'].fillna(1)  # 預設為無號誌
        
        # 編碼性別
        if '性別' in df_encoded.columns:
            df_encoded['gender'] = df_encoded['性別'].map(self.variable_mapping['gender'])
            # 處理未映射的值
            df_encoded['gender'] = df_encoded['gender'].fillna(1)  # 預設為男
        
        # 編碼車種
        if '車種大類' in df_encoded.columns:
            df_encoded['vehicle'] = df_encoded['車種大類'].map(self.variable_mapping['vehicle'])
            # 處理未映射的值
            df_encoded['vehicle'] = df_encoded['vehicle'].fillna(4)  # 預設為其他
        
        # 編碼受傷程度（目標變數）
        # 三分類: 1=死亡, 2=受傷, 3=未受傷
        if '受傷程度' in df_encoded.columns:
            # 使用個人受傷程度進行分類
            df_encoded['injury'] = df_encoded['受傷程度'].map(self.variable_mapping['injury'])
            # 處理未映射的值,預設為未受傷
            df_encoded['injury'] = df_encoded['injury'].fillna(3)
        elif '24小時死亡人數' in df_encoded.columns and '受傷人數' in df_encoded.columns:
            # 備用方案：使用死亡人數和受傷人數來定義
            df_encoded['24小時死亡人數'] = pd.to_numeric(df_encoded['24小時死亡人數'], errors='coerce').fillna(0)
            df_encoded['2-30日死亡人數'] = pd.to_numeric(df_encoded.get('2-30日死亡人數', 0), errors='coerce').fillna(0)
            df_encoded['受傷人數'] = pd.to_numeric(df_encoded['受傷人數'], errors='coerce').fillna(0)
            
            # 計算總死亡人數
            total_deaths = df_encoded['24小時死亡人數'] + df_encoded['2-30日死亡人數']
            
            # 定義目標變數
            df_encoded['injury'] = 3  # 預設為未受傷
            df_encoded.loc[df_encoded['受傷人數'] > 0, 'injury'] = 2  # 有人受傷
            df_encoded.loc[total_deaths > 0, 'injury'] = 1  # 有人死亡
        else:
            raise ValueError("無法找到傷亡程度相關欄位")
        
        # 將標籤轉換為0-based (機器學習模型需要)
        # 1(死亡)→0, 2(受傷)→1, 3(未受傷)→2
        df_encoded['injury'] = df_encoded['injury'] - 1
        
        # 編碼地點（都市vs鄉村，人口數大於25000為都市）
        if '發生地點' in df_encoded.columns:
            # 提取鄉鎮市區名稱（簡化處理）
            urban_areas = ['中西區', '東區', '南區', '北區', '安平區', '安南區', '永康區', '歸仁區', '新化區', '新營區']
            # 從地址中提取區域
            def extract_location(addr):
                if pd.isna(addr):
                    return 2
                for area in urban_areas:
                    if area in str(addr):
                        return 1
                return 2
            df_encoded['location'] = df_encoded['發生地點'].apply(extract_location)
        else:
            df_encoded['location'] = 1  # 預設為都市
        
        # 重新命名速限欄位
        if '速限' in df_encoded.columns:
            df_encoded['speed'] = pd.to_numeric(df_encoded['速限'], errors='coerce').fillna(50)
        else:
            df_encoded['speed'] = 50  # 預設速限
        
        # 重新命名年齡欄位
        if '年齡' in df_encoded.columns:
            df_encoded['age'] = pd.to_numeric(df_encoded['年齡'], errors='coerce').fillna(30)
        else:
            df_encoded['age'] = 30  # 預設年齡
        
        # 編碼肇因
        if '肇因' in df_encoded.columns:
            df_encoded['reason'] = self._categorize_reason(df_encoded['肇因'])
        else:
            df_encoded['reason'] = 10  # 預設為其他
        
        return df_encoded
    
    def _categorize_reason(self, reasons: pd.Series) -> pd.Series:
        """
        將肇因分類為10大類
        
        Args:
            reasons: 肇因系列
            
        Returns:
            分類後的肇因系列
        """
        def categorize(reason):
            if pd.isna(reason):
                return 10  # 其他
            
            reason_str = str(reason).lower()
            
            if '超速' in reason_str:
                return 1
            elif '闖紅燈' in reason_str or '紅燈' in reason_str:
                return 2
            elif '跟車' in reason_str or '距離' in reason_str:
                return 3
            elif '車道' in reason_str or '變換' in reason_str:
                return 4
            elif '禮讓' in reason_str or '讓' in reason_str:
                return 5
            elif '駕駛' in reason_str or '操作' in reason_str or '疲勞' in reason_str:
                return 6
            elif '機件' in reason_str or '故障' in reason_str:
                return 7
            elif '行人' in reason_str or '乘客' in reason_str:
                return 8
            elif '號誌' in reason_str or '標誌' in reason_str or '設施' in reason_str:
                return 9
            else:
                return 10
        
        return reasons.apply(categorize)
    
    def get_feature_columns(self) -> List[str]:
        """
        獲取特徵欄位列表
        
        Returns:
            特徵欄位列表
        """
        return ['month', 'time', 'weather', 'speed', 'road_type', 'sign', 
                'location', 'reason', 'gender', 'age', 'vehicle']
    
    def prepare_data(self, cause_injury_path: str, party_path: str) -> Tuple[pd.DataFrame, List[str], str]:
        """
        完整的資料準備流程
        
        Args:
            cause_injury_path: 原因傷亡統計資料路徑
            party_path: 當事者區分統計資料路徑
            
        Returns:
            (處理後的資料框, 特徵欄位列表, 目標欄位名稱)
        """
        # 載入資料
        df = self.load_data(cause_injury_path, party_path)
        
        # 清洗資料
        df = self.clean_data(df)
        
        # 編碼變數
        df = self.encode_variables(df)
        
        # 選擇需要的欄位
        feature_cols = self.get_feature_columns()
        target_col = 'injury'
        
        # 確保所有需要的欄位都存在
        available_cols = [col for col in feature_cols if col in df.columns]
        
        if target_col not in df.columns:
            raise ValueError(f"目標欄位 '{target_col}' 不存在於資料中")
        
        # 只保留特徵欄位和目標欄位
        df_final = df[available_cols + [target_col]].copy()
        
        # 移除仍有缺失值的列
        df_final = df_final.dropna()
        
        self.processed_data = df_final
        
        print(f"\n資料準備完成！")
        print(f"最終資料筆數: {len(df_final)}")
        print(f"特徵數量: {len(available_cols)}")
        print(f"目標變數分布:")
        print(df_final[target_col].value_counts().sort_index())
        
        return df_final, available_cols, target_col
    
    def get_data_statistics(self, df: pd.DataFrame, target_col: str) -> Dict:
        """
        獲取資料統計資訊
        
        Args:
            df: 資料框
            target_col: 目標欄位名稱
            
        Returns:
            統計資訊字典
        """
        stats = {
            'total_samples': len(df),
            'class_distribution': df[target_col].value_counts().to_dict(),
            'class_ratio': df[target_col].value_counts(normalize=True).to_dict(),
            'feature_count': len(df.columns) - 1
        }
        
        return stats


if __name__ == "__main__":
    # 測試資料預處理模組
    preprocessor = DataPreprocessor()
    
    # 設定資料路徑
    cause_injury_path = "c:/Users/USCC/Desktop/論文/dataset_standardized/臺南市道路交通事故原因傷亡統計"
    party_path = "c:/Users/USCC/Desktop/論文/dataset_standardized/臺南市道路交通事故當事者區分統計"
    
    # 準備資料
    df, features, target = preprocessor.prepare_data(cause_injury_path, party_path)
    
    # 顯示統計資訊
    stats = preprocessor.get_data_statistics(df, target)
    print(f"\n資料統計:")
    for key, value in stats.items():
        print(f"{key}: {value}")


