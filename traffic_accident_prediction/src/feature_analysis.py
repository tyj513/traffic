"""
特徵重要性分析模組
實作特徵顯著程度分析和視覺化功能
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, List, Tuple
import os
import matplotlib
matplotlib.use('Agg')  # 使用非互動式後端


class FeatureAnalyzer:
    """特徵重要性分析器"""
    
    def __init__(self, feature_names: List[str] = None):
        """
        初始化特徵分析器
        
        Args:
            feature_names: 特徵名稱列表
        """
        self.feature_names = feature_names
        
        # 特徵中文名稱映射
        self.feature_name_mapping = {
            'month': '月份',
            'time': '時間',
            'weather': '天氣',
            'speed': '速限',
            'road_type': '道路類型',
            'sign': '號誌類型',
            'location': '地點',
            'reason': '肇事原因',
            'gender': '性別',
            'age': '年齡',
            'vehicle': '車種'
        }
    
    def get_feature_importance(self, model, feature_names: List[str] = None) -> pd.DataFrame:
        """
        獲取特徵重要性
        
        Args:
            model: 訓練好的模型
            feature_names: 特徵名稱列表
            
        Returns:
            特徵重要性資料框
        """
        if feature_names is None:
            feature_names = self.feature_names
        
        if not hasattr(model, 'feature_importances_'):
            raise ValueError("模型不支援特徵重要性")
        
        importance = model.feature_importances_
        
        # 創建資料框
        df = pd.DataFrame({
            'feature': feature_names,
            'feature_cn': [self.feature_name_mapping.get(f, f) for f in feature_names],
            'importance': importance
        }).sort_values('importance', ascending=False).reset_index(drop=True)
        
        # 添加排名
        df['rank'] = range(1, len(df) + 1)
        
        return df
    
    def plot_feature_importance(self, importance_df: pd.DataFrame, 
                               model_name: str = 'Model',
                               top_n: int = None,
                               save_path: str = None,
                               figsize: Tuple[int, int] = (12, 8)):
        """
        繪製特徵重要性圖
        
        Args:
            importance_df: 特徵重要性資料框
            model_name: 模型名稱
            top_n: 只顯示前 N 個重要特徵
            save_path: 儲存路徑
            figsize: 圖表大小
        """
        # 如果指定 top_n，只取前 N 個
        if top_n is not None:
            df_plot = importance_df.head(top_n).copy()
        else:
            df_plot = importance_df.copy()
        
        # 按重要性升序排列（為了讓最重要的在最上面）
        df_plot = df_plot.sort_values('importance', ascending=True)
        
        # 繪製水平條形圖
        fig, ax = plt.subplots(figsize=figsize)
        
        colors = plt.cm.viridis(np.linspace(0.3, 0.9, len(df_plot)))
        bars = ax.barh(range(len(df_plot)), df_plot['importance'], color=colors)
        
        # 設置 y 軸標籤
        ax.set_yticks(range(len(df_plot)))
        ax.set_yticklabels(df_plot['feature_cn'], fontproperties='Microsoft JhengHei')
        
        # 設置標題和標籤
        ax.set_xlabel('重要性分數', fontsize=12, fontproperties='Microsoft JhengHei')
        ax.set_ylabel('特徵', fontsize=12, fontproperties='Microsoft JhengHei')
        ax.set_title(f'{model_name} - 特徵重要性', 
                    fontsize=14, fontweight='bold', fontproperties='Microsoft JhengHei')
        
        # 在每個條形上顯示數值
        for i, (bar, value) in enumerate(zip(bars, df_plot['importance'])):
            ax.text(value, bar.get_y() + bar.get_height()/2, 
                   f'{value:.4f}',
                   ha='left', va='center', fontsize=9, 
                   bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.7))
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"特徵重要性圖已儲存至: {save_path}")
        else:
            plt.show()
        
        plt.close()
    
    def compare_feature_importance(self, importance_dfs: List[pd.DataFrame],
                                   model_names: List[str],
                                   top_n: int = 10,
                                   save_path: str = None,
                                   figsize: Tuple[int, int] = (14, 10)):
        """
        比較多個模型的特徵重要性
        
        Args:
            importance_dfs: 多個特徵重要性資料框列表
            model_names: 模型名稱列表
            top_n: 只顯示前 N 個重要特徵
            save_path: 儲存路徑
            figsize: 圖表大小
        """
        # 創建子圖
        n_models = len(importance_dfs)
        fig, axes = plt.subplots(1, n_models, figsize=figsize, sharey=True)
        
        if n_models == 1:
            axes = [axes]
        
        # 收集所有特徵（用於統一 y 軸）
        all_features = set()
        for df in importance_dfs:
            all_features.update(df.head(top_n)['feature_cn'].tolist())
        all_features = sorted(list(all_features))
        
        for idx, (df, model_name, ax) in enumerate(zip(importance_dfs, model_names, axes)):
            # 取前 top_n 個特徵
            df_top = df.head(top_n).copy()
            
            # 創建完整的特徵列表（包含未出現的特徵）
            importance_dict = dict(zip(df_top['feature_cn'], df_top['importance']))
            
            importances = [importance_dict.get(f, 0) for f in all_features]
            
            # 繪製水平條形圖
            colors = plt.cm.viridis(np.linspace(0.3, 0.9, len(all_features)))
            bars = ax.barh(range(len(all_features)), importances, color=colors)
            
            # 設置標題
            ax.set_title(model_name, fontsize=12, fontweight='bold', 
                        fontproperties='Microsoft JhengHei')
            ax.set_xlabel('重要性分數', fontsize=10, fontproperties='Microsoft JhengHei')
            
            # 只在第一個子圖設置 y 軸標籤
            if idx == 0:
                ax.set_yticks(range(len(all_features)))
                ax.set_yticklabels(all_features, fontproperties='Microsoft JhengHei')
            
            # 在條形上顯示數值（只顯示非零值）
            for i, (bar, value) in enumerate(zip(bars, importances)):
                if value > 0:
                    ax.text(value, bar.get_y() + bar.get_height()/2, 
                           f'{value:.3f}',
                           ha='left', va='center', fontsize=7,
                           bbox=dict(boxstyle='round,pad=0.2', facecolor='white', alpha=0.7))
        
        plt.suptitle('不同模型的特徵重要性比較', 
                    fontsize=16, fontweight='bold', fontproperties='Microsoft JhengHei')
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"特徵重要性比較圖已儲存至: {save_path}")
        else:
            plt.show()
        
        plt.close()
    
    def create_feature_importance_table(self, importance_dfs: List[pd.DataFrame],
                                       model_names: List[str],
                                       top_n: int = 5) -> pd.DataFrame:
        """
        創建特徵重要性比較表格
        
        Args:
            importance_dfs: 多個特徵重要性資料框列表
            model_names: 模型名稱列表
            top_n: 顯示前 N 個重要特徵
            
        Returns:
            比較表格
        """
        # 創建一個字典來存儲每個模型的前 N 個特徵
        table_data = {}
        
        for df, model_name in zip(importance_dfs, model_names):
            top_features = df.head(top_n)
            table_data[f'{model_name}_特徵'] = top_features['feature_cn'].tolist()
            table_data[f'{model_name}_重要性'] = [f"{imp:.4f}" for imp in top_features['importance'].tolist()]
        
        # 創建資料框
        comparison_df = pd.DataFrame(table_data)
        
        # 添加排名列
        comparison_df.insert(0, '排名', range(1, top_n + 1))
        
        return comparison_df
    
    def analyze_feature_distribution(self, df: pd.DataFrame, 
                                    feature_col: str,
                                    target_col: str,
                                    save_path: str = None,
                                    figsize: Tuple[int, int] = (12, 6)):
        """
        分析特徵在不同目標類別中的分布
        
        Args:
            df: 資料框
            feature_col: 特徵欄位名稱
            target_col: 目標欄位名稱
            save_path: 儲存路徑
            figsize: 圖表大小
        """
        fig, axes = plt.subplots(1, 2, figsize=figsize)
        
        # 獲取特徵中文名稱
        feature_cn = self.feature_name_mapping.get(feature_col, feature_col)
        
        # 繪製直方圖
        for target_value in sorted(df[target_col].unique()):
            data = df[df[target_col] == target_value][feature_col]
            axes[0].hist(data, alpha=0.5, label=f'類別 {target_value}', bins=20)
        
        axes[0].set_xlabel(feature_cn, fontproperties='Microsoft JhengHei')
        axes[0].set_ylabel('頻率', fontproperties='Microsoft JhengHei')
        axes[0].set_title(f'{feature_cn} 分布', fontproperties='Microsoft JhengHei')
        axes[0].legend(prop={'family': 'Microsoft JhengHei'})
        
        # 繪製箱型圖
        data_to_plot = [df[df[target_col] == target_value][feature_col] 
                        for target_value in sorted(df[target_col].unique())]
        axes[1].boxplot(data_to_plot, labels=[f'類別 {i}' for i in sorted(df[target_col].unique())])
        axes[1].set_ylabel(feature_cn, fontproperties='Microsoft JhengHei')
        axes[1].set_title(f'{feature_cn} 箱型圖', fontproperties='Microsoft JhengHei')
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"特徵分布圖已儲存至: {save_path}")
        else:
            plt.show()
        
        plt.close()
    
    def generate_feature_report(self, importance_dfs: List[pd.DataFrame],
                               model_names: List[str],
                               save_dir: str) -> str:
        """
        生成特徵重要性分析報告
        
        Args:
            importance_dfs: 多個特徵重要性資料框列表
            model_names: 模型名稱列表
            save_dir: 儲存目錄
            
        Returns:
            報告文字
        """
        os.makedirs(save_dir, exist_ok=True)
        
        report = []
        report.append("=" * 70)
        report.append("特徵重要性分析報告")
        report.append("=" * 70)
        report.append("")
        
        # 為每個模型生成報告
        for df, model_name in zip(importance_dfs, model_names):
            report.append(f"\n{model_name} 模型:")
            report.append("-" * 70)
            report.append("\n前 5 個最重要特徵:")
            
            for idx, row in df.head(5).iterrows():
                report.append(f"  {row['rank']}. {row['feature_cn']} ({row['feature']}): {row['importance']:.4f}")
            
            report.append("")
        
        # 創建比較表格
        comparison_table = self.create_feature_importance_table(importance_dfs, model_names, top_n=5)
        report.append("\n特徵重要性比較表（前 5 名）:")
        report.append("-" * 70)
        report.append(comparison_table.to_string(index=False))
        
        report.append("\n" + "=" * 70)
        
        # 儲存報告
        report_text = "\n".join(report)
        report_path = os.path.join(save_dir, 'feature_importance_report.txt')
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(report_text)
        
        print(f"\n特徵重要性報告已儲存至: {report_path}")
        
        return report_text


if __name__ == "__main__":
    # 測試特徵分析模組
    print("特徵重要性分析模組已載入")
    
    # 創建示例資料
    feature_names = ['month', 'time', 'weather', 'speed', 'road_type', 
                    'sign', 'location', 'reason', 'gender', 'age', 'vehicle']
    
    importance1 = np.random.rand(len(feature_names))
    importance1 = importance1 / importance1.sum()  # 正規化
    
    importance2 = np.random.rand(len(feature_names))
    importance2 = importance2 / importance2.sum()  # 正規化
    
    # 創建資料框
    df1 = pd.DataFrame({
        'feature': feature_names,
        'importance': importance1
    }).sort_values('importance', ascending=False).reset_index(drop=True)
    
    df2 = pd.DataFrame({
        'feature': feature_names,
        'importance': importance2
    }).sort_values('importance', ascending=False).reset_index(drop=True)
    
    # 創建分析器
    analyzer = FeatureAnalyzer(feature_names)
    
    # 創建比較表格
    table = analyzer.create_feature_importance_table([df1, df2], ['模型1', '模型2'])
    print("\n特徵重要性比較表:")
    print(table)
    
    print("\n特徵分析模組測試完成！")
