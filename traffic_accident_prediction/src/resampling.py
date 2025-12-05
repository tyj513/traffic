"""
資料重採樣模組
實作 SMOTE 過採樣和 Cluster Centroid 欠採樣方法
"""

import os
# 修復 threadpoolctl 問題
os.environ['OMP_NUM_THREADS'] = '1'
os.environ['MKL_NUM_THREADS'] = '1'

import numpy as np
import pandas as pd
from typing import Tuple
from imblearn.over_sampling import SMOTE
from imblearn.under_sampling import ClusterCentroids
from sklearn.model_selection import train_test_split
from sklearn.cluster import KMeans


class DataResampler:
    """資料重採樣類別"""
    
    def __init__(self, random_state: int = 42):
        """
        初始化重採樣器
        
        Args:
            random_state: 隨機種子
        """
        self.random_state = random_state
        self.smote = None
        self.cluster_centroids = None
        
    def apply_smote(self, X: np.ndarray, y: np.ndarray, 
                   sampling_strategy: str = 'auto') -> Tuple[np.ndarray, np.ndarray]:
        """
        應用 SMOTE 過採樣
        
        SMOTE (Synthetic Minority Over-sampling Technique) 是一種過採樣技術，
        通過在少數類樣本之間進行插值來合成新樣本。
        
        Args:
            X: 特徵矩陣
            y: 目標變數
            sampling_strategy: 採樣策略，'auto' 表示自動平衡所有類別
            
        Returns:
            (重採樣後的特徵矩陣, 重採樣後的目標變數)
        """
        print("\n正在應用 SMOTE 過採樣...")
        print(f"原始資料分布: {np.bincount(y.astype(int))}")
        
        self.smote = SMOTE(
            sampling_strategy=sampling_strategy,
            random_state=self.random_state,
            k_neighbors=5
        )
        
        X_resampled, y_resampled = self.smote.fit_resample(X, y)
        
        print(f"SMOTE 後資料分布: {np.bincount(y_resampled.astype(int))}")
        print(f"原始樣本數: {len(y)}, 重採樣後樣本數: {len(y_resampled)}")
        
        return X_resampled, y_resampled
    
    def apply_cluster_centroids(self, X: np.ndarray, y: np.ndarray,
                               sampling_strategy: str = 'auto') -> Tuple[np.ndarray, np.ndarray]:
        """
        應用 Cluster Centroid 欠採樣
        
        Cluster Centroid 是一種欠採樣技術，通過聚類分析找到多數類的中心點，
        並用這些中心點替代原始樣本，從而減少多數類的樣本數量。
        
        Args:
            X: 特徵矩陣
            y: 目標變數
            sampling_strategy: 採樣策略，'auto' 表示自動平衡所有類別
            
        Returns:
            (重採樣後的特徵矩陣, 重採樣後的目標變數)
        """
        print("\n正在應用 Cluster Centroid 欠採樣...")
        print(f"原始資料分布: {np.bincount(y.astype(int))}")
        
        # 使用自定義 KMeans 估計器避免 threadpoolctl 錯誤
        kmeans_estimator = KMeans(n_init=10, random_state=self.random_state)
        
        self.cluster_centroids = ClusterCentroids(
            estimator=kmeans_estimator,
            sampling_strategy=sampling_strategy,
            random_state=self.random_state
        )
        
        X_resampled, y_resampled = self.cluster_centroids.fit_resample(X, y)
        
        print(f"Cluster Centroid 後資料分布: {np.bincount(y_resampled.astype(int))}")
        print(f"原始樣本數: {len(y)}, 重採樣後樣本數: {len(y_resampled)}")
        
        return X_resampled, y_resampled
    
    def split_data(self, X: np.ndarray, y: np.ndarray, 
                  test_size: float = 0.25) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """
        切分訓練集和測試集
        
        Args:
            X: 特徵矩陣
            y: 目標變數
            test_size: 測試集比例（預設 0.25，即 75% 訓練、25% 測試）
            
        Returns:
            (X_train, X_test, y_train, y_test)
        """
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, 
            test_size=test_size,
            random_state=self.random_state,
            stratify=y  # 保持各類別比例
        )
        
        print(f"\n資料切分完成:")
        print(f"訓練集: {len(y_train)} 筆 ({len(y_train)/(len(y_train)+len(y_test))*100:.1f}%)")
        print(f"測試集: {len(y_test)} 筆 ({len(y_test)/(len(y_train)+len(y_test))*100:.1f}%)")
        print(f"訓練集分布: {np.bincount(y_train.astype(int))}")
        print(f"測試集分布: {np.bincount(y_test.astype(int))}")
        
        return X_train, X_test, y_train, y_test
    
    def prepare_oversampled_data(self, df: pd.DataFrame, feature_cols: list, 
                                target_col: str, test_size: float = 0.25) -> dict:
        """
        準備過採樣資料
        
        Args:
            df: 原始資料框
            feature_cols: 特徵欄位列表
            target_col: 目標欄位名稱
            test_size: 測試集比例
            
        Returns:
            包含訓練集和測試集的字典
        """
        print("\n=== 準備過採樣資料 ===")
        
        X = df[feature_cols].values
        y = df[target_col].values
        
        # 先切分資料（在原始資料上切分）
        X_train, X_test, y_train, y_test = self.split_data(X, y, test_size)
        
        # 只對訓練集進行過採樣
        X_train_resampled, y_train_resampled = self.apply_smote(X_train, y_train)
        
        return {
            'X_train': X_train_resampled,
            'X_test': X_test,
            'y_train': y_train_resampled,
            'y_test': y_test,
            'method': 'oversampling',
            'feature_names': feature_cols
        }
    
    def prepare_undersampled_data(self, df: pd.DataFrame, feature_cols: list,
                                 target_col: str, test_size: float = 0.25) -> dict:
        """
        準備欠採樣資料
        
        Args:
            df: 原始資料框
            feature_cols: 特徵欄位列表
            target_col: 目標欄位名稱
            test_size: 測試集比例
            
        Returns:
            包含訓練集和測試集的字典
        """
        print("\n=== 準備欠採樣資料 ===")
        
        X = df[feature_cols].values
        y = df[target_col].values
        
        # 先切分資料（在原始資料上切分）
        X_train, X_test, y_train, y_test = self.split_data(X, y, test_size)
        
        # 只對訓練集進行欠採樣
        X_train_resampled, y_train_resampled = self.apply_cluster_centroids(X_train, y_train)
        
        return {
            'X_train': X_train_resampled,
            'X_test': X_test,
            'y_train': y_train_resampled,
            'y_test': y_test,
            'method': 'undersampling',
            'feature_names': feature_cols
        }
    
    def get_resampling_statistics(self, original_y: np.ndarray, 
                                 resampled_y: np.ndarray) -> dict:
        """
        獲取重採樣統計資訊
        
        Args:
            original_y: 原始目標變數
            resampled_y: 重採樣後目標變數
            
        Returns:
            統計資訊字典
        """
        original_counts = np.bincount(original_y.astype(int))
        resampled_counts = np.bincount(resampled_y.astype(int))
        
        stats = {
            'original_distribution': {i: int(count) for i, count in enumerate(original_counts)},
            'resampled_distribution': {i: int(count) for i, count in enumerate(resampled_counts)},
            'original_total': len(original_y),
            'resampled_total': len(resampled_y),
            'change_ratio': len(resampled_y) / len(original_y)
        }
        
        return stats


