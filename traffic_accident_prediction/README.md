# 交通事故嚴重性預測系統

基於機器學習方法預測交通事故嚴重性的完整實作，處理不平衡資料並使用集成學習模型。

## 📋 專案簡介

本專案實作了論文《數據不平衡下以機器學習方法預測交通事故嚴重性之分析》中的完整研究架構，包括：

- ✅ 資料預處理（資料合併、清洗、編碼）
- ✅ 不平衡資料處理（SMOTE 過採樣、Cluster Centroid 欠採樣）
- ✅ 機器學習模型（Random Forest、CatBoost）
- ✅ 模型評估（混淆矩陣、準確率、精確率、召回率、F-measure）
- ✅ 特徵重要性分析
- ✅ 結果視覺化

## 🏗️ 專案結構

```
traffic_accident_prediction/
├── config/
│   └── config.py              # 配置文件（參數設定）
├── src/
│   ├── data_preprocessing.py  # 資料預處理模組
│   ├── resampling.py          # 資料重採樣模組
│   ├── models.py              # 機器學習模型模組
│   ├── evaluation.py          # 模型評估模組
│   └── feature_analysis.py    # 特徵重要性分析模組
├── models/                    # 儲存訓練好的模型
├── results/                   # 儲存實驗結果
│   ├── oversampling/         # 過採樣實驗結果
│   └── undersampling/        # 欠採樣實驗結果
├── main.py                   # 主執行程式
├── requirements.txt          # 相依套件清單
└── README.md                # 本說明文件
```

## 🚀 快速開始

### 1. 安裝相依套件

```powershell
pip install -r requirements.txt
```

### 2. 準備資料

確保資料位於以下路徑：
- `dataset_standardized/臺南市道路交通事故原因傷亡統計/`
- `dataset_standardized/臺南市道路交通事故當事者區分統計/`

### 3. 執行主程式

```powershell
python main.py
```

## 📊 實驗流程

本系統執行以下步驟：

### 步驟 1: 資料預處理
- 載入原因傷亡統計和當事者區分統計資料
- 根據案件編號合併兩個資料集
- 清洗資料（移除遺漏值和異常值）
- 編碼變數（將類別變數轉換為數值）

### 步驟 2: 資料重採樣
- **過採樣 (SMOTE)**: 合成少數類樣本，平衡資料
- **欠採樣 (Cluster Centroid)**: 刪除多數類樣本，平衡資料

### 步驟 3: 模型訓練
- **Random Forest**: 基於 Bagging 的集成學習
- **CatBoost**: 基於 Boosting 的集成學習

### 步驟 4: 模型評估
- 計算混淆矩陣
- 計算評估指標（準確率、精確率、召回率、F-measure）
- 生成分類報告

### 步驟 5: 特徵重要性分析
- 提取特徵重要性
- 繪製特徵重要性圖
- 比較不同模型的特徵重要性

## 📈 預期結果

根據論文研究，應達到以下準確率：

| 採樣方法 | Random Forest | CatBoost |
|---------|--------------|----------|
| 過採樣 (SMOTE) | 86.84% | 89.95% |
| 欠採樣 (Cluster Centroid) | 97.69% | 98.84% |

### 重要發現：
1. **車種**是所有模型中最重要的預測特徵
2. 過採樣模型中，**年齡**和**性別**也是重要特徵
3. 欠採樣模型中，**天氣**和**地點**較為重要
4. **CatBoost** 在兩種採樣方法下均優於 Random Forest

## 🔧 配置說明

可在 `config/config.py` 中調整以下參數：

### 資料預處理參數
```python
DATA_CONFIG = {
    'test_size': 0.25,      # 測試集比例
    'random_state': 42,     # 隨機種子
}
```

### Random Forest 參數
```python
RANDOM_FOREST_CONFIG = {
    'n_estimators': 100,     # 決策樹數量
    'max_depth': None,       # 樹的最大深度
    'min_samples_split': 2,  # 分裂所需最小樣本數
}
```

### CatBoost 參數
```python
CATBOOST_CONFIG = {
    'iterations': 1000,      # 迭代次數
    'learning_rate': 0.03,   # 學習率
    'depth': 6,              # 樹的深度
}
```

