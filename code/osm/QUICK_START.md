# 台南 OSM 圓環查詢 - 快速開始

## 📦 已提供的檔案

1. **quick_demo.py** - 快速示範程式(推薦先執行這個!)
2. **osm_tainan_analysis.py** - 基礎版完整分析
3. **osm_tainan_advanced.py** - 進階版完整分析  
4. **setup_and_run.sh** - 環境安裝腳本
5. **README.md** - 完整說明文件

## 🚀 立即開始 (三步驟)

### Step 1: 安裝環境

```bash
bash setup_and_run.sh
```

或手動安裝:
```bash
pip install osmnx geopandas pandas matplotlib
```

### Step 2: 執行快速示範

```bash
python quick_demo.py
```

這個程式會:
- 下載台南市 OSM 道路資料
- 搜尋所有標記為 `roundabout` 的道路
- 顯示詳細資訊
- 儲存為 CSV 檔案

### Step 3: 查看結果

執行完成後會產生:
- `tainan_roundabouts_demo.csv` - 圓環資料表

## 📊 輸出範例

程式會輸出類似以下資訊:

```
找到 X 個圓環路段!

圓環 #1
  OSM ID: 123456789
  名稱: 民生綠園圓環
  道路類型: tertiary
  長度: 234.56 公尺
  車道數: 2
  單行道: 是
  坐標範圍:
    經度: 120.123456 ~ 120.123789
    緯度: 23.123456 ~ 23.123789
```

## 🔍 進階分析

如果想要更詳細的分析,可以執行:

### 基礎版分析
```bash
python osm_tainan_analysis.py
```

**功能:**
- 圓環辨識
- 路口分類 (T字路口、十字路口等)
- 道路類型統計
- 車道數分析
- 生成視覺化地圖

**輸出:**
- tainan_roundabouts.csv
- tainan_junctions.csv
- tainan_road_network.png
- tainan_roundabouts_map.png

### 進階版分析
```bash
python osm_tainan_advanced.py
```

**功能:**
- 完整 OSM 標籤提取 (20+ 個標籤)
- 特殊道路辨識 (橋樑、隧道、單行道、自行車道等)
- 道路等級階層分析
- 詳細路口特徵標記
- 多圖表視覺化

**輸出:**
- tainan_roundabouts_detail.csv
- tainan_junctions_features.csv
- tainan_roads_features.csv
- tainan_special_features_stats.csv
- tainan_special_features_map.png

## 💡 常見問題

### Q: 找不到圓環?

可能原因:
1. 台南市區較少使用圓環設計
2. OSM 資料尚未標記
3. 可以嘗試其他城市: 修改程式中的 `"Tainan City, Taiwan"` 為其他城市名

### Q: 下載很慢?

- 首次下載需要時間 (約 1-3 分鐘)
- 之後會使用快取,速度會快很多
- 需要穩定的網路連線

### Q: 記憶體不足?

- 使用 `quick_demo.py` (資料量較小)
- 或縮小分析範圍

## 🎯 自訂分析

### 分析其他城市

修改程式中的城市名稱:

```python
# 台北
G = ox.graph_from_place("Taipei, Taiwan", network_type='drive')

# 高雄
G = ox.graph_from_place("Kaohsiung, Taiwan", network_type='drive')

# 台中
G = ox.graph_from_place("Taichung, Taiwan", network_type='drive')
```

### 查詢特定類型道路

```python
# 找出所有橋樑
bridges = edges[edges['bridge'].notna()]

# 找出所有隧道
tunnels = edges[edges['tunnel'].notna()]

# 找出所有單行道
oneways = edges[edges['oneway'] == True]

# 找出 4 車道以上道路
wide_roads = edges[edges['lanes'] >= '4']
```

### 匯出為其他格式

```python
# 匯出為 GeoJSON
import geopandas as gpd
gdf = gpd.GeoDataFrame(roundabouts, geometry='geometry')
gdf.to_file('roundabouts.geojson', driver='GeoJSON')

# 匯出為 Shapefile
gdf.to_file('roundabouts.shp')
```

## 📚 相關資源

- [OSMnx 官方文件](https://osmnx.readthedocs.io/)
- [OpenStreetMap 台灣](https://www.openstreetmap.org/#map=7/23.5/121)
- [OSM Wiki - 道路標籤](https://wiki.openstreetmap.org/wiki/Key:highway)
- [OSM Wiki - Junction標籤](https://wiki.openstreetmap.org/wiki/Tag:junction=roundabout)

## 🤝 貢獻 OSM 資料

如果發現資料不完整,歡迎到 [OpenStreetMap](https://www.openstreetmap.org) 貢獻資料!

## 📝 授權

程式碼: MIT License  
OSM 資料: ODbL License

---

**提示:** 建議先執行 `quick_demo.py` 熟悉流程後,再執行完整版分析!
