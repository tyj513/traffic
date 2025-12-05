"""
交通事故嚴重性預測系統
使用機器學習方法處理不平衡數據並預測事故嚴重程度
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
from imblearn.under_sampling import ClusterCentroids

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
plt.rcParams['font.sans-serif'] = ['Microsoft JhengHei']  # 設定中文字體
plt.rcParams['axes.unicode_minus'] = False  # 解決負號顯示問題


class AccidentSeverityPredictor:
    """交通事故嚴重性預測器"""
    
    def __init__(self, data_dir):
        """
        初始化預測器
        
        Parameters:
        -----------
        data_dir : str
            數據資料夾路徑
        """
        self.data_dir = data_dir
        self.df_merged = None
        self.X_train = None
        self.X_test = None
        self.y_train = None
        self.y_test = None
        self.label_encoders = {}
        self.models = {}
        
    def load_data(self, years=['110', '111', '112', '113', '114']):
        """
        載入交通事故數據
        
        Parameters:
        -----------
        years : list
            要載入的年份列表
        """
        print("正在載入數據...")
        
        # 載入原因傷亡統計數據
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
        print(f"原因傷亡統計: {len(df_cause)} 筆資料")
        
        # 載入當事者區分統計數據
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
        print(f"當事者區分統計: {len(df_party)} 筆資料")
        
        # 合併數據
        self.df_cause = df_cause
        self.df_party = df_party
        
        return df_cause, df_party
    
    def merge_and_preprocess(self):
        """合併並預處理數據"""
        print("\n正在合併數據...")
        
        # 選擇需要的欄位 - 原因傷亡統計
        cause_cols = [
            '案件編號', '發生日期', '發生時間', '天候名稱', 
            '速限-第1當事者', '事故位置大類別名稱', '號誌-號誌種類名稱',
            '34.初步分析研判子類別-主要', '發生縣市名稱'
        ]
        
        # 檢查並選擇存在的欄位
        available_cause_cols = [col for col in cause_cols if col in self.df_cause.columns]
        df_cause_selected = self.df_cause[available_cause_cols].copy()
        
        # 去除重複的案件記錄 (保留第一筆)
        df_cause_selected = df_cause_selected.drop_duplicates(subset=['案件編號'], keep='first')
        print(f"原因傷亡統計 (去重後): {len(df_cause_selected)} 筆")
        
        # 選擇需要的欄位 - 當事者區分統計
        party_cols = [
            '案件編號', '當事者屬性別名稱', '當事者事故發生時年齡',
            '當事者區分類別大類別名稱-車種', '受傷程度名稱名稱'
        ]
        
        # 檢查並選擇存在的欄位
        available_party_cols = [col for col in party_cols if col in self.df_party.columns]
        df_party_selected = self.df_party[available_party_cols].copy()
        
        print(f"當事者區分統計: {len(df_party_selected)} 筆")
        
        # 合併數據 (inner join 確保兩邊都有資料)
        df_merged = pd.merge(
            df_party_selected, 
            df_cause_selected, 
            on='案件編號', 
            how='inner'  # 改用 inner join
        )
        
        print(f"合併後數據: {len(df_merged)} 筆")
        
        # 刪除缺失值
        df_merged = df_merged.dropna()
        print(f"刪除缺失值後: {len(df_merged)} 筆")
        
        self.df_merged = df_merged
        return df_merged
    
    def create_features(self):
        """創建特徵變數"""
        print("\n正在創建特徵...")
        
        df = self.df_merged.copy()
        
        # 1. 月份
        df['month'] = df['發生日期'].astype(str).str[4:6].astype(int)
        
        # 2. 時間(小時)
        df['time'] = df['發生時間'].astype(str).str[:2].astype(int)
        
        # 3. 天氣
        weather_mapping = {
            '晴': 1,
            '陰': 2,
            '雨': 3,
            '霧': 2,
            '其他': 2
        }
        df['weather'] = df['天候名稱'].map(weather_mapping).fillna(2)
        
        # 4. 速限
        df['speed'] = pd.to_numeric(df['速限-第1當事者'], errors='coerce').fillna(40)
        
        # 5. 事故位置
        road_type_mapping = {
            '交叉路口': 1,
            '路段': 2,
            '其他': 3
        }
        df['road_type'] = df['事故位置大類別名稱'].map(road_type_mapping).fillna(3)
        
        # 6. 號誌類型
        sign_mapping = {
            '無號誌': 1,
            '行車管制號誌': 2,
            '行車管制號誌(附設行人專用號誌)': 3,
            '閃光號誌': 4,
            '其他': 1
        }
        df['sign'] = df['號誌-號誌種類名稱'].map(sign_mapping).fillna(1)
        
        # 7. 地點 (都市/鄉村) - 簡化版本
        urban_districts = ['中西區', '東區', '南區', '北區', '安平區', '安南區', '永康區', '仁德區', '歸仁區', '新化區', '善化區']
        df['location'] = df['發生縣市名稱'].apply(
            lambda x: 1 if any(district in str(x) for district in urban_districts) else 2
        )
        
        # 8. 肇事原因分類
        reason_mapping = {
            '超速': 1,
            '闖紅燈': 2,
            '跟車過近': 3,
            '車道錯誤': 4,
            '未依規定讓車': 5,
            '未注意車前狀態': 6,
            '違反號誌管制或指揮': 2,
            '機件故障': 7,
            '行人疏失': 8,
            '設施缺陷': 9
        }
        
        def categorize_reason(reason):
            for key, value in reason_mapping.items():
                if key in str(reason):
                    return value
            return 10  # 其他
        
        df['reason'] = df['34.初步分析研判子類別-主要'].apply(categorize_reason)
        
        # 9. 性別
        gender_mapping = {'男': 1, '女': 2}
        df['gender'] = df['當事者屬性別名稱'].map(gender_mapping).fillna(1)
        
        # 10. 年齡
        df['age'] = pd.to_numeric(df['當事者事故發生時年齡'], errors='coerce').fillna(30)
        df['age'] = df['age'].clip(0, 120)  # 限制年齡範圍
        
        # 11. 車種
        vehicle_mapping = {
            '小客車': 1,
            '小貨車': 1,
            '機車': 2,
            '行人': 3,
            '大客車': 4,
            '大貨車': 4,
            '其他': 4
        }
        
        def categorize_vehicle(vehicle):
            for key, value in vehicle_mapping.items():
                if key in str(vehicle):
                    return value
            return 4
        
        df['vehicle'] = df['當事者區分類別大類別名稱-車種'].apply(categorize_vehicle)
        
        # 12. 目標變數: 受傷程度名稱
        injury_mapping = {
            '死亡': 1,
            '受傷': 2,
            '未受傷': 3
        }
        df['injury'] = df['受傷程度名稱名稱'].map(injury_mapping)
        
        # 刪除目標變數為空的數據
        df = df.dropna(subset=['injury'])
        
        print(f"特徵創建完成，剩餘 {len(df)} 筆數據")
        print(f"\n受傷程度名稱分布:")
        print(df['injury'].value_counts().sort_index())
        
        self.df_features = df
        return df
    
    def prepare_data(self, test_size=0.25, random_state=42):
        """準備訓練和測試數據"""
        print("\n正在準備數據...")
        
        # 選擇特徵
        feature_cols = ['month', 'time', 'weather', 'speed', 'road_type', 
                       'sign', 'location', 'reason', 'gender', 'age', 'vehicle']
        
        X = self.df_features[feature_cols]
        y = self.df_features['injury']
        
        # 切分數據
        self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state, stratify=y
        )
        
        print(f"訓練集: {len(self.X_train)} 筆")
        print(f"測試集: {len(self.X_test)} 筆")
        print(f"\n訓練集受傷程度名稱分布:")
        print(self.y_train.value_counts().sort_index())
        
        return self.X_train, self.X_test, self.y_train, self.y_test
    
    def apply_oversampling(self, random_state=42):
        """應用過採樣 (SMOTE)"""
        print("\n正在應用過採樣 (SMOTE)...")
        
        smote = SMOTE(random_state=random_state)
        X_train_over, y_train_over = smote.fit_resample(self.X_train, self.y_train)
        
        print(f"過採樣後訓練集: {len(X_train_over)} 筆")
        print(f"過採樣後受傷程度名稱分布:")
        print(pd.Series(y_train_over).value_counts().sort_index())
        
        return X_train_over, y_train_over
    
    def apply_undersampling(self, random_state=42):
        """應用欠採樣 (Cluster Centroids)"""
        print("\n正在應用欠採樣 (Cluster Centroids)...")
        
        try:
            cc = ClusterCentroids(random_state=random_state)
            X_train_under, y_train_under = cc.fit_resample(self.X_train, self.y_train)
        except Exception as e:
            print(f"警告: Cluster Centroids 失敗 ({e})")
            print("改用 RandomUnderSampler...")
            from imblearn.under_sampling import RandomUnderSampler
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
            n_estimators=100,
            max_depth=20,
            min_samples_split=5,
            min_samples_leaf=2,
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
            iterations=200,
            depth=6,
            learning_rate=0.1,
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
        
        # 分類報告 - 動態判斷類別
        unique_labels = sorted(y_test.unique())
        label_names = {1: '死亡', 2: '受傷', 3: '未受傷'}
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
        # 動態生成標籤
        if unique_labels is None:
            n_classes = cm.shape[0]
            if n_classes == 2:
                labels = ['受傷', '未受傷']
            elif n_classes == 3:
                labels = ['死亡', '受傷', '未受傷']
            else:
                labels = [f'類別{i+1}' for i in range(n_classes)]
        else:
            label_names = {1: '死亡', 2: '受傷', 3: '未受傷'}
            labels = [label_names.get(label, f'類別{label}') for label in unique_labels]
        
        plt.figure(figsize=(8, 6))
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
                    xticklabels=labels,
                    yticklabels=labels)
        plt.title(f'{model_name} - {sampling_method}\n混淆矩陣')
        plt.ylabel('實際值')
        plt.xlabel('預測值')
        plt.tight_layout()
        
        # 保存圖片
        filename = f'confusion_matrix_{sampling_method}_{model_name}.png'
        plt.savefig(filename, dpi=300, bbox_inches='tight')
        print(f"混淆矩陣已保存: {filename}")
        plt.close()
    
    def plot_feature_importance(self, model, feature_names, model_name, sampling_method):
        """繪製特徵重要性"""
        if hasattr(model, 'feature_importances_'):
            importances = model.feature_importances_
        else:
            print(f"{model_name} 不支援特徵重要性視覺化")
            return
        
        # 創建 DataFrame
        feature_imp = pd.DataFrame({
            'feature': feature_names,
            'importance': importances
        }).sort_values('importance', ascending=False)
        
        # 繪圖
        plt.figure(figsize=(10, 6))
        plt.barh(feature_imp['feature'], feature_imp['importance'])
        plt.xlabel('重要性')
        plt.title(f'{model_name} - {sampling_method}\n特徵重要性')
        plt.tight_layout()
        
        # 保存圖片
        filename = f'feature_importance_{sampling_method}_{model_name}.png'
        plt.savefig(filename, dpi=300, bbox_inches='tight')
        print(f"特徵重要性圖已保存: {filename}")
        plt.close()
        
        return feature_imp
    
    def run_full_pipeline(self):
        """執行完整的預測流程"""
        print("="*80)
        print("交通事故嚴重性預測系統")
        print("="*80)
        
        # 1. 載入數據
        self.load_data()
        
        # 2. 合併與預處理
        self.merge_and_preprocess()
        
        # 3. 創建特徵
        self.create_features()
        
        # 4. 準備數據
        self.prepare_data()
        
        feature_names = ['month', 'time', 'weather', 'speed', 'road_type', 
                        'sign', 'location', 'reason', 'gender', 'age', 'vehicle']
        
        results = {}
        
        # 5. 過採樣方法
        print("\n" + "="*80)
        print("過採樣 (SMOTE) 方法")
        print("="*80)
        
        X_train_over, y_train_over = self.apply_oversampling()
        
        # Random Forest - 過採樣
        rf_over = self.train_random_forest(X_train_over, y_train_over)
        results['RF_Over'] = self.evaluate_model(rf_over, self.X_test, self.y_test, "Random Forest (過採樣)")
        unique_labels = sorted(self.y_test.unique())
        self.plot_confusion_matrix(results['RF_Over']['confusion_matrix'], 'RandomForest', '過採樣', unique_labels)
        feature_imp_rf_over = self.plot_feature_importance(rf_over, feature_names, 'RandomForest', '過採樣')
        
        # CatBoost - 過採樣
        if CATBOOST_AVAILABLE:
            cb_over = self.train_catboost(X_train_over, y_train_over)
            if cb_over:
                results['CB_Over'] = self.evaluate_model(cb_over, self.X_test, self.y_test, "CatBoost (過採樣)")
                self.plot_confusion_matrix(results['CB_Over']['confusion_matrix'], 'CatBoost', '過採樣', unique_labels)
                feature_imp_cb_over = self.plot_feature_importance(cb_over, feature_names, 'CatBoost', '過採樣')
        
        # 6. 欠採樣方法
        print("\n" + "="*80)
        print("欠採樣 (Cluster Centroids) 方法")
        print("="*80)
        
        X_train_under, y_train_under = self.apply_undersampling()
        
        # Random Forest - 欠採樣
        rf_under = self.train_random_forest(X_train_under, y_train_under)
        results['RF_Under'] = self.evaluate_model(rf_under, self.X_test, self.y_test, "Random Forest (欠採樣)")
        self.plot_confusion_matrix(results['RF_Under']['confusion_matrix'], 'RandomForest', '欠採樣', unique_labels)
        feature_imp_rf_under = self.plot_feature_importance(rf_under, feature_names, 'RandomForest', '欠採樣')
        
        # CatBoost - 欠採樣
        if CATBOOST_AVAILABLE:
            cb_under = self.train_catboost(X_train_under, y_train_under)
            if cb_under:
                results['CB_Under'] = self.evaluate_model(cb_under, self.X_test, self.y_test, "CatBoost (欠採樣)")
                self.plot_confusion_matrix(results['CB_Under']['confusion_matrix'], 'CatBoost', '欠採樣', unique_labels)
                feature_imp_cb_under = self.plot_feature_importance(cb_under, feature_names, 'CatBoost', '欠採樣')
        
        # 7. 總結報告
        print("\n" + "="*80)
        print("總結報告")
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
        
        # 保存結果
        summary_df.to_csv('model_comparison_results.csv', index=False, encoding='utf-8-sig')
        print("\n結果已保存至 model_comparison_results.csv")
        
        return results


def main():
    """主程序"""
    # 設定數據目錄
    data_dir = r"c:\Users\USCC\Desktop\論文\dataset"
    
    # 創建預測器
    predictor = AccidentSeverityPredictor(data_dir)
    
    # 執行完整流程
    results = predictor.run_full_pipeline()
    
    print("\n" + "="*80)
    print("程序執行完成！")
    print("="*80)


if __name__ == "__main__":
    main()
