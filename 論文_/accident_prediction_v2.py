"""
交通事故嚴重性預測系統 v2.0 - 改進版
- 處理不同年份的欄位名稱差異
- 最大化使用所有可用資訊
- 新增更多特徵變數
"""

import pandas as pd
import numpy as np
import json
import os
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# 數據處理
from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score, precision_score, recall_score, f1_score

# 不平衡數據處理
from imblearn.over_sampling import SMOTE
from imblearn.under_sampling import RandomUnderSampler

# 機器學習模型
from sklearn.ensemble import RandomForestClassifier
try:
    from catboost import CatBoostClassifier
    CATBOOST_AVAILABLE = True
except ImportError:
    CATBOOST_AVAILABLE = False
    print("警告: CatBoost 未安裝，將只使用 Random Forest")

# 視覺化
import matplotlib.pyplot as plt
import seaborn as sns
plt.rcParams['font.sans-serif'] = ['Microsoft JhengHei']
plt.rcParams['axes.unicode_minus'] = False


class ImprovedAccidentPredictor:
    """改進版交通事故嚴重性預測器"""
    
    # 定義欄位名稱映射 (處理不同年份的差異)
    COLUMN_MAPPINGS = {
        '發生時間': ['發生時間', '1.發生時間'],
        '天候': ['天候名稱', '4.天候'],
        '速限': ['速限-第1當事者', '7.速限[第1當事者]', '7.速限-第1當事者'],
        '道路型態': ['道路型態大類別名稱', '8.道路型態'],
        '事故位置': ['事故位置大類別名稱', '9.事故位置'],
        '號誌種類': ['號誌-號誌種類名稱', '12-1.號誌-號誌種類'],
        '事故類型': ['事故類型及型態大類別名稱', '15.事故類型及型態'],
        '肇因主要': ['肇因研判子類別名稱-主要', '34.初步分析研判子類別-主要'],
        '道路照明': ['5.道路照明設備[11207新增]', '5.道路照明設備'],
        '死亡人數': ['24小時內死亡人數'],
        '受傷人數': ['受傷人數', '3-2.受傷人數'],
    }

    PARTY_COLUMN_MAPPINGS = {
        '肇因個別': ['肇因研判子類別名稱-個別'],
        '保護裝備名稱': ['保護裝備名稱名稱'],
        '主要傷處名稱': ['主要傷處名稱名稱'],
        '當事者順位': ['當事者順位'],
    }
    
    def __init__(self, data_dir):
        self.data_dir = data_dir
        self.df_merged = None
        self.X_train = None
        self.X_test = None
        self.y_train = None
        self.y_test = None
        
    def _find_column(self, df, possible_names):
        """找出實際存在的欄位名稱"""
        for name in possible_names:
            if name in df.columns:
                return name
        return None
    
    def load_data(self, years=['110', '111', '112', '113', '114']):
        """載入並統一欄位名稱"""
        print("正在載入數據...")
        
        # 載入原因傷亡統計
        cause_data = []
        cause_dir = os.path.join(self.data_dir, '臺南市道路交通事故原因傷亡統計')
        
        for year in years:
            for period in ['before', 'after']:
                file_path = os.path.join(cause_dir, f'{year}_{period}.json')
                if os.path.exists(file_path):
                    with open(file_path, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        if 'data' in data:
                            cause_data.extend(data['data'])
        
        df_cause = pd.DataFrame(cause_data)
        
        # 統一欄位名稱 - 原因傷亡
        for standard_name, possible_names in self.COLUMN_MAPPINGS.items():
            actual_col = self._find_column(df_cause, possible_names)
            if actual_col:
                df_cause[standard_name] = df_cause[actual_col]
        
        print(f"原因傷亡統計: {len(df_cause)} 筆資料")
        
        # 載入當事者區分統計
        party_data = []
        party_dir = os.path.join(self.data_dir, '臺南市道路交通事故當事者區分統計')
        
        for year in years:
            for period in ['before', 'after']:
                file_path = os.path.join(party_dir, f'{year}_{period}.json')
                if os.path.exists(file_path):
                    with open(file_path, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        if 'data' in data:
                            party_data.extend(data['data'])
        
        df_party = pd.DataFrame(party_data)
        
        # 統一欄位名稱 - 當事者
        for standard_name, possible_names in self.PARTY_COLUMN_MAPPINGS.items():
            actual_col = self._find_column(df_party, possible_names)
            if actual_col and actual_col != standard_name:
                df_party[standard_name] = df_party[actual_col]
        
        print(f"當事者區分統計: {len(df_party)} 筆資料")
        
        self.df_cause = df_cause
        self.df_party = df_party
        
        return df_cause, df_party
    
    def merge_and_preprocess(self):
        """合併並預處理數據"""
        print("\n正在合併數據...")
        
        # 選擇需要的欄位 - 原因傷亡統計 (使用統一後的名稱)
        cause_cols = [
            '案件編號', '發生日期', '發生時間', '天候', '速限',
            '道路型態', '事故位置', '號誌種類', '肇因主要',
            '發生縣市名稱', 'GPS經度', 'GPS緯度',
            '道路照明', '事故類型', '死亡人數', '受傷人數'
        ]
        
        available_cause_cols = [col for col in cause_cols if col in self.df_cause.columns]
        df_cause_selected = self.df_cause[available_cause_cols].copy()
        df_cause_selected = df_cause_selected.drop_duplicates(subset=['案件編號'], keep='first')
        
        print(f"原因傷亡統計 (去重後): {len(df_cause_selected)} 筆")
        print(f"  可用欄位: {len(available_cause_cols)}/16")
        
        # 選擇需要的欄位 - 當事者區分統計
        party_cols = [
            '案件編號', '當事者屬性別名稱', '當事者事故發生時年齡',
            '當事者區分類別大類別名稱-車種', '當事者區分類別子類別名稱-車種',
            '受傷程度名稱名稱', '保護裝備名稱', '主要傷處名稱', '肇因個別', '當事者順位'
        ]
        
        available_party_cols = [col for col in party_cols if col in self.df_party.columns]
        df_party_selected = self.df_party[available_party_cols].copy()
        
        print(f"當事者區分統計: {len(df_party_selected)} 筆")
        print(f"  可用欄位: {len(available_party_cols)}/10")
        
        # 合併數據
        df_merged = pd.merge(
            df_party_selected,
            df_cause_selected,
            on='案件編號',
            how='inner'
        )
        
        print(f"合併後數據: {len(df_merged)} 筆")
        
        # 保留所有數據,不立即刪除缺失值
        self.df_merged = df_merged
        print(f"保留所有數據以供特徵工程使用")
        
        return df_merged
    
    def create_features(self):
        """創建增強的特徵變數"""
        print("\n正在創建特徵...")
        
        df = self.df_merged.copy()
        
        # === 時間特徵 ===
        # 1. 月份
        df['month'] = pd.to_numeric(df['發生日期'].astype(str).str[4:6], errors='coerce')
        
        # 2. 日期
        df['day'] = pd.to_numeric(df['發生日期'].astype(str).str[6:8], errors='coerce')
        
        # 3. 星期幾 (0=週一, 6=週日)
        df['weekday'] = pd.to_datetime(df['發生日期'], format='%Y%m%d', errors='coerce').dt.dayofweek
        
        # 4. 是否為週末
        df['is_weekend'] = df['weekday'].apply(lambda x: 1 if x >= 5 else 0)
        
        # 5. 時間(小時)
        df['time'] = pd.to_numeric(df['發生時間'].astype(str).str[:2], errors='coerce')
        
        # 6. 時段分類 (0=深夜, 1=早晨, 2=白天, 3=傍晚, 4=夜晚)
        def categorize_time_period(hour):
            if pd.isna(hour): return 2
            if 0 <= hour < 6: return 0  # 深夜
            elif 6 <= hour < 9: return 1  # 早晨
            elif 9 <= hour < 17: return 2  # 白天
            elif 17 <= hour < 20: return 3  # 傍晚
            else: return 4  # 夜晚
        
        df['time_period'] = df['time'].apply(categorize_time_period)
        
        # === 環境特徵 ===
        # 7. 天氣
        weather_mapping = {'晴': 1, '陰': 2, '雨': 3, '霧': 4, '其他': 2}
        df['weather'] = df['天候'].map(weather_mapping).fillna(1)
        
        # 8. 道路照明 (新增)
        if '道路照明' in df.columns:
            lighting_mapping = {
                '日間自然光線': 1,
                '晨或暮光': 2,
                '有照明': 3,
                '無照明': 4
            }
            df['lighting'] = df['道路照明'].apply(
                lambda x: next((v for k, v in lighting_mapping.items() if k in str(x)), 3)
            )
        else:
            # 根據時間推斷
            df['lighting'] = df['time'].apply(lambda x: 1 if 6 <= x < 18 else 3)
        
        # === 道路特徵 ===
        # 9. 速限
        df['speed'] = pd.to_numeric(df['速限'], errors='coerce').fillna(40)
        
        # 10. 速限分類 (低/中/高)
        df['speed_category'] = pd.cut(df['speed'], bins=[0, 40, 60, 100], labels=[0, 1, 2]).astype(float)
        
        # 11. 道路型態
        road_type_mapping = {
            '直路': 1, '彎路': 2, '坡路': 3, '交岔路': 4, '其他': 1
        }
        df['road_shape'] = df['道路型態'].apply(
            lambda x: next((v for k, v in road_type_mapping.items() if k in str(x)), 1)
        )
        
        # 12. 事故位置
        location_mapping = {
            '交叉路口': 1, '路段': 2, '快車道': 3, '慢車道': 4,
            '機車專用道': 5, '機車優先道': 6, '其他': 2
        }
        df['road_location'] = df['事故位置'].apply(
            lambda x: next((v for k, v in location_mapping.items() if k in str(x)), 2)
        )
        
        # 13. 號誌類型
        sign_mapping = {
            '無號誌': 1, '行車管制號誌': 2,
            '行車管制號誌(附設行人專用號誌)': 3, '閃光號誌': 4
        }
        df['sign'] = df['號誌種類'].apply(
            lambda x: next((v for k, v in sign_mapping.items() if k in str(x)), 1)
        )
        
        # 14. 地點 (都市/鄉村)
        urban_districts = ['中西區', '東區', '南區', '北區', '安平區', '安南區', '永康區', '仁德區', '歸仁區', '新化區', '善化區']
        df['location'] = df['發生縣市名稱'].apply(
            lambda x: 1 if any(district in str(x) for district in urban_districts) else 2
        )
        
        # === 肇因特徵 ===
        # 15. 肇事原因分類 (主要)
        reason_mapping = {
            '超速': 1, '闖紅燈': 2, '跟車過近': 3, '車道錯誤': 4,
            '未依規定讓車': 5, '未注意車前狀態': 6,
            '違反號誌': 2, '機件故障': 7, '行人疏失': 8,
            '設施缺陷': 9, '酒駕': 10, '疲勞': 11
        }
        
        def categorize_reason(reason):
            reason_str = str(reason)
            for key, value in reason_mapping.items():
                if key in reason_str:
                    return value
            return 12  # 其他
        
        df['reason'] = df['肇因主要'].apply(categorize_reason)
        
        # === 當事者特徵 ===
        # 16. 性別
        gender_mapping = {'男': 1, '女': 2}
        df['gender'] = df['當事者屬性別名稱'].map(gender_mapping).fillna(1)
        
        # 17. 年齡
        df['age'] = pd.to_numeric(df['當事者事故發生時年齡'], errors='coerce').fillna(30)
        df['age'] = df['age'].clip(0, 120)
        
        # 18. 年齡分組 (兒童/青年/中年/老年)
        df['age_group'] = pd.cut(df['age'], bins=[0, 18, 35, 60, 120], labels=[0, 1, 2, 3]).astype(float)
        
        # 19. 車種 (大類)
        vehicle_mapping = {
            '小客車': 1, '小貨車': 1, '機車': 2, '行人': 3, '人': 3,
            '大客車': 4, '大貨車': 4, '其他': 4
        }
        
        def categorize_vehicle(vehicle):
            vehicle_str = str(vehicle)
            for key, value in vehicle_mapping.items():
                if key in vehicle_str:
                    return value
            return 4
        
        df['vehicle'] = df['當事者區分類別大類別名稱-車種'].apply(categorize_vehicle)
        
        # 20. 機車類型細分 (如果是機車)
        if '當事者區分類別子類別名稱-車種' in df.columns:
            df['motorcycle_type'] = df['當事者區分類別子類別名稱-車種'].apply(
                lambda x: 1 if '輕型' in str(x) else (2 if '重型' in str(x) else 0)
            )
        else:
            df['motorcycle_type'] = 0
        
        # 21. 保護裝備名稱 (新增)
        if '保護裝備名稱' in df.columns:
            df['has_protection'] = df['保護裝備名稱'].apply(
                lambda x: 1 if '戴' in str(x) or '繫' in str(x) else 0
            )
        else:
            # 根據車種推斷
            df['has_protection'] = df['vehicle'].apply(lambda x: 1 if x in [1, 2] else 0)
        
        # 22. 當事者順位 (第一當事者可能責任較大)
        if '當事者順位' in df.columns:
            df['party_order'] = pd.to_numeric(df['當事者順位'], errors='coerce').fillna(1)
        else:
            df['party_order'] = 1
        
        # === 事故嚴重性指標 ===
        # 23. 事故涉及人數 (從案件編號統計)
        if '案件編號' in df.columns:
            party_count = df.groupby('案件編號').size()
            df['accident_party_count'] = df['案件編號'].map(party_count)
        else:
            df['accident_party_count'] = 2
        
        # 24. 事故類型
        if '事故類型' in df.columns:
            accident_type_mapping = {
                '車與車': 1, '自撞': 2, '車與人': 3, '其他': 4
            }
            df['accident_type'] = df['事故類型'].apply(
                lambda x: next((v for k, v in accident_type_mapping.items() if k in str(x)), 1)
            )
        else:
            df['accident_type'] = 1
        
        # === 目標變數 ===
        # 由於死亡案件極少(僅2筆),合併到受傷類別
        injury_mapping = {
            '死亡': 2, '24小時內死亡': 2, '2-30日內死亡': 2,  # 合併到受傷
            '受傷': 2, '未受傷': 3
        }
        df['injury'] = df['受傷程度名稱名稱'].map(injury_mapping)
        
        print("\n注意: 死亡案件 (2筆) 已合併到受傷類別以避免過採樣問題")
        
        # 刪除目標變數為空的數據
        df_clean = df.dropna(subset=['injury'])
        
        # 刪除過多缺失值的樣本
        threshold = 0.3  # 允許30%的缺失
        missing_ratio = df_clean.isnull().sum(axis=1) / len(df_clean.columns)
        df_clean = df_clean[missing_ratio < threshold]
        
        print(f"特徵創建完成，剩餘 {len(df_clean)} 筆數據")
        print(f"\n創建了 24 個特徵變數!")
        print(f"\n受傷程度名稱分布:")
        print(df_clean['injury'].value_counts().sort_index())
        
        self.df_features = df_clean
        return df_clean
    
    def prepare_data(self, test_size=0.25, random_state=42):
        """準備訓練和測試數據"""
        print("\n正在準備數據...")
        
        # 選擇所有特徵
        feature_cols = [
            'month', 'day', 'weekday', 'is_weekend', 'time', 'time_period',
            'weather', 'lighting', 'speed', 'speed_category',
            'road_shape', 'road_location', 'sign', 'location',
            'reason', 'gender', 'age', 'age_group',
            'vehicle', 'motorcycle_type', 'has_protection', 'party_order',
            'accident_party_count', 'accident_type'
        ]
        
        # 只選擇存在的欄位
        available_features = [col for col in feature_cols if col in self.df_features.columns]
        
        X = self.df_features[available_features]
        y = self.df_features['injury']
        
        # 填充剩餘缺失值
        X = X.fillna(X.median())
        
        # 切分數據
        self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state, stratify=y
        )
        
        print(f"訓練集: {len(self.X_train)} 筆")
        print(f"測試集: {len(self.X_test)} 筆")
        print(f"使用特徵數: {len(available_features)}")
        print(f"\n訓練集受傷程度名稱分布:")
        print(self.y_train.value_counts().sort_index())
        
        self.feature_names = available_features
        
        return self.X_train, self.X_test, self.y_train, self.y_test
    
    def apply_oversampling(self, random_state=42):
        """應用過採樣 (SMOTE)"""
        print("\n正在應用過採樣 (SMOTE)...")
        
        try:
            smote = SMOTE(random_state=random_state, n_jobs=1)  # 單線程避免threadpool問題
            X_train_over, y_train_over = smote.fit_resample(self.X_train, self.y_train)
        except Exception as e:
            print(f"SMOTE失敗 ({e}), 使用簡單隨機過採樣替代...")
            # 簡單的隨機過採樣替代方案
            from sklearn.utils import resample
            
            # 找出最大類別數量
            max_count = self.y_train.value_counts().max()
            
            X_resampled = []
            y_resampled = []
            
            for cls in self.y_train.unique():
                X_cls = self.X_train[self.y_train == cls]
                y_cls = self.y_train[self.y_train == cls]
                
                # 過採樣到最大數量
                X_upsampled, y_upsampled = resample(X_cls, y_cls, n_samples=max_count, random_state=random_state)
                X_resampled.append(X_upsampled)
                y_resampled.append(y_upsampled)
            
            X_train_over = pd.concat(X_resampled)
            y_train_over = pd.concat(y_resampled)
        
        print(f"過採樣後訓練集: {len(X_train_over)} 筆")
        print(f"過採樣後受傷程度名稱分布:")
        print(pd.Series(y_train_over).value_counts().sort_index())
        
        return X_train_over, y_train_over
    
    def apply_undersampling(self, random_state=42):
        """應用欠採樣 (RandomUnderSampler)"""
        print("\n正在應用欠採樣 (RandomUnderSampler)...")
        
        rus = RandomUnderSampler(random_state=random_state)
        X_train_under, y_train_under = rus.fit_resample(self.X_train, self.y_train)
        
        print(f"欠採樣後訓練集: {len(X_train_under)} 筆")
        print(f"欠採樣後受傷程度名稱分布:")
        print(pd.Series(y_train_under).value_counts().sort_index())
        
        return X_train_under, y_train_under
    
    def train_random_forest(self, X_train, y_train, cv=10, random_state=42):
        """訓練 Random Forest 模型"""
        print("\n訓練 Random Forest 模型...")
        
        rf_model = RandomForestClassifier(
            n_estimators=200,  # 增加樹的數量
            max_depth=25,
            min_samples_split=5,
            min_samples_leaf=2,
            max_features='sqrt',  # 使用sqrt特徵數
            random_state=random_state,
            n_jobs=-1
        )
        
        # 交叉驗證
        skf = StratifiedKFold(n_splits=cv, shuffle=True, random_state=random_state)
        cv_scores = cross_val_score(rf_model, X_train, y_train, cv=skf, scoring='accuracy')
        
        print(f"交叉驗證準確度: {cv_scores.mean():.4f} (+/- {cv_scores.std():.4f})")
        
        # 訓練模型
        rf_model.fit(X_train, y_train)
        
        return rf_model
    
    def train_catboost(self, X_train, y_train, cv=10, random_state=42):
        """訓練 CatBoost 模型"""
        if not CATBOOST_AVAILABLE:
            print("CatBoost 未安裝，跳過此模型")
            return None
        
        print("\n訓練 CatBoost 模型...")
        
        cb_model = CatBoostClassifier(
            iterations=300,
            depth=8,
            learning_rate=0.05,
            random_seed=random_state,
            verbose=False
        )
        
        # 交叉驗證
        skf = StratifiedKFold(n_splits=cv, shuffle=True, random_state=random_state)
        cv_scores = cross_val_score(cb_model, X_train, y_train, cv=skf, scoring='accuracy')
        
        print(f"交叉驗證準確度: {cv_scores.mean():.4f} (+/- {cv_scores.std():.4f})")
        
        # 訓練模型
        cb_model.fit(X_train, y_train)
        
        return cb_model
    
    def evaluate_model(self, model, X_test, y_test, model_name="Model"):
        """評估模型"""
        print(f"\n評估 {model_name}...")
        
        # 預測
        y_pred = model.predict(X_test)
        
        # 計算指標
        accuracy = accuracy_score(y_test, y_pred)
        precision = precision_score(y_test, y_pred, average='macro', zero_division=0)
        recall = recall_score(y_test, y_pred, average='macro', zero_division=0)
        f1 = f1_score(y_test, y_pred, average='macro', zero_division=0)
        
        print(f"\n{model_name} 評估結果:")
        print(f"Accuracy:  {accuracy:.4f}")
        print(f"Precision: {precision:.4f}")
        print(f"Recall:    {recall:.4f}")
        print(f"F-measure: {f1:.4f}")
        
        # 混淆矩陣
        cm = confusion_matrix(y_test, y_pred)
        
        # 分類報告
        unique_labels = sorted(y_test.unique())
        label_names = {2: '受傷', 3: '未受傷'}
        target_names = [label_names.get(label, f'類別{label}') for label in unique_labels]
        
        print(f"\n詳細分類報告:")
        print(classification_report(y_test, y_pred, labels=unique_labels, target_names=target_names, zero_division=0))
        
        return {
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'f1': f1,
            'confusion_matrix': cm,
            'predictions': y_pred
        }
    
    def plot_confusion_matrix(self, cm, model_name, sampling_method, unique_labels=None):
        """繪製混淆矩陣"""
        if unique_labels is None:
            labels = ['受傷', '未受傷']
        else:
            label_names = {2: '受傷', 3: '未受傷'}
            labels = [label_names.get(label, f'類別{label}') for label in unique_labels]
        
        plt.figure(figsize=(8, 6))
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
                    xticklabels=labels, yticklabels=labels)
        plt.title(f'{model_name} - {sampling_method}\n混淆矩陣 (v2.0)')
        plt.ylabel('實際值')
        plt.xlabel('預測值')
        plt.tight_layout()
        
        filename = f'confusion_matrix_v2_{sampling_method}_{model_name}.png'
        plt.savefig(filename, dpi=300, bbox_inches='tight')
        print(f"混淆矩陣已保存: {filename}")
        plt.close()
    
    def plot_feature_importance(self, model, feature_names, model_name, sampling_method, top_n=15):
        """繪製特徵重要性 (只顯示前N個)"""
        if hasattr(model, 'feature_importances_'):
            importances = model.feature_importances_
        else:
            print(f"{model_name} 不支援特徵重要性視覺化")
            return
        
        feature_imp = pd.DataFrame({
            'feature': feature_names,
            'importance': importances
        }).sort_values('importance', ascending=False).head(top_n)
        
        plt.figure(figsize=(10, 8))
        plt.barh(range(len(feature_imp)), feature_imp['importance'])
        plt.yticks(range(len(feature_imp)), feature_imp['feature'])
        plt.xlabel('重要性')
        plt.title(f'{model_name} - {sampling_method}\n特徵重要性 (Top {top_n})')
        plt.tight_layout()
        
        filename = f'feature_importance_v2_{sampling_method}_{model_name}.png'
        plt.savefig(filename, dpi=300, bbox_inches='tight')
        print(f"特徵重要性圖已保存: {filename}")
        plt.close()
        
        return feature_imp


