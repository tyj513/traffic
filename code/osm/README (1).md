# 台南市 OpenStreetMap 圖資分析

## 專案簡介

此專案使用 `osmnx` 套件從 OpenStreetMap 下載台南市的道路網絡圖資,並進行以下分析:

1. **道路特徵提取**: `highway` (道路類型), `lanes` (車道數), `junction` (路口類型)
2. **圓環辨識**: 自動找出所有標記為 `roundabout` 的道路
3. **路口分類**: 根據節點度數自動分類 T字路口、十字路口等
4. **特殊道路標記**: 橋樑、隧道、單行道、自行車道等

## 檔案說明

### 程式檔案

1. **osm_tainan_analysis.py** (基礎版)
   - 下載台南市道路網絡
   - 找出所有圓環
   - 分析路口特徵
   - 道路類型統計
   - 生成視覺化地圖

2. **osm_tainan_advanced.py** (進階版)
   - 完整 OSM 標籤提取
   - 詳細路口分類
   - 特殊道路特徵辨識
   - 道路等級階層分析
   - 車道數分布分析
   - 多圖表視覺化

3. **setup_and_run.sh**
   - 自動安裝環境
   - 執行指引

## 安裝環境

### 方法一: 使用安裝腳本

```bash
bash setup_and_run.sh
```

### 方法二: 手動安裝

```bash
pip install osmnx geopandas pandas matplotlib shapely networkx
```

## 執行程式

### 基礎版 (推薦新手)

```bash
python osm_tainan_analysis.py
```

**輸出檔案:**
- `tainan_roundabouts.csv` - 圓環資料
- `tainan_junctions.csv` - 路口資料
- `tainan_osm_summary.csv` - 統計摘要
- `tainan_road_network.png` - 道路網絡地圖
- `tainan_roundabouts_map.png` - 圓環分布地圖

### 進階版 (完整分析)

```bash
python osm_tainan_advanced.py
```

**輸出檔案:**
- `tainan_roundabouts_detail.csv` - 圓環詳細資料
- `tainan_junctions_features.csv` - 路口特徵資料
- `tainan_roads_features.csv` - 道路特徵資料
- `tainan_special_features_stats.csv` - 特殊道路統計
- `tainan_special_features_map.png` - 特殊道路視覺化

## 主要功能

### 1. 圓環辨識

程式會自動尋找 OSM 中標記為 `junction=roundabout` 的道路段,並提供:
- OSM ID
- 名稱
- 道路類型
- 長度
- 車道數

**範例輸出:**
```
找到 X 個圓環路段

圓環詳細資訊:
圓環 1:
  OSM ID: 123456789
  名稱: 民生綠園圓環
  道路類型: tertiary
  長度: 234.56 公尺
  車道數: 2
```

### 2. 路口分類

根據節點的度數(連接道路數)自動分類:
- `degree = 3`: T字路口
- `degree = 4`: 十字路口
- `degree >= 5`: 多叉路口

### 3. OSM 標籤提取

程式會提取以下 OSM 標籤:
- `highway`: 道路類型 (motorway, primary, secondary, residential...)
- `lanes`: 車道數
- `maxspeed`: 速限
- `oneway`: 是否單行道
- `junction`: 路口類型 (roundabout...)
- `bridge`: 是否為橋樑
- `tunnel`: 是否為隧道
- `surface`: 路面材質
- `lit`: 是否有照明
- `sidewalk`: 是否有人行道
- `cycleway`: 是否有自行車道

### 4. 道路統計分析

程式會統計:
- 各類型道路的數量
- 各類型道路的總長度
- 車道數分布
- 特殊道路數量 (圓環、橋樑、隧道等)

## 輸出資料格式

### 圓環資料 (CSV)

| 欄位 | 說明 |
|------|------|
| osmid | OpenStreetMap ID |
| name | 道路名稱 |
| highway | 道路類型 |
| lanes | 車道數 |
| length | 長度 (公尺) |
| maxspeed | 速限 |

### 路口資料 (CSV)

| 欄位 | 說明 |
|------|------|
| node_id | 節點 ID |
| lon | 經度 |
| lat | 緯度 |
| degree | 度數 (連接道路數) |
| junction_type | 路口類型 |
| near_roundabout | 是否靠近圓環 |

### 道路特徵資料 (CSV)

| 欄位 | 說明 |
|------|------|
| osmid | OpenStreetMap ID |
| name | 道路名稱 |
| highway | 道路類型 |
| lanes | 車道數 |
| maxspeed | 速限 |
| junction | 路口類型 |
| bridge | 是否為橋樑 |
| tunnel | 是否為隧道 |
| surface | 路面材質 |
| length | 長度 (公尺) |

## 進階應用

### 自訂分析區域

```python
# 修改 place_name 參數
G = ox.graph_from_place("Taipei, Taiwan", network_type='drive')
```

### 匯出為 GeoJSON

```python
# 在程式中加入
import geopandas as gpd

# 匯出圓環為 GeoJSON
roundabouts_gdf = gpd.GeoDataFrame(roundabouts, geometry='geometry')
roundabouts_gdf.to_file('roundabouts.geojson', driver='GeoJSON')
```

### 客製化過濾條件

```python
# 找出速限 >= 60 的道路
high_speed_roads = edges_df[edges_df['maxspeed'].astype(float) >= 60]

# 找出 4 車道以上的道路
wide_roads = edges_df[edges_df['lanes'].astype(int) >= 4]
```

## 注意事項

1. **首次執行較慢**: OSM 資料下載需要時間,請耐心等候
2. **網路連線**: 需要穩定的網路連線才能下載 OSM 資料
3. **資料快取**: osmnx 會自動快取下載的資料,重複執行會更快
4. **記憶體使用**: 大範圍分析可能需要較多記憶體

## 常見問題

### Q: 為什麼找不到圓環?

A: 可能原因:
1. 該地區 OSM 資料中沒有標記為 `roundabout` 的道路
2. 資料尚未更新到最新狀態
3. 可以到 [OpenStreetMap](https://www.openstreetmap.org) 確認資料

### Q: 車道數資料為何很少?

A: OSM 是社群協作資料,部分道路可能沒有標記車道數。可以:
1. 自行到 OSM 網站貢獻資料
2. 使用其他方法推估車道數

### Q: 如何分析其他城市?

A: 修改程式中的 `place_name`:
```python
place_name = "Kaohsiung, Taiwan"  # 高雄
place_name = "Taipei, Taiwan"     # 台北
```

## 參考資源

- [OSMnx Documentation](https://osmnx.readthedocs.io/)
- [OpenStreetMap Wiki](https://wiki.openstreetmap.org/)
- [OSM Tag Info](https://taginfo.openstreetmap.org/)
- [GeoPandas Documentation](https://geopandas.org/)

## 授權

本程式碼採用 MIT License

OpenStreetMap 資料使用 [ODbL 授權](https://www.openstreetmap.org/copyright)

## 作者

Created for OSM data analysis in Tainan, Taiwan
