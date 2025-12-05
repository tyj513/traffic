#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
快速示範: 從 OSM 找出台南的圓環
"""

import osmnx as ox
import pandas as pd
import warnings
warnings.filterwarnings('ignore')

print("=" * 80)
print("台南市圓環快速查詢示範")
print("=" * 80)

# 設定
ox.settings.log_console = False
ox.settings.use_cache = True

print("\n正在下載台南市道路網絡...")
print("(首次執行需要較長時間,請稍候...)")

# 下載台南市的道路網絡
# 使用較小的區域來加快速度
try:
    G = ox.graph_from_place("Tainan City, Taiwan", network_type='drive')
    
    print(f"✓ 下載完成! 節點數: {len(G.nodes)}, 道路數: {len(G.edges)}")
    
    # 轉換為 GeoDataFrame
    nodes, edges = ox.graph_to_gdfs(G)
    
    print("\n正在搜尋圓環...")
    
    # 找出所有圓環
    roundabouts = edges[edges['junction'] == 'roundabout'].copy()
    
    print(f"\n找到 {len(roundabouts)} 個圓環路段!")
    
    if len(roundabouts) > 0:
        print("\n" + "=" * 80)
        print("圓環詳細資訊:")
        print("=" * 80)
        
        for i, (idx, row) in enumerate(roundabouts.iterrows(), 1):
            print(f"\n圓環 #{i}")
            print(f"  OSM ID: {row.get('osmid', 'N/A')}")
            print(f"  名稱: {row.get('name', '未命名')}")
            print(f"  道路類型: {row.get('highway', 'N/A')}")
            print(f"  長度: {row.get('length', 0):.2f} 公尺")
            print(f"  車道數: {row.get('lanes', 'N/A')}")
            print(f"  單行道: {'是' if row.get('oneway', False) else '否'}")
            print(f"  坐標範圍:")
            geom = row['geometry']
            x, y = geom.xy
            print(f"    經度: {min(x):.6f} ~ {max(x):.6f}")
            print(f"    緯度: {min(y):.6f} ~ {max(y):.6f}")
        
        # 儲存為 CSV
        export_data = []
        for idx, row in roundabouts.iterrows():
            geom = row['geometry']
            x, y = geom.xy
            export_data.append({
                'osmid': row.get('osmid', 'N/A'),
                'name': row.get('name', '未命名'),
                'highway': row.get('highway', 'N/A'),
                'length_m': round(row.get('length', 0), 2),
                'lanes': row.get('lanes', 'N/A'),
                'oneway': row.get('oneway', False),
                'lon_min': round(min(x), 6),
                'lon_max': round(max(x), 6),
                'lat_min': round(min(y), 6),
                'lat_max': round(max(y), 6)
            })
        
        export_df = pd.DataFrame(export_data)
        export_df.to_csv('/mnt/user-data/outputs/tainan_roundabouts_demo.csv',
                        index=False, encoding='utf-8-sig')
        
        print("\n" + "=" * 80)
        print("✓ 圓環資料已儲存至: tainan_roundabouts_demo.csv")
        print("=" * 80)
        
        # 顯示統計
        print("\n圓環統計:")
        print(f"  總數量: {len(roundabouts)}")
        print(f"  總長度: {roundabouts['length'].sum():.2f} 公尺")
        print(f"  平均長度: {roundabouts['length'].mean():.2f} 公尺")
        
        # 道路類型分布
        if roundabouts['highway'].notna().any():
            print(f"\n道路類型分布:")
            highway_counts = roundabouts['highway'].value_counts()
            for hw_type, count in highway_counts.items():
                print(f"    {hw_type}: {count} 個")
    
    else:
        print("\n在台南市的 OSM 資料中沒有找到標記為 'roundabout' 的道路")
        print("這可能表示:")
        print("  1. 台南市較少使用圓環設計")
        print("  2. OSM 資料中尚未標記圓環")
        print("  3. 圓環使用其他標籤標記")
    
    print("\n" + "=" * 80)
    print("分析完成!")
    print("=" * 80)
    
except Exception as e:
    print(f"\n發生錯誤: {e}")
    print("\n可能的原因:")
    print("  1. 網路連線問題")
    print("  2. OSM 伺服器暫時無法連線")
    print("  3. 地名拼寫錯誤")
    print("\n建議: 請確認網路連線後重試")
