# 專案說明文件

## 📁 檔案結構說明

### 核心模組 (src/)

#### 1. data_preprocessing.py
**功能**: 資料預處理
- `DataPreprocessor` 類別：處理臺南市交通事故資料
- 主要方法：
  - `load_data()`: 載入原因傷亡統計和當事者區分統計資料
  - `clean_data()`: 清洗資料，移除遺漏值和異常值
  - `encode_variables()`: 編碼變數，將類別變數轉換為數值
  - `prepare_data()`: 完整的資料準備流程

#### 2. resampling.py
**功能**: 資料重採樣
- `DataResampler` 類別：處理不平衡資料
- 主要方法：
  - `apply_smote()`: 應用 SMOTE 過採樣
  - `apply_cluster_centroids()`: 應用 Cluster Centroid 欠採樣
  - `split_data()`: 切分訓練集和測試集
  - `prepare_oversampled_data()`: 準備過採樣資料
  - `prepare_undersampled_data()`: 準備欠採樣資料
- `HybridResampler` 類別：混合重採樣器

#### 3. models.py
**功能**: 機器學習模型
- `AccidentSeverityModel` 基類：模型基礎類別
- `RandomForestModel` 類別：隨機森林模型
  - 基於 Bagging 的集成學習
  - 參數：`n_estimators`, `max_depth`, `min_samples_split`
- `CatBoostModel` 類別：CatBoost 模型
  - 基於 Boosting 的集成學習
  - 參數：`iterations`, `learning_rate`, `depth`
- `ModelEnsemble` 類別：模型集成

#### 4. evaluation.py
**功能**: 模型評估
- `ModelEvaluator` 類別：評估模型性能
- 主要方法：
  - `calculate_confusion_matrix()`: 計算混淆矩陣
  - `plot_confusion_matrix()`: 繪製混淆矩陣
  - `calculate_metrics()`: 計算評估指標
  - `evaluate_model()`: 完整的模型評估流程
  - `compare_models()`: 比較多個模型

#### 5. feature_analysis.py
**功能**: 特徵重要性分析
- `FeatureAnalyzer` 類別：分析特徵重要性
- 主要方法：
  - `get_feature_importance()`: 獲取特徵重要性
  - `plot_feature_importance()`: 繪製特徵重要性圖
  - `compare_feature_importance()`: 比較不同模型的特徵重要性
  - `generate_feature_report()`: 生成特徵重要性報告

### 配置文件 (config/)

#### config.py
**功能**: 專案配置
- 資料路徑設定
- 模型參數設定
- 實驗參數設定
- 視覺化參數設定

### 主程式

#### main.py
**功能**: 主執行程式
- 執行完整的實驗流程
- 包含過採樣和欠採樣兩種實驗
- 訓練和評估 Random Forest 和 CatBoost 模型
- 生成所有結果和報告

#### examples.py
**功能**: 使用範例
- 5 個完整的使用範例
- 展示各種功能的用法
- 適合學習和測試

## 🔄 資料流程

```
原始資料 (JSON)
    ↓
資料預處理 (data_preprocessing.py)
    ├─ 資料合併
    ├─ 資料清洗
    └─ 變數編碼
    ↓
資料重採樣 (resampling.py)
    ├─ SMOTE 過採樣
    └─ Cluster Centroid 欠採樣
    ↓
模型訓練 (models.py)
    ├─ Random Forest
    └─ CatBoost
    ↓
模型評估 (evaluation.py)
    ├─ 混淆矩陣
    ├─ 準確率、精確率、召回率、F-measure
    └─ 分類報告
    ↓
特徵分析 (feature_analysis.py)
    ├─ 特徵重要性
    └─ 特徵比較
    ↓
結果輸出
```

## 📊 評估指標說明

### 1. 準確率 (Accuracy)
- 定義：正確預測的比例
- 計算：(TP + TN) / (TP + TN + FP + FN)
- 適用於整體性能評估

### 2. 精確率 (Precision)
- 定義：在預測為正的樣本中，實際為正的比例
- 計算：TP / (TP + FP)
- 巨觀平均：對每個類別計算後取平均

### 3. 召回率 (Recall)
- 定義：在實際為正的樣本中，正確預測為正的比例
- 計算：TP / (TP + FN)
- 巨觀平均：對每個類別計算後取平均

### 4. F-measure (F1-Score)
- 定義：精確率和召回率的調和平均
- 計算：2 × (Precision × Recall) / (Precision + Recall)
- 綜合評估模型性能

## 🎯 實驗參數調整建議

### 提高準確率
1. 增加 `n_estimators` (Random Forest) 或 `iterations` (CatBoost)
2. 調整 `max_depth` 或 `depth` 參數
3. 使用混合採樣方法
4. 增加特徵工程

### 減少訓練時間
1. 減少 `n_estimators` 或 `iterations`
2. 減少 `max_depth` 或 `depth`
3. 使用較小的訓練集
4. 關閉交叉驗證

### 處理過擬合
1. 減少 `max_depth` 或 `depth`
2. 增加 `min_samples_split` 和 `min_samples_leaf`
3. 使用更多訓練資料
4. 增加正規化

## 📈 結果解讀

### 混淆矩陣
- 對角線：正確分類的樣本數
- 非對角線：錯誤分類的樣本數
- 顏色深淺：樣本數量多寡

### 特徵重要性
- 數值越高：特徵越重要
- 排名前幾位：關鍵預測因子
- 可用於特徵選擇和解釋模型

### 模型比較
- 比較不同模型在同一資料集上的表現
- 比較同一模型在不同採樣方法下的表現
- 選擇最佳模型和參數組合

## 🔧 常見問題

### Q1: 如何修改資料路徑？
A: 編輯 `config/config.py` 中的 `CAUSE_INJURY_PATH` 和 `PARTY_PATH`

### Q2: 如何調整模型參數？
A: 編輯 `config/config.py` 中的 `RANDOM_FOREST_CONFIG` 或 `CATBOOST_CONFIG`

### Q3: 如何只執行其中一種採樣方法？
A: 編輯 `config/config.py` 中的 `EXPERIMENT_CONFIG`，設定 `run_oversampling` 或 `run_undersampling` 為 `False`

### Q4: 如何儲存訓練好的模型？
A: 模型會自動儲存至 `models/` 目錄，可在 `EXPERIMENT_CONFIG` 中設定 `save_models`

### Q5: 結果檔案在哪裡？
A: 所有結果儲存在 `results/` 目錄下，分為 `oversampling/` 和 `undersampling/` 兩個子目錄

## 📚 延伸閱讀

### 相關論文
1. Chawla et al. (2002) - SMOTE: Synthetic Minority Over-sampling Technique
2. Breiman (2001) - Random Forests
3. Prokhorenkova et al. (2018) - CatBoost

### 相關套件文件
- scikit-learn: https://scikit-learn.org/
- imbalanced-learn: https://imbalanced-learn.org/
- CatBoost: https://catboost.ai/

## 🎓 學習建議

1. **初學者**：先執行 `examples.py` 中的範例，理解基本流程
2. **進階者**：修改 `config.py` 中的參數，觀察結果變化
3. **研究者**：閱讀原始論文，理解理論基礎，並嘗試改進模型

## 📝 版本更新

### v1.0.0 (2025-12-06)
- 初始版本發布
- 實作完整的論文架構
- 包含過採樣和欠採樣兩種方法
- 實作 Random Forest 和 CatBoost 兩種模型
- 完整的評估和視覺化功能