class HybridResampler(DataResampler):
    """混合重採樣器（結合過採樣和欠採樣）"""
    
    def __init__(self, random_state: int = 42):
        """
        初始化混合重採樣器
        
        Args:
            random_state: 隨機種子
        """
        super().__init__(random_state)
        
    def apply_hybrid_sampling(self, X: np.ndarray, y: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """
        應用混合採樣（先過採樣少數類，再欠採樣多數類）
        
        Args:
            X: 特徵矩陣
            y: 目標變數
            
        Returns:
            (重採樣後的特徵矩陣, 重採樣後的目標變數)
        """
        print("\n正在應用混合重採樣...")
        print(f"原始資料分布: {np.bincount(y.astype(int))}")
        
        # 先進行 SMOTE 過採樣
        X_over, y_over = self.apply_smote(X, y)
        
        # 再進行 Cluster Centroid 欠採樣
        X_final, y_final = self.apply_cluster_centroids(X_over, y_over)
        
        print(f"混合採樣後資料分布: {np.bincount(y_final.astype(int))}")
        
        return X_final, y_final


if __name__ == "__main__":
    # 測試重採樣模組
    from data_preprocessing import DataPreprocessor
    
    # 載入並預處理資料
    preprocessor = DataPreprocessor()
    cause_injury_path = "c:/Users/USCC/Desktop/論文/dataset_standardized/臺南市道路交通事故原因傷亡統計"
    party_path = "c:/Users/USCC/Desktop/論文/dataset_standardized/臺南市道路交通事故當事者區分統計"
    
    df, features, target = preprocessor.prepare_data(cause_injury_path, party_path)
    
    # 測試重採樣
    resampler = DataResampler(random_state=42)
    
    # 測試過採樣
    over_data = resampler.prepare_oversampled_data(df, features, target)
    print(f"\n過採樣結果:")
    print(f"訓練集形狀: {over_data['X_train'].shape}")
    print(f"測試集形狀: {over_data['X_test'].shape}")
    
    # 測試欠採樣
    under_data = resampler.prepare_undersampled_data(df, features, target)
    print(f"\n欠採樣結果:")
    print(f"訓練集形狀: {under_data['X_train'].shape}")
    print(f"測試集形狀: {under_data['X_test'].shape}")

