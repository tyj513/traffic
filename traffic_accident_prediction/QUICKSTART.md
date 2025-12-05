# 快速啟動指南

## 🚀 5分鐘快速開始

### 步驟 1: 安裝相依套件 (1分鐘)

在 PowerShell 中執行：

```powershell
cd "c:\Users\USCC\Desktop\論文\traffic_accident_prediction"
pip install -r requirements.txt
```

### 步驟 2: 檢查資料 (1分鐘)

確認以下路徑存在資料檔案：
- `c:\Users\USCC\Desktop\論文\dataset_standardized\臺南市道路交通事故原因傷亡統計\`
- `c:\Users\USCC\Desktop\論文\dataset_standardized\臺南市道路交通事故當事者區分統計\`

每個目錄應該包含 JSON 檔案（如 `110_after.json`, `110_before.json` 等）

### 步驟 3: 執行主程式 (3分鐘)

```powershell
python main.py
```

完成！系統會自動執行所有實驗並生成結果。

---

## 📋 執行結果

執行完成後，您會在以下位置找到結果：

### 結果目錄結構
```
results/
├── oversampling/                    # 過採樣實驗結果
│   ├── RandomForest_confusion_matrix.png
│   ├── CatBoost_confusion_matrix.png
│   ├── RF_feature_importance.png
│   ├── CB_feature_importance.png
│   ├── model_comparison.png
│   ├── feature_importance_comparison.png
│   ├── model_comparison.csv
│   └── feature_importance_report.txt
├── undersampling/                   # 欠採樣實驗結果
│   └── (同上)
└── experiment_summary.csv          # 所有實驗結果總結
```

### 模型目錄結構
```
models/
├── rf_oversampling.pkl
├── catboost_oversampling.pkl
├── rf_undersampling.pkl
└── catboost_undersampling.pkl
```

---

## 💡 執行範例

如果只想測試特定功能，可以執行範例程式：

```powershell
python examples.py
```

然後選擇：
- `1` - 基本使用方法
- `2` - 比較多個模型
- `3` - 特徵重要性分析
- `4` - 使用欠採樣
- `5` - 交叉驗證
- `6` - 執行所有範例

---

## ⚙️ 自訂設定

### 修改實驗參數

編輯 `config/config.py`：

```python
# 只執行過採樣
EXPERIMENT_CONFIG = {
    'run_oversampling': True,
    'run_undersampling': False,  # 設為 False
    ...
}

# 減少訓練時間
RANDOM_FOREST_CONFIG = {
    'n_estimators': 50,  # 從 100 改為 50
    ...
}

CATBOOST_CONFIG = {
    'iterations': 500,  # 從 1000 改為 500
    ...
}
```

---

## 🎯 預期執行時間

| 步驟 | 預期時間 |
|-----|---------|
| 資料預處理 | 30 秒 |
| 過採樣 (SMOTE) | 1 分鐘 |
| Random Forest 訓練 | 2-3 分鐘 |
| CatBoost 訓練 | 5-10 分鐘 |
| 模型評估 | 30 秒 |
| 欠採樣 (Cluster Centroid) | 30 秒 |
| Random Forest 訓練 | 10 秒 |
| CatBoost 訓練 | 30 秒 |
| 模型評估 | 10 秒 |
| **總計** | **約 15-20 分鐘** |

---

## 🔍 驗證結果

### 檢查準確率

查看 `results/experiment_summary.csv`，應該看到類似以下結果：

| 採樣方法 | 模型 | 準確率 |
|---------|------|--------|
| Oversampling | RandomForest | ~86.84% |
| Oversampling | CatBoost | ~89.95% |
| Undersampling | RandomForest | ~97.69% |
| Undersampling | CatBoost | ~98.84% |

### 檢查特徵重要性

查看特徵重要性報告，應該發現：
1. **車種**是最重要的特徵
2. 過採樣中**年齡**、**性別**也很重要
3. 欠採樣中**天氣**、**地點**較為重要

---

## ⚠️ 常見問題

### Q: 執行時出現記憶體不足

**解決方案**：
1. 關閉其他應用程式
2. 減少 `n_estimators` 或 `iterations`
3. 只執行其中一種採樣方法

### Q: CatBoost 訓練速度太慢

**解決方案**：
```python
# 在 config.py 中修改
CATBOOST_CONFIG = {
    'iterations': 500,  # 減少迭代次數
    'verbose': 50,
    ...
}
```

### Q: 找不到資料檔案

**解決方案**：
檢查 `config/config.py` 中的路徑設定：
```python
CAUSE_INJURY_PATH = "正確的路徑"
PARTY_PATH = "正確的路徑"
```

### Q: 結果與論文不同

**可能原因**：
1. 資料年份不同（論文使用 108 年資料）
2. 資料預處理方式略有差異
3. 隨機種子不同
4. 參數設定不同

---

## 📊 進階使用

### 1. 使用自己的資料

修改 `src/data_preprocessing.py` 中的資料載入邏輯：

```python
def load_data(self, your_data_path: str):
    # 載入您的資料
    df = pd.read_csv(your_data_path)
    # 進行必要的轉換
    ...
```

### 2. 添加新特徵

在 `config/config.py` 中添加新特徵：

```python
FEATURE_NAMES = [
    'month', 'time', 'weather', ...,
    'your_new_feature'  # 添加新特徵
]
```

### 3. 調整評估指標

修改 `src/evaluation.py` 中的評估方法：

```python
def calculate_metrics(self, y_true, y_pred):
    # 添加自定義指標
    ...
```

---

## 🎓 學習路徑

1. **第一天**：執行 `main.py`，理解整體流程
2. **第二天**：執行 `examples.py`，學習各個模組用法
3. **第三天**：閱讀 `DOCUMENTATION.md`，深入理解實作細節
4. **第四天**：修改參數，觀察結果變化
5. **第五天**：嘗試改進模型或添加新功能

---

## 📞 需要幫助？

1. 查看 `DOCUMENTATION.md` 詳細說明
2. 檢查錯誤訊息並參考常見問題
3. 確認所有相依套件已正確安裝
4. 檢查資料格式是否正確

---

**祝您使用愉快！** 🎉
