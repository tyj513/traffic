"""
系統配置
定義所有常用參數和設定
"""

import os

# 專案路徑
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = r'C:\Users\USCC\Desktop\論文\dataset_csv_standardized'
MODEL_DIR = os.path.join(BASE_DIR, 'models')
RESULTS_DIR = os.path.join(BASE_DIR, 'results')

# 資料路徑
CAUSE_INJURY_PATH = os.path.join(DATA_DIR, '臺南市道路交通事故原因傷亡統計')
PARTY_PATH = os.path.join(DATA_DIR, '臺南市道路交通事故當事者區分統計')

# 資料預處理參數
DATA_CONFIG = {
    'test_size': 0.25,  # 測試集比例（75% 訓練，25% 測試）
    'random_state': 42,  # 隨機種子
}

# 重新採樣參數
RESAMPLING_CONFIG = {
    'smote': {
        'sampling_strategy': 'auto',  # 自動平衡採樣比例
        'k_neighbors': 5,
    },
    'cluster_centroids': {
        'sampling_strategy': 'auto',  # 自動平衡採樣比例
    }
}

# 隨機森林參數
RANDOM_FOREST_CONFIG = {
    'n_estimators': 100,  # 決策樹數量
    'max_depth': None,  # 樹的最大深度（None 表示不限制）
    'min_samples_split': 2,  # 分割內部節點所需的最小樣本數
    'min_samples_leaf': 1,  # 葉節點所需的最小樣本數
    'random_state': 42,
}

# CatBoost 參數
CATBOOST_CONFIG = {
    'iterations': 1000,  # 迭代次數
    'learning_rate': 0.03,  # 學習率
    'depth': 6,  # 樹的深度
    'random_state': 42,
    'verbose': 100,  # 每 100 次迭代顯示一次進度
}

# 交叉驗證參數
CV_CONFIG = {
    'n_splits': 10,  # 10-fold 交叉驗證
    'shuffle': True,
    'random_state': 42,
}

# 特徵名稱
FEATURE_NAMES = [
    'month',      # 月份
    'time',       # 時段
    'weather',    # 天氣
    'speed',      # 速限
    'road_type',  # 道路類型
    'sign',       # 號誌種類
    'location',   # 地點（市區/非市區）
    'reason',     # 肇因
    'gender',     # 性別
    'age',        # 年齡
    'vehicle',    # 車種
]

# 目標變數名稱
TARGET_NAME = 'injury'

# 類別名稱 (根據論文: 死亡=1, 受傷=2, 未受傷=3)
CLASS_NAMES = ['死亡', '受傷', '未受傷']

# 視覺化參數
PLOT_CONFIG = {
    'figsize_confusion_matrix': (10, 8),
    'figsize_feature_importance': (12, 8),
    'figsize_comparison': (14, 10),
    'dpi': 300,
    'style': 'seaborn-v0_8-darkgrid',
}

# 實驗設定
EXPERIMENT_CONFIG = {
    'run_oversampling': True,   # 是否執行過採樣實驗
    'run_undersampling': True,  # 是否執行欠採樣實驗
    'run_cross_validation': True,  # 是否執行交叉驗證
    'save_models': True,  # 是否保存訓練好的模型
    'save_results': True,  # 是否保存結果
}

# 確保目錄存在
os.makedirs(MODEL_DIR, exist_ok=True)
os.makedirs(RESULTS_DIR, exist_ok=True)
os.makedirs(os.path.join(RESULTS_DIR, 'oversampling'), exist_ok=True)
os.makedirs(os.path.join(RESULTS_DIR, 'undersampling'), exist_ok=True)

