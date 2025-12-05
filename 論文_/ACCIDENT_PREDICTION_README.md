# 交通事故嚴重性預測系統

## 專案簡介

本系統基於論文《數據不平衡下以機器學習方法預測交通事故嚴重性之分析》實作，使用臺南市交通事故公開資料，透過機器學習方法預測事故嚴重程度（死亡/受傷/未受傷）。

## 核心功能

1. **數據整合**: 合併「原因傷亡統計」和「當事者區分統計」兩類數據
2. **不平衡處理**: 
   - 過採樣 (SMOTE)
   - 欠採樣 (Cluster Centroids)
3. **機器學習模型**:
   - Random Forest (隨機森林)
   - CatBoost (梯度提升)
4. **模型評估**: 提供混淆矩陣、特徵重要性等視覺化分析

## 安裝步驟

### 1. 安裝必要套件

```powershell
pip install -r requirements_accident.txt
```

### 2. 驗證數據目錄結構

確保您的數據目錄結構如下:

```
dataset/
├── 臺南市道路交通事故原因傷亡統計/
│   ├── 110_before.json
│   ├── 110_after.json
│   ├── 111_before.json
│   ├── 111_after.json
│   └── ...
└── 臺南市道路交通事故當事者區分統計/
    ├── 110_before.json
    ├── 110_after.json
    ├── 111_before.json
    ├── 111_after.json
    └── ...
```

## 使用方法

### 基本執行

```powershell
cd c:\Users\USCC\Desktop\論文\code
python accident_severity_prediction.py
```

### 自訂參數使用

```python
from accident_severity_prediction import AccidentSeverityPredictor

# 創建預測器
predictor = AccidentSeverityPredictor(data_dir=r"c:\Users\USCC\Desktop\論文\dataset")

# 載入數據
predictor.load_data(years=['110', '111', '112', '113'])

# 合併與預處理
predictor.merge_and_preprocess()

# 創建特徵
predictor.create_features()

# 準備訓練/測試數據
predictor.prepare_data(test_size=0.25)

# 應用過採樣
X_train_over, y_train_over = predictor.apply_oversampling()

# 訓練模型
rf_model = predictor.train_random_forest(X_train_over, y_train_over)

# 評估模型
results = predictor.evaluate_model(rf_model, predictor.X_test, predictor.y_test)
```

## 特徵變數說明

| 變數名稱 | 說明 | 數值範圍 |
|---------|------|---------|
| month | 發生月份 | 1-12 |
| time | 發生時間(小時) | 0-23 |
| weather | 天氣(晴/陰/雨) | 1-3 |
| speed | 速限 | 0-100 |
| road_type | 事故位置類型 | 1-3 |
| sign | 號誌類型 | 1-4 |
| location | 地點(都市/鄉村) | 1-2 |
| reason | 肇事原因類別 | 1-10 |
| gender | 性別 | 1-2 |
| age | 年齡 | 0-120 |
| vehicle | 車種類別 | 1-4 |

## 輸出結果

執行完成後會產生以下檔案:

1. **混淆矩陣圖片**:
   - `confusion_matrix_過採樣_RandomForest.png`
   - `confusion_matrix_過採樣_CatBoost.png`
   - `confusion_matrix_欠採樣_RandomForest.png`
   - `confusion_matrix_欠採樣_CatBoost.png`

2. **特徵重要性圖片**:
   - `feature_importance_過採樣_RandomForest.png`
   - `feature_importance_過採樣_CatBoost.png`
   - `feature_importance_欠採樣_RandomForest.png`
   - `feature_importance_欠採樣_CatBoost.png`

3. **結果統計表**:
   - `model_comparison_results.csv`

## 評估指標

- **Accuracy** (準確率): 整體預測正確的比例
- **Precision** (精確率): 預測為正例中實際為正例的比例
- **Recall** (召回率): 實際正例中被正確預測的比例
- **F-measure** (F1分數): Precision 和 Recall 的調和平均

## 預期結果

根據論文研究結果:

| 模型 | 採樣方法 | 準確率 |
|-----|---------|--------|
| Random Forest | 過採樣 | ~86.84% |
| CatBoost | 過採樣 | ~89.95% |
| Random Forest | 欠採樣 | ~97.69% |
| CatBoost | 欠採樣 | ~98.84% |

## 注意事項

1. **數據量**: 欠採樣會大幅減少訓練樣本數，可能影響泛化能力
2. **計算資源**: CatBoost 模型訓練較耗時，建議在性能較好的電腦執行
3. **中文顯示**: 如圖表中文顯示異常，請確認已安裝「Microsoft JhengHei」字體

## 常見問題

### Q1: ImportError: No module named 'catboost'
A: 執行 `pip install catboost`，或程式會自動跳過 CatBoost 只使用 Random Forest

### Q2: 圖表中文顯示為方塊
A: 修改程式碼中的字體設定:
```python
plt.rcParams['font.sans-serif'] = ['SimHei']  # 改為其他中文字體
```

### Q3: 記憶體不足
A: 減少載入的年份數量或調整測試集比例

## 進階應用

### 1. 調整模型參數

```python
# Random Forest
rf_model = RandomForestClassifier(
    n_estimators=200,      # 樹的數量
    max_depth=30,          # 最大深度
    min_samples_split=10,  # 分裂最小樣本數
    random_state=42
)

# CatBoost
cb_model = CatBoostClassifier(
    iterations=500,        # 迭代次數
    depth=8,              # 深度
    learning_rate=0.05,   # 學習率
    verbose=False
)
```

### 2. 自訂特徵組合

```python
# 只使用部分特徵
feature_cols = ['vehicle', 'age', 'gender', 'weather', 'time']
X = predictor.df_features[feature_cols]
```

### 3. 預測新數據

```python
# 準備新數據
new_data = pd.DataFrame({
    'month': [6],
    'time': [14],
    'weather': [1],
    'speed': [40],
    'road_type': [1],
    'sign': [2],
    'location': [1],
    'reason': [6],
    'gender': [1],
    'age': [35],
    'vehicle': [2]
})

# 預測
prediction = rf_model.predict(new_data)
print(f"預測結果: {prediction[0]}")  # 1=死亡, 2=受傷, 3=未受傷
```

## 參考文獻

胡大瀛、李岳洪 (2021)。數據不平衡下以機器學習方法預測交通事故嚴重性之分析。運輸計劃季刊，51(4)，275-299。

## 授權與聲明

本程式僅供學術研究使用，使用的臺南市交通事故數據來自臺南市政府公開資料平台。
