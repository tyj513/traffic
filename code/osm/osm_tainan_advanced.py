#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
台南市 OpenStreetMap 圖資進階分析
包含詳細的 OSM 標籤提取和路口特徵自動標記
"""

import osmnx as ox
import pandas as pd
import geopandas as gpd
import numpy as np
from shapely.geometry import Point
import matplotlib.pyplot as plt
import warnings
warnings.filterwarnings('ignore')

# 設定
ox.settings.log_console = True
ox.settings.use_cache = True

def download_osm_data(place_name="Tainan, Taiwan"):
    """下載 OSM 完整圖資"""
    print(f"下載 {place_name} 的 OSM 圖資...")
    
    # 下載道路網絡
    G = ox.graph_from_place(place_name, network_type='all')
    
    # 轉換為 GeoDataFrame
    nodes, edges = ox.graph_to_gdfs(G)
    
    print(f"節點數: {len(nodes)}, 邊數: {len(edges)}")
    
    return G, nodes, edges

def extract_all_osm_tags(edges):
    """提取所有 OSM 標籤"""
    print("\n提取 OSM 標籤...")
    
    # 定義要提取的標籤
    tag_columns = [
        'osmid', 'name', 'highway', 'lanes', 'maxspeed', 'oneway',
        'junction', 'bridge', 'tunnel', 'surface', 'lit', 'width',
        'sidewalk', 'cycleway', 'footway', 'access', 'service',
        'ref', 'int_ref', 'nat_ref', 'smoothness', 'tracktype'
    ]
    
    # 建立特徵 DataFrame
    features = []
    
    for idx, edge in edges.iterrows():
        feature = {
            'u': idx[0],
            'v': idx[1],
            'key': idx[2],
        }
        
        # 提取所有標籤
        for tag in tag_columns:
            feature[tag] = edge.get(tag, None)
        
        # 額外資訊
        feature['length'] = edge.get('length', 0)
        feature['geometry'] = edge['geometry']
        
        features.append(feature)
    
    df = pd.DataFrame(features)
    
    # 顯示標籤統計
    print("\nOSM 標籤完整性統計:")
    print("-" * 80)
    for col in tag_columns:
        if col in df.columns:
            non_null = df[col].notna().sum()
            percentage = (non_null / len(df)) * 100
            print(f"  {col:15s}: {non_null:6d} ({percentage:5.1f}%)")
    
    return df

def classify_junctions(G, nodes):
    """分類和標記路口類型"""
    print("\n分類路口類型...")
    
    # 計算節點度數
    node_degrees = dict(G.degree())
    nodes['degree'] = nodes.index.map(node_degrees)
    
    # 路口分類
    def classify_junction_type(degree):
        if degree < 3:
            return 'not_junction'
        elif degree == 3:
            return 'T_junction'
        elif degree == 4:
            return 'cross_junction'
        elif degree == 5:
            return 'five_way'
        else:
            return f'{degree}_way'
    
    nodes['junction_type'] = nodes['degree'].apply(classify_junction_type)
    
    # 統計
    junction_stats = nodes['junction_type'].value_counts()
    print("\n路口類型統計:")
    print("-" * 80)
    for junc_type, count in junction_stats.items():
        print(f"  {junc_type:20s}: {count:6d}")
    
    # 只保留真正的路口 (degree >= 3)
    junctions = nodes[nodes['degree'] >= 3].copy()
    
    return junctions

def find_special_features(edges_df):
    """找出特殊道路特徵"""
    print("\n尋找特殊道路特徵...")
    
    results = {}
    
    # 1. 圓環 (Roundabouts)
    roundabouts = edges_df[edges_df['junction'] == 'roundabout']
    results['roundabouts'] = roundabouts
    print(f"  圓環數量: {len(roundabouts)}")
    
    # 2. 橋樑 (Bridges)
    bridges = edges_df[edges_df['bridge'].notna()]
    results['bridges'] = bridges
    print(f"  橋樑數量: {len(bridges)}")
    
    # 3. 隧道 (Tunnels)
    tunnels = edges_df[edges_df['tunnel'].notna()]
    results['tunnels'] = tunnels
    print(f"  隧道數量: {len(tunnels)}")
    
    # 4. 有照明的道路 (Lit roads)
    lit_roads = edges_df[edges_df['lit'] == 'yes']
    results['lit_roads'] = lit_roads
    print(f"  有照明道路: {len(lit_roads)}")
    
    # 5. 有人行道的道路 (Sidewalks)
    sidewalk_roads = edges_df[edges_df['sidewalk'].notna()]
    results['sidewalk_roads'] = sidewalk_roads
    print(f"  有人行道道路: {len(sidewalk_roads)}")
    
    # 6. 自行車道 (Cycleways)
    cycleway_roads = edges_df[edges_df['cycleway'].notna()]
    results['cycleway_roads'] = cycleway_roads
    print(f"  自行車道: {len(cycleway_roads)}")
    
    # 7. 單行道 (One-way streets)
    oneway_roads = edges_df[edges_df['oneway'] == True]
    results['oneway_roads'] = oneway_roads
    print(f"  單行道數量: {len(oneway_roads)}")
    
    return results

def analyze_highway_hierarchy(edges_df):
    """分析道路等級階層"""
    print("\n道路等級分析:")
    print("-" * 80)
    
    # 定義道路等級
    highway_hierarchy = {
        'motorway': '高速公路',
        'trunk': '快速道路',
        'primary': '主要道路',
        'secondary': '次要道路',
        'tertiary': '三級道路',
        'residential': '住宅區道路',
        'service': '服務道路',
        'unclassified': '未分類道路',
        'track': '小徑',
        'footway': '人行道',
        'cycleway': '自行車道',
        'path': '步道'
    }
    
    # 處理 highway 標籤
    def get_highway_base(hw):
        if isinstance(hw, list):
            hw = hw[0]
        if isinstance(hw, str):
            # 移除 _link 後綴
            return hw.replace('_link', '')
        return str(hw)
    
    edges_df['highway_base'] = edges_df['highway'].apply(get_highway_base)
    
    # 統計
    highway_counts = edges_df['highway_base'].value_counts()
    
    total_length = {}
    for hw_type in highway_counts.index:
        total_length[hw_type] = edges_df[edges_df['highway_base'] == hw_type]['length'].sum()
    
    print(f"{'道路類型':<20s} {'數量':<10s} {'總長度(km)':<15s} {'中文名稱':<15s}")
    print("-" * 80)
    
    for hw_type, count in highway_counts.head(15).items():
        length_km = total_length.get(hw_type, 0) / 1000
        cn_name = highway_hierarchy.get(hw_type, '其他')
        print(f"{hw_type:<20s} {count:<10d} {length_km:<15.2f} {cn_name:<15s}")
    
    return highway_counts, total_length

def analyze_lanes_distribution(edges_df):
    """分析車道數分布"""
    print("\n車道數詳細分析:")
    print("-" * 80)
    
    # 過濾有車道資訊的道路
    lanes_df = edges_df[edges_df['lanes'].notna()].copy()
    
    if len(lanes_df) == 0:
        print("  無車道資訊")
        return None
    
    # 處理車道數 (可能是字串或數字)
    def parse_lanes(lane_value):
        try:
            if isinstance(lane_value, (int, float)):
                return int(lane_value)
            elif isinstance(lane_value, str):
                return int(lane_value.split(';')[0])  # 處理多值情況
            else:
                return None
        except:
            return None
    
    lanes_df['lanes_num'] = lanes_df['lanes'].apply(parse_lanes)
    lanes_df = lanes_df[lanes_df['lanes_num'].notna()]
    
    # 統計
    lane_stats = lanes_df.groupby('lanes_num').agg({
        'length': ['count', 'sum']
    }).round(2)
    
    lane_stats.columns = ['道路數量', '總長度(m)']
    lane_stats['總長度(km)'] = (lane_stats['總長度(m)'] / 1000).round(2)
    
    print(lane_stats)
    
    return lanes_df

def create_junction_features_dataframe(junctions, G):
    """建立路口特徵 DataFrame"""
    print("\n建立路口特徵資料...")
    
    junction_features = []
    
    for node_id, node_data in junctions.iterrows():
        feature = {
            'node_id': node_id,
            'lon': node_data.geometry.x,
            'lat': node_data.geometry.y,
            'degree': node_data['degree'],
            'junction_type': node_data['junction_type']
        }
        
        # 檢查是否在圓環附近
        # 獲取連接到此節點的道路
        connected_edges = []
        for u, v, k in G.edges(node_id, keys=True):
            connected_edges.append((u, v, k))
        
        # 檢查是否有圓環
        has_roundabout = False
        for edge in connected_edges:
            edge_data = G.edges[edge]
            if edge_data.get('junction') == 'roundabout':
                has_roundabout = True
                break
        
        feature['near_roundabout'] = has_roundabout
        
        junction_features.append(feature)
    
    junctions_df = pd.DataFrame(junction_features)
    
    print(f"總路口數: {len(junctions_df)}")
    print(f"圓環相關路口: {junctions_df['near_roundabout'].sum()}")
    
    return junctions_df

def export_to_csv(edges_df, junctions_df, special_features):
    """匯出資料為 CSV"""
    print("\n匯出資料...")
    
    # 建立輸出目錄
    import os
    os.makedirs('outputs', exist_ok=True)
    
    # 1. 圓環資料
    if len(special_features['roundabouts']) > 0:
        roundabouts_export = special_features['roundabouts'][[
            'osmid', 'name', 'highway', 'lanes', 'length', 'oneway'
        ]].copy()
        roundabouts_export.to_csv(
            'outputs/tainan_roundabouts_detail.csv',
            index=False, encoding='utf-8-sig'
        )
        print("  ✓ 圓環資料: tainan_roundabouts_detail.csv")
    
    # 2. 路口資料
    junctions_df.to_csv(
        'outputs/tainan_junctions_features.csv',
        index=False, encoding='utf-8-sig'
    )
    print("  ✓ 路口特徵: tainan_junctions_features.csv")
    
    # 3. 道路特徵摘要
    road_summary = edges_df[[
        'osmid', 'name', 'highway', 'lanes', 'maxspeed', 
        'junction', 'bridge', 'tunnel', 'surface', 'length'
    ]].copy()
    road_summary.to_csv(
        'outputs/tainan_roads_features.csv',
        index=False, encoding='utf-8-sig'
    )
    print("  ✓ 道路特徵: tainan_roads_features.csv")
    
    # 4. 特殊道路統計
    special_stats = {
        '圓環': len(special_features['roundabouts']),
        '橋樑': len(special_features['bridges']),
        '隧道': len(special_features['tunnels']),
        '有照明道路': len(special_features['lit_roads']),
        '有人行道道路': len(special_features['sidewalk_roads']),
        '自行車道': len(special_features['cycleway_roads']),
        '單行道': len(special_features['oneway_roads'])
    }
    
    stats_df = pd.DataFrame([special_stats]).T
    stats_df.columns = ['數量']
    stats_df.to_csv(
        'outputs/tainan_special_features_stats.csv',
        encoding='utf-8-sig'
    )
    print("  ✓ 特殊道路統計: tainan_special_features_stats.csv")

def visualize_special_features(G, special_features):
    """視覺化特殊道路特徵"""
    print("\n繪製特殊道路特徵地圖...")
    
    # 建立輸出目錄
    import os
    os.makedirs('outputs', exist_ok=True)
    
    fig, axes = plt.subplots(2, 2, figsize=(20, 16))
    axes = axes.flatten()
    
    # 1. 圓環
    ax = axes[0]
    ox.plot_graph(G, ax=ax, node_size=0, edge_linewidth=0.3,
                  edge_color='lightgray', show=False, close=False)
    if len(special_features['roundabouts']) > 0:
        for _, row in special_features['roundabouts'].iterrows():
            x, y = row['geometry'].xy
            ax.plot(x, y, 'r-', linewidth=2, alpha=0.8)
    ax.set_title(f'圓環分布 (n={len(special_features["roundabouts"])})', 
                 fontsize=14, fontweight='bold')
    
    # 2. 橋樑
    ax = axes[1]
    ox.plot_graph(G, ax=ax, node_size=0, edge_linewidth=0.3,
                  edge_color='lightgray', show=False, close=False)
    if len(special_features['bridges']) > 0:
        for _, row in special_features['bridges'].iterrows():
            x, y = row['geometry'].xy
            ax.plot(x, y, 'b-', linewidth=2, alpha=0.6)
    ax.set_title(f'橋樑分布 (n={len(special_features["bridges"])})',
                 fontsize=14, fontweight='bold')
    
    # 3. 單行道
    ax = axes[2]
    ox.plot_graph(G, ax=ax, node_size=0, edge_linewidth=0.3,
                  edge_color='lightgray', show=False, close=False)
    if len(special_features['oneway_roads']) > 0:
        for _, row in special_features['oneway_roads'].head(500).iterrows():
            x, y = row['geometry'].xy
            ax.plot(x, y, 'orange', linewidth=1, alpha=0.5)
    ax.set_title(f'單行道分布 (顯示前500條)',
                 fontsize=14, fontweight='bold')
    
    # 4. 自行車道
    ax = axes[3]
    ox.plot_graph(G, ax=ax, node_size=0, edge_linewidth=0.3,
                  edge_color='lightgray', show=False, close=False)
    if len(special_features['cycleway_roads']) > 0:
        for _, row in special_features['cycleway_roads'].iterrows():
            x, y = row['geometry'].xy
            ax.plot(x, y, 'g-', linewidth=2, alpha=0.6)
    ax.set_title(f'自行車道分布 (n={len(special_features["cycleway_roads"])})',
                 fontsize=14, fontweight='bold')
    
    plt.tight_layout()
    plt.savefig('outputs/tainan_special_features_map.png',
                dpi=300, bbox_inches='tight')
    print("特殊道路地圖已儲存")
    plt.close()

def main():
    """主程式"""
    print("=" * 80)
    print("台南市 OpenStreetMap 圖資進階分析")
    print("=" * 80)
    
    # 1. 下載資料
    G, nodes, edges = download_osm_data()
    
    # 2. 提取所有 OSM 標籤
    edges_df = extract_all_osm_tags(edges)
    
    # 3. 分類路口
    junctions = classify_junctions(G, nodes)
    
    # 4. 尋找特殊道路特徵
    special_features = find_special_features(edges_df)
    
    # 5. 分析道路等級
    highway_counts, total_length = analyze_highway_hierarchy(edges_df)
    
    # 6. 分析車道數
    lanes_df = analyze_lanes_distribution(edges_df)
    
    # 7. 建立路口特徵
    junctions_df = create_junction_features_dataframe(junctions, G)
    
    # 8. 視覺化
    visualize_special_features(G, special_features)
    
    # 9. 匯出資料
    export_to_csv(edges_df, junctions_df, special_features)
    
    print("\n" + "=" * 80)
    print("分析完成!")
    print("=" * 80)

if __name__ == "__main__":
    main()
