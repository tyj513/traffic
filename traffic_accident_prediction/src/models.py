"""
機器學習模型模組
實作 Random Forest 和 CatBoost 兩種集成學習模型
"""

import numpy as np
import pandas as pd
from typing import Dict, Tuple, Any
import joblib
import os

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import cross_val_score, StratifiedKFold
from catboost import CatBoostClassifier


class AccidentSeverityModel:
    """交通事故嚴重性預測模型基類"""
    
    def __init__(self, model_name: str, random_state: int = 42):
        """
        初始化模型
        
        Args:
            model_name: 模型名稱
            random_state: 隨機種子
        """
        self.model_name = model_name
        self.random_state = random_state
        self.model = None
        self.is_trained = False
        
    def train(self, X_train: np.ndarray, y_train: np.ndarray):
        """
        訓練模型
        
        Args:
            X_train: 訓練特徵
            y_train: 訓練目標
        """
        raise NotImplementedError("子類必須實作此方法")
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """
        預測
        
        Args:
            X: 特徵矩陣
            
        Returns:
            預測結果
        """
        if not self.is_trained:
            raise ValueError("模型尚未訓練，請先呼叫 train() 方法")
        
        return self.model.predict(X)
    
    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """
        預測機率
        
        Args:
            X: 特徵矩陣
            
        Returns:
            預測機率
        """
        if not self.is_trained:
            raise ValueError("模型尚未訓練，請先呼叫 train() 方法")
        
        return self.model.predict_proba(X)
    
    def cross_validate(self, X: np.ndarray, y: np.ndarray, 
                      cv: int = 10) -> Dict[str, float]:
        """
        交叉驗證
        
        使用 K-fold 交叉驗證評估模型性能
        
        Args:
            X: 特徵矩陣
            y: 目標變數
            cv: 交叉驗證折數（預設 10）
            
        Returns:
            交叉驗證分數字典
        """
        print(f"\n正在進行 {cv}-fold 交叉驗證...")
        
        # 使用分層 K-fold 保持各類別比例
        skf = StratifiedKFold(n_splits=cv, shuffle=True, random_state=self.random_state)
        
        # 計算交叉驗證分數
        cv_scores = cross_val_score(
            self.model, X, y, 
            cv=skf, 
            scoring='accuracy',
            n_jobs=-1  # 使用所有 CPU 核心
        )
        
        results = {
            'cv_scores': cv_scores,
            'mean_score': cv_scores.mean(),
            'std_score': cv_scores.std(),
            'min_score': cv_scores.min(),
            'max_score': cv_scores.max()
        }
        
        print(f"交叉驗證結果:")
        print(f"  平均準確率: {results['mean_score']:.4f} (+/- {results['std_score']:.4f})")
        print(f"  最小準確率: {results['min_score']:.4f}")
        print(f"  最大準確率: {results['max_score']:.4f}")
        
        return results
    
    def get_feature_importance(self, feature_names: list = None) -> pd.DataFrame:
        """
        獲取特徵重要性
        
        Args:
            feature_names: 特徵名稱列表
            
        Returns:
            特徵重要性資料框
        """
        if not self.is_trained:
            raise ValueError("模型尚未訓練，請先呼叫 train() 方法")
        
        if not hasattr(self.model, 'feature_importances_'):
            raise ValueError("此模型不支援特徵重要性")
        
        importance = self.model.feature_importances_
        
        if feature_names is None:
            feature_names = [f'Feature_{i}' for i in range(len(importance))]
        
        df = pd.DataFrame({
            'feature': feature_names,
            'importance': importance
        }).sort_values('importance', ascending=False)
        
        return df
    
    def save_model(self, filepath: str):
        """
        儲存模型
        
        Args:
            filepath: 儲存路徑
        """
        if not self.is_trained:
            raise ValueError("模型尚未訓練，無法儲存")
        
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        joblib.dump(self.model, filepath)
        print(f"模型已儲存至: {filepath}")
    
    def load_model(self, filepath: str):
        """
        載入模型
        
        Args:
            filepath: 模型路徑
        """
        self.model = joblib.load(filepath)
        self.is_trained = True
        print(f"模型已從 {filepath} 載入")


class RandomForestModel(AccidentSeverityModel):
    """隨機森林模型"""
    
    def __init__(self, n_estimators: int = 100, max_depth: int = None,
                 min_samples_split: int = 2, min_samples_leaf: int = 1,
                 random_state: int = 42):
        """
        初始化隨機森林模型
        
        Args:
            n_estimators: 決策樹數量
            max_depth: 樹的最大深度
            min_samples_split: 分裂內部節點所需的最小樣本數
            min_samples_leaf: 葉節點所需的最小樣本數
            random_state: 隨機種子
        """
        super().__init__('RandomForest', random_state)
        
        self.model = RandomForestClassifier(
            n_estimators=n_estimators,
            max_depth=max_depth,
            min_samples_split=min_samples_split,
            min_samples_leaf=min_samples_leaf,
            random_state=random_state,
            n_jobs=-1,  # 使用所有 CPU 核心
            verbose=1,
            class_weight='balanced'  # 處理類別不平衡
        )
        
    def train(self, X_train: np.ndarray, y_train: np.ndarray):
        """
        訓練隨機森林模型
        
        Args:
            X_train: 訓練特徵
            y_train: 訓練目標
        """
        print(f"\n正在訓練 {self.model_name} 模型...")
        print(f"訓練樣本數: {len(y_train)}")
        print(f"特徵數量: {X_train.shape[1]}")
        
        self.model.fit(X_train, y_train)
        self.is_trained = True
        
        print(f"{self.model_name} 模型訓練完成！")


