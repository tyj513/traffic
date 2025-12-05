"""
測試資料處理流程
驗證三分類(死亡、受傷、未受傷)是否正確
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))
sys.path.append(os.path.join(os.path.dirname(__file__), 'config'))

import warnings
warnings.filterwarnings('ignore')

from data_preprocessing import DataPreprocessor
from config import *
import numpy as np

def main():
    print("=" * 80)
    print("  測試資料處理流程")
    print("=" * 80)
    
    # 初始化預處理器
    preprocessor = DataPreprocessor()
    
    # 載入和處理資料
    print("\n步驟 1: 載入資料...")
    df, feature_cols, target_col = preprocessor.prepare_data(
        CAUSE_INJURY_PATH,
        PARTY_PATH
    )
    
    # 檢查資料
    print(f"\n總資料筆數: {len(df)}")
    print(f"\n特徵欄位 ({len(feature_cols)} 個):")
    print(feature_cols)
    print(f"\n目標變數: {target_col}")
    
    # 檢查目標變數分布
    print("\n" + "=" * 80)
    print("  目標變數 (injury) 分布")
    print("=" * 80)
    
    injury_counts = df[target_col].value_counts().sort_index()
    print(f"\n類別分布:")
    for label, count in injury_counts.items():
        class_name = CLASS_NAMES[int(label)]
        percentage = count / len(df) * 100
        print(f"  {int(label)} ({class_name}): {count:,} 筆 ({percentage:.2f}%)")
    
    print(f"\n總計: {len(df):,} 筆")
    
    # 檢查數據不平衡程度
    print("\n" + "=" * 80)
    print("  數據不平衡分析")
    print("=" * 80)
    
    max_count = injury_counts.max()
    min_count = injury_counts.min()
    imbalance_ratio = max_count / min_count
    
    print(f"\n最多類別筆數: {max_count:,}")
    print(f"最少類別筆數: {min_count:,}")
    print(f"不平衡比例: {imbalance_ratio:.2f}:1")
    
    if imbalance_ratio > 10:
        print("\n⚠️  嚴重數據不平衡!需要進行重採樣處理")
        print("   建議使用:")
        print("   - SMOTE 過採樣: 增加少數類別樣本")
        print("   - Cluster Centroid 欠採樣: 減少多數類別樣本")
    
    # 顯示前幾筆資料
    print("\n" + "=" * 80)
    print("  前 5 筆資料範例")
    print("=" * 80)
    print(df[feature_cols + [target_col]].head())
    
    # 檢查是否有缺失值
    print("\n" + "=" * 80)
    print("  缺失值檢查")
    print("=" * 80)
    missing = df[feature_cols + [target_col]].isnull().sum()
    if missing.sum() == 0:
        print("\n✓ 沒有缺失值")
    else:
        print("\n有缺失值的欄位:")
        for col, count in missing[missing > 0].items():
            print(f"  {col}: {count} 筆")
    
    print("\n" + "=" * 80)
    print("  測試完成!")
    print("=" * 80)
    print("\n資料已準備就緒,可以進行模型訓練")
    print("執行 'python main.py' 開始完整的實驗流程\n")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n錯誤: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