## 📁 輸出結果

執行完成後，系統會生成以下輸出：

### 結果目錄 (`results/`)
- `oversampling/`
  - 混淆矩陣圖 (PNG)
  - 特徵重要性圖 (PNG)
  - 模型比較圖 (PNG)
  - 分類報告 (TXT)
  - 模型比較表 (CSV)
- `undersampling/`
  - （同上）
- `experiment_summary.csv` - 所有實驗結果總結

### 模型目錄 (`models/`)
- `rf_oversampling.pkl` - Random Forest (過採樣)
- `catboost_oversampling.pkl` - CatBoost (過採樣)
- `rf_undersampling.pkl` - Random Forest (欠採樣)
- `catboost_undersampling.pkl` - CatBoost (欠採樣)

## 🔬 研究方法

### 集成學習 (Ensemble Learning)

本專案採用兩種集成學習方法：

#### 1. Random Forest (隨機森林)
- 基於 **Bagging** 策略
- 建立多個決策樹並進行投票
- 每棵樹訓練時使用隨機樣本和隨機特徵
- 降低過擬合風險

#### 2. CatBoost
- 基於 **Boosting** 策略
- 序列式訓練，每棵樹學習前一棵樹的錯誤
- 特別適合處理類別特徵
- 自動處理類別不平衡

### 重採樣方法

#### SMOTE (Synthetic Minority Over-sampling Technique)
- 在少數類樣本之間進行插值
- 合成新樣本，避免簡單複製
- 減少過擬合風險

#### Cluster Centroid
- 使用聚類找到多數類的中心點
- 刪除不重要的樣本
- 保持原始資料樣態

## 📝 變數說明

### 特徵變數 (11個)
| 變數名稱 | 說明 | 取值範圍 |
|---------|------|---------|
| month | 月份 | 1-12 |
| time | 時間 | 0-24 |
| weather | 天氣 | 1=晴, 2=陰, 3=雨 |
| speed | 速限 | 0-100 |
| road_type | 道路類型 | 1=交叉路口, 2=路段, 3=其他 |
| sign | 號誌類型 | 1-4 |
| location | 地點 | 1=都市, 2=鄉村 |
| reason | 肇事原因 | 1-10 (10大類) |
| gender | 性別 | 1=男, 2=女 |
| age | 年齡 | 1-117 |
| vehicle | 車種 | 1=小客貨車, 2=機車, 3=行人, 4=其他 |

### 目標變數
- **injury**: 受傷程度 (1=死亡, 2=受傷, 3=未受傷)

## 🎯 應用場景

本系統的預測結果可應用於：

1. **自駕車系統**: 預測潛在事故嚴重性，提前採取迴避措施
2. **交通管理部門**: 制定交通安全策略的參考依據
3. **保險公司**: 評估客戶風險，確定保費
4. **醫療機構**: 預測事故嚴重性，安排急診資源

## ⚠️ 注意事項

1. 資料必須是 JSON 格式，且包含論文中定義的欄位
2. 建議使用 Python 3.8 或以上版本
3. 首次執行時，CatBoost 可能需要較長時間訓練
4. 確保有足夠的記憶體（建議 8GB 以上）
5. 結果可能因資料特性而與論文略有差異

## 🐛 疑難排解

### 問題：找不到資料檔案
**解決方案**: 檢查 `config/config.py` 中的路徑設定是否正確

### 問題：記憶體不足
**解決方案**: 減少 `n_estimators` 或 `iterations` 參數

### 問題：訓練時間過長
**解決方案**: 
- 減少 CatBoost 的 `iterations` 參數
- 設定 `verbose` 參數來監控進度

## 📚 參考文獻

本專案實作基於以下論文：
- 數據不平衡下以機器學習方法預測交通事故嚴重性之分析
- 運輸計劃季刊 第五十一卷 第四期 民國一一一年十二月

## 👥 貢獻者

- 論文作者：成功大學交通管理學系

## 📄 授權

本專案僅供學術研究使用。

## 📧 聯絡方式

如有問題或建議，歡迎提出 Issue。

---

**最後更新**: 2025年12月6日
