#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
台南市 OpenStreetMap 圖資分析
使用 osmnx 提取道路網絡並標記路口特徵
"""

import osmnx as ox
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib import font_manager
import warnings
warnings.filterwarnings('ignore')

# 設定中文字體
plt.rcParams['font.sans-serif'] = ['Microsoft JhengHei', 'Arial Unicode MS', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

def download_tainan_road_network():
    """下載台南市道路網絡"""
    print("正在下載台南市道路網絡...")
    
    # 使用地名下載
    place_name = "Tainan, Taiwan"
    
    # 下載道路網絡 (包含所有屬性)
    G = ox.graph_from_place(place_name, network_type='drive')
    
    print(f"下載完成! 節點數: {len(G.nodes)}, 邊數: {len(G.edges)}")
    
    return G

def extract_road_features(G):
    """提取道路特徵資訊"""
    print("\n提取道路特徵...")
    
    # 將圖轉換為 GeoDataFrame
    nodes, edges = ox.graph_to_gdfs(G)
    
    # 建立道路特徵 DataFrame
    road_features = []
    
    for idx, edge in edges.iterrows():
        u, v, key = idx
        
        feature = {
            'u': u,
            'v': v,
            'key': key,
            'osmid': edge.get('osmid', None),
            'name': edge.get('name', 'Unknown'),
            'highway': edge.get('highway', None),
            'lanes': edge.get('lanes', None),
            'maxspeed': edge.get('maxspeed', None),
            'length': edge.get('length', None),
            'oneway': edge.get('oneway', False),
            'junction': edge.get('junction', None),
            'geometry': edge['geometry']
        }
        
        road_features.append(feature)
    
    roads_df = pd.DataFrame(road_features)
    print(f"總道路數: {len(roads_df)}")
    
    return roads_df, edges

def find_roundabouts(roads_df):
    """找出所有圓環 (roundabout)"""
    print("\n尋找圓環...")
    
    # 篩選 junction='roundabout' 的道路
    roundabouts = roads_df[roads_df['junction'] == 'roundabout'].copy()
    
    print(f"找到 {len(roundabouts)} 個圓環路段")
    
    if len(roundabouts) > 0:
        print("\n圓環詳細資訊:")
        print("-" * 80)
        for idx, row in roundabouts.iterrows():
            print(f"圓環 {idx+1}:")
            print(f"  OSM ID: {row['osmid']}")
            print(f"  名稱: {row['name']}")
            print(f"  道路類型: {row['highway']}")
            print(f"  長度: {row['length']:.2f} 公尺")
            print(f"  車道數: {row['lanes']}")
            print()
    
    return roundabouts

def analyze_junction_features(G):
    """分析路口特徵"""
    print("\n分析路口特徵...")
    
    nodes, edges = ox.graph_to_gdfs(G)
    
    # 計算每個節點的度數 (連接的道路數)
    node_degrees = dict(G.degree())
    nodes['degree'] = nodes.index.map(node_degrees)
    
    # 路口定義: degree >= 3 的節點
    junctions = nodes[nodes['degree'] >= 3].copy()
    
    print(f"總路口數 (degree >= 3): {len(junctions)}")
    
    # 統計不同類型的路口
    junction_types = junctions['degree'].value_counts().sort_index()
    print("\n路口類型分布:")
    for degree, count in junction_types.items():
        if degree == 3:
            junction_name = "T字路口"
        elif degree == 4:
            junction_name = "十字路口"
        else:
            junction_name = f"{degree}叉路口"
        print(f"  {junction_name} (degree={degree}): {count} 個")
    
    return junctions

def analyze_highway_types(roads_df):
    """分析道路類型統計"""
    print("\n道路類型統計:")
    print("-" * 80)
    
    # 將 highway 轉換為字串以便統計
    highway_counts = roads_df['highway'].apply(
        lambda x: x if isinstance(x, str) else str(x)
    ).value_counts()
    
    for highway_type, count in highway_counts.head(15).items():
        print(f"  {highway_type}: {count} 條")
    
    return highway_counts

def analyze_lanes(roads_df):
    """分析車道數分布"""
    print("\n車道數分布:")
    print("-" * 80)
    
    # 過濾有車道資訊的道路
    roads_with_lanes = roads_df[roads_df['lanes'].notna()].copy()
    
    if len(roads_with_lanes) > 0:
        lane_counts = roads_with_lanes['lanes'].value_counts().sort_index()
        print(f"有車道資訊的道路: {len(roads_with_lanes)} 條")
        for lanes, count in lane_counts.items():
            print(f"  {lanes} 車道: {count} 條")
    else:
        print("  無車道資訊")
    
    return roads_with_lanes

def visualize_roundabouts(G, roundabouts):
    """視覺化圓環位置"""
    print("\n繪製圓環地圖...")
    
    if len(roundabouts) == 0:
        print("沒有找到圓環,無法繪製")
        return
    
    fig, ax = plt.subplots(figsize=(15, 12))
    
    # 繪製整個道路網絡
    ox.plot_graph(G, ax=ax, node_size=0, edge_linewidth=0.5, 
                  edge_color='lightgray', show=False, close=False)
    
    # 標記圓環
    nodes, edges = ox.graph_to_gdfs(G)
    
    # 獲取圓環的幾何位置
    roundabout_geoms = []
    for idx, row in roundabouts.iterrows():
        roundabout_geoms.append(row['geometry'])
    
    # 繪製圓環
    for i, geom in enumerate(roundabout_geoms):
        x, y = geom.xy
        ax.plot(x, y, 'r-', linewidth=3, label='圓環' if i == 0 else '')
    
    ax.set_title('台南市圓環分布圖', fontsize=16, fontweight='bold')
    ax.legend(loc='upper right', fontsize=12)
    
    plt.tight_layout()
    plt.savefig('/mnt/user-data/outputs/tainan_roundabouts_map.png', dpi=300, bbox_inches='tight')
    print("圓環地圖已儲存至: tainan_roundabouts_map.png")
    
    plt.close()

def visualize_road_network(G, junctions):
    """視覺化道路網絡和路口"""
    print("\n繪製道路網絡地圖...")
    
    fig, ax = plt.subplots(figsize=(15, 12))
    
    # 繪製道路網絡
    ox.plot_graph(G, ax=ax, node_size=0, edge_linewidth=0.5,
                  edge_color='gray', show=False, close=False)
    
    # 標記主要路口
    if len(junctions) > 0:
        # 只顯示 degree >= 4 的路口
        major_junctions = junctions[junctions['degree'] >= 4]
        ax.scatter(major_junctions.geometry.x, major_junctions.geometry.y,
                  c='red', s=20, alpha=0.6, label=f'主要路口 (n={len(major_junctions)})')
    
    ax.set_title('台南市道路網絡與主要路口分布', fontsize=16, fontweight='bold')
    ax.legend(loc='upper right', fontsize=12)
    
    plt.tight_layout()
    plt.savefig('/mnt/user-data/outputs/tainan_road_network.png', dpi=300, bbox_inches='tight')
    print("道路網絡地圖已儲存至: tainan_road_network.png")
    
    plt.close()

def save_results(roads_df, roundabouts, junctions):
    """儲存分析結果"""
    print("\n儲存分析結果...")
    
    # 儲存圓環資料
    if len(roundabouts) > 0:
        roundabouts_export = roundabouts[['osmid', 'name', 'highway', 'lanes', 
                                          'length', 'maxspeed']].copy()
        roundabouts_export.to_csv('/mnt/user-data/outputs/tainan_roundabouts.csv', 
                                   index=False, encoding='utf-8-sig')
        print("圓環資料已儲存至: tainan_roundabouts.csv")
    
    # 儲存路口資料
    if len(junctions) > 0:
        junctions_export = junctions[['degree']].copy()
        junctions_export['lon'] = junctions.geometry.x
        junctions_export['lat'] = junctions.geometry.y
        junctions_export.to_csv('/mnt/user-data/outputs/tainan_junctions.csv',
                                encoding='utf-8-sig')
        print("路口資料已儲存至: tainan_junctions.csv")
    
    # 儲存道路特徵摘要
    summary = {
        '總道路數': len(roads_df),
        '圓環數量': len(roundabouts),
        '路口數量': len(junctions),
        '有車道資訊的道路數': len(roads_df[roads_df['lanes'].notna()])
    }
    
    summary_df = pd.DataFrame([summary])
    summary_df.to_csv('/mnt/user-data/outputs/tainan_osm_summary.csv',
                      index=False, encoding='utf-8-sig')
    print("統計摘要已儲存至: tainan_osm_summary.csv")

def main():
    """主程式"""
    print("=" * 80)
    print("台南市 OpenStreetMap 圖資分析")
    print("=" * 80)
    
    # 1. 下載道路網絡
    G = download_tainan_road_network()
    
    # 2. 提取道路特徵
    roads_df, edges = extract_road_features(G)
    
    # 3. 找出圓環
    roundabouts = find_roundabouts(roads_df)
    
    # 4. 分析路口特徵
    junctions = analyze_junction_features(G)
    
    # 5. 分析道路類型
    highway_counts = analyze_highway_types(roads_df)
    
    # 6. 分析車道數
    roads_with_lanes = analyze_lanes(roads_df)
    
    # 7. 視覺化
    visualize_road_network(G, junctions)
    visualize_roundabouts(G, roundabouts)
    
    # 8. 儲存結果
    save_results(roads_df, roundabouts, junctions)
    
    print("\n" + "=" * 80)
    print("分析完成!")
    print("=" * 80)

if __name__ == "__main__":
    main()