class CatBoostModel(AccidentSeverityModel):
    """CatBoost 模型"""
    
    def __init__(self, iterations: int = 1000, learning_rate: float = 0.03,
                 depth: int = 6, random_state: int = 42, verbose: int = 100):
        """
        初始化 CatBoost 模型
        
        Args:
            iterations: 迭代次數
            learning_rate: 學習率
            depth: 樹的深度
            random_state: 隨機種子
            verbose: 顯示訓練進度的頻率
        """
        super().__init__('CatBoost', random_state)
        
        self.model = CatBoostClassifier(
            iterations=iterations,
            learning_rate=learning_rate,
            depth=depth,
            random_state=random_state,
            verbose=verbose,
            loss_function='MultiClass',  # 多元分類
            eval_metric='Accuracy',
            auto_class_weights='Balanced',  # 自動處理類別不平衡
            task_type='CPU'
        )
        
    def train(self, X_train: np.ndarray, y_train: np.ndarray,
             eval_set: Tuple[np.ndarray, np.ndarray] = None):
        """
        訓練 CatBoost 模型
        
        Args:
            X_train: 訓練特徵
            y_train: 訓練目標
            eval_set: 驗證集 (X_val, y_val)
        """
        print(f"\n正在訓練 {self.model_name} 模型...")
        print(f"訓練樣本數: {len(y_train)}")
        print(f"特徵數量: {X_train.shape[1]}")
        
        if eval_set is not None:
            self.model.fit(
                X_train, y_train,
                eval_set=eval_set,
                use_best_model=True,
                plot=False
            )
        else:
            self.model.fit(X_train, y_train)
        
        self.is_trained = True
        
        print(f"{self.model_name} 模型訓練完成！")


class ModelEnsemble:
    """模型集成類別"""
    
    def __init__(self):
        """初始化模型集成"""
        self.models = {}
        
    def add_model(self, name: str, model: AccidentSeverityModel):
        """
        添加模型到集成
        
        Args:
            name: 模型名稱
            model: 模型實例
        """
        self.models[name] = model
        
    def train_all(self, X_train: np.ndarray, y_train: np.ndarray):
        """
        訓練所有模型
        
        Args:
            X_train: 訓練特徵
            y_train: 訓練目標
        """
        for name, model in self.models.items():
            print(f"\n{'='*50}")
            print(f"訓練模型: {name}")
            print(f"{'='*50}")
            model.train(X_train, y_train)
    
    def predict_voting(self, X: np.ndarray, method: str = 'hard') -> np.ndarray:
        """
        使用投票法進行預測
        
        Args:
            X: 特徵矩陣
            method: 'hard' 為硬投票，'soft' 為軟投票（基於機率）
            
        Returns:
            預測結果
        """
        if method == 'hard':
            # 硬投票：多數決
            predictions = np.array([model.predict(X) for model in self.models.values()])
            # 對每個樣本取眾數
            final_predictions = np.apply_along_axis(
                lambda x: np.bincount(x).argmax(), 
                axis=0, 
                arr=predictions
            )
        else:
            # 軟投票：基於機率的平均
            proba_predictions = np.array([model.predict_proba(X) for model in self.models.values()])
            avg_proba = np.mean(proba_predictions, axis=0)
            final_predictions = np.argmax(avg_proba, axis=1)
        
        return final_predictions
    
    def get_model(self, name: str) -> AccidentSeverityModel:
        """
        獲取指定模型
        
        Args:
            name: 模型名稱
            
        Returns:
            模型實例
        """
        return self.models.get(name)


if __name__ == "__main__":
    # 測試模型模組
    print("機器學習模型模組已載入")
    
    # 創建示例資料
    np.random.seed(42)
    X_train = np.random.rand(1000, 11)
    y_train = np.random.randint(0, 3, 1000)
    X_test = np.random.rand(200, 11)
    
    # 測試隨機森林
    rf_model = RandomForestModel(n_estimators=100, random_state=42)
    rf_model.train(X_train, y_train)
    rf_predictions = rf_model.predict(X_test)
    print(f"\n隨機森林預測結果形狀: {rf_predictions.shape}")
    
    # 測試 CatBoost
    cb_model = CatBoostModel(iterations=100, random_state=42, verbose=50)
    cb_model.train(X_train, y_train)
    cb_predictions = cb_model.predict(X_test)
    print(f"\nCatBoost 預測結果形狀: {cb_predictions.shape}")