def main():
    """主程序"""
    print("="*80)
    print("交通事故嚴重性預測系統 v2.0 - 改進版")
    print("="*80)
    
    data_dir = r"c:\Users\USCC\Desktop\論文\dataset"
    predictor = ImprovedAccidentPredictor(data_dir)
    
    # 1. 載入數據
    predictor.load_data()
    
    # 2. 合併與預處理
    predictor.merge_and_preprocess()
    
    # 3. 創建特徵
    predictor.create_features()
    
    # 4. 準備數據
    predictor.prepare_data()
    
    results = {}
    
    # 5. 過採樣 + Random Forest
    print("\n" + "="*80)
    print("過採樣 (SMOTE) + Random Forest")
    print("="*80)
    
    X_train_over, y_train_over = predictor.apply_oversampling()
    rf_over = predictor.train_random_forest(X_train_over, y_train_over)
    results['RF_Over_v2'] = predictor.evaluate_model(rf_over, predictor.X_test, predictor.y_test, "Random Forest v2 (過採樣)")
    
    unique_labels = sorted(predictor.y_test.unique())
    predictor.plot_confusion_matrix(results['RF_Over_v2']['confusion_matrix'], 'RandomForest', '過採樣', unique_labels)
    feature_imp = predictor.plot_feature_importance(rf_over, predictor.feature_names, 'RandomForest', '過採樣')
    
    # 6. 過採樣 + CatBoost
    if CATBOOST_AVAILABLE:
        cb_over = predictor.train_catboost(X_train_over, y_train_over)
        if cb_over:
            results['CB_Over_v2'] = predictor.evaluate_model(cb_over, predictor.X_test, predictor.y_test, "CatBoost v2 (過採樣)")
            predictor.plot_confusion_matrix(results['CB_Over_v2']['confusion_matrix'], 'CatBoost', '過採樣', unique_labels)
            predictor.plot_feature_importance(cb_over, predictor.feature_names, 'CatBoost', '過採樣')
    
    # 7. 總結
    print("\n" + "="*80)
    print("總結報告 (v2.0 改進版)")
    print("="*80)
    
    summary_df = pd.DataFrame({
        '模型': list(results.keys()),
        'Accuracy': [results[k]['accuracy'] for k in results.keys()],
        'Precision': [results[k]['precision'] for k in results.keys()],
        'Recall': [results[k]['recall'] for k in results.keys()],
        'F-measure': [results[k]['f1'] for k in results.keys()]
    })
    
    print("\n模型性能比較:")
    print(summary_df.to_string(index=False))
    
    summary_df.to_csv('model_comparison_results_v2.csv', index=False, encoding='utf-8-sig')
    print("\n結果已保存至 model_comparison_results_v2.csv")
    
    print("\n改進重點:")
    print("✓ 處理不同年份欄位名稱差異")
    print("✓ 增加特徵數量: 11 → 24個")
    print("✓ 新增時段、照明、保護裝備名稱等特徵")
    print("✓ 更精細的年齡、速限分組")
    print("✓ 最大化使用數據集資訊")
    
    return results


if __name__ == "__main__":
    main()
