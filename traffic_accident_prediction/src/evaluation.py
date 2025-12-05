"""
模型評估模組
實作混淆矩陣、準確率、精確率、召回率、F-measure 等評估指標
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, List, Tuple
from sklearn.metrics import (
    confusion_matrix, 
    accuracy_score, 
    precision_score, 
    recall_score, 
    f1_score,
    classification_report
)
import matplotlib
matplotlib.use('Agg')  # 使用非互動式後端


class ModelEvaluator:
    """模型評估器"""
    
    def __init__(self, class_names: List[str] = None):
        """
        初始化評估器
        
        Args:
            class_names: 類別名稱列表
        """
        if class_names is None:
            self.class_names = ['受傷', '未受傷']
        else:
            self.class_names = class_names
            
        # 將類別名稱轉換為索引映射（0, 1, 2 對應實際的 1, 2, 3）
        self.class_mapping = {2: 0, 3: 1}  # 將類別2,3映射到0,1  # 如果標籤是 1,2,3，需要調整
        
    def calculate_confusion_matrix(self, y_true: np.ndarray, 
                                   y_pred: np.ndarray) -> np.ndarray:
        """
        計算混淆矩陣
        
        Args:
            y_true: 真實標籤
            y_pred: 預測標籤
            
        Returns:
            混淆矩陣
        """
        # 調整標籤範圍（如果標籤是 1,2,3，轉換為 0,1,2）
        y_true_adjusted = y_true - 1 if y_true.min() == 1 else y_true
        y_pred_adjusted = y_pred - 1 if y_pred.min() == 1 else y_pred
        
        cm = confusion_matrix(y_true_adjusted, y_pred_adjusted)
        return cm
    
    def plot_confusion_matrix(self, cm: np.ndarray, title: str = '混淆矩陣',
                             save_path: str = None, figsize: Tuple[int, int] = (10, 8)):
        """
        繪製混淆矩陣
        
        Args:
            cm: 混淆矩陣
            title: 圖表標題
            save_path: 儲存路徑
            figsize: 圖表大小
        """
        plt.figure(figsize=figsize)
        
        # 使用 seaborn 繪製熱圖
        sns.heatmap(
            cm, 
            annot=True,  # 顯示數值
            fmt='d',  # 整數格式
            cmap='Blues',  # 顏色主題
            xticklabels=self.class_names,
            yticklabels=self.class_names,
            cbar_kws={'label': '樣本數量'}
        )
        
        plt.title(title, fontsize=16, fontweight='bold', fontproperties='Microsoft JhengHei')
        plt.ylabel('實際類別', fontsize=12, fontproperties='Microsoft JhengHei')
        plt.xlabel('預測類別', fontsize=12, fontproperties='Microsoft JhengHei')
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"混淆矩陣已儲存至: {save_path}")
        else:
            plt.show()
        
        plt.close()
    
    def calculate_metrics(self, y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, float]:
        """
        計算評估指標
        
        根據論文，使用巨觀平均（Macro Average）計算多元分類指標
        
        Args:
            y_true: 真實標籤
            y_pred: 預測標籤
            
        Returns:
            評估指標字典
        """
        # 調整標籤範圍
        y_true_adjusted = y_true - 1 if y_true.min() == 1 else y_true
        y_pred_adjusted = y_pred - 1 if y_pred.min() == 1 else y_pred
        
        # 計算各項指標
        metrics = {
            'accuracy': accuracy_score(y_true_adjusted, y_pred_adjusted),
            'precision': precision_score(y_true_adjusted, y_pred_adjusted, average='macro', zero_division=0),
            'recall': recall_score(y_true_adjusted, y_pred_adjusted, average='macro', zero_division=0),
            'f1_score': f1_score(y_true_adjusted, y_pred_adjusted, average='macro', zero_division=0)
        }
        
        # 計算每個類別的指標
        precision_per_class = precision_score(y_true_adjusted, y_pred_adjusted, average=None, zero_division=0)
        recall_per_class = recall_score(y_true_adjusted, y_pred_adjusted, average=None, zero_division=0)
        f1_per_class = f1_score(y_true_adjusted, y_pred_adjusted, average=None, zero_division=0)
        
        for i, class_name in enumerate(self.class_names):
            metrics[f'precision_{class_name}'] = precision_per_class[i]
            metrics[f'recall_{class_name}'] = recall_per_class[i]
            metrics[f'f1_{class_name}'] = f1_per_class[i]
        
        return metrics
    
    def print_metrics(self, metrics: Dict[str, float]):
        """
        列印評估指標
        
        Args:
            metrics: 評估指標字典
        """
        print("\n" + "="*50)
        print("模型評估結果")
        print("="*50)
        
        print(f"\n整體指標 (Macro Average):")
        print(f"  準確率 (Accuracy):    {metrics['accuracy']*100:.2f}%")
        print(f"  精確率 (Precision):   {metrics['precision']*100:.2f}%")
        print(f"  召回率 (Recall):      {metrics['recall']*100:.2f}%")
        print(f"  F-measure (F1-Score): {metrics['f1_score']*100:.2f}%")
        
        print(f"\n各類別指標:")
        for class_name in self.class_names:
            print(f"\n  {class_name}:")
            print(f"    精確率: {metrics[f'precision_{class_name}']*100:.2f}%")
            print(f"    召回率: {metrics[f'recall_{class_name}']*100:.2f}%")
            print(f"    F1分數: {metrics[f'f1_{class_name}']*100:.2f}%")
        
        print("="*50)
    
    def generate_classification_report(self, y_true: np.ndarray, 
                                      y_pred: np.ndarray) -> str:
        """
        生成分類報告
        
        Args:
            y_true: 真實標籤
            y_pred: 預測標籤
            
        Returns:
            分類報告字串
        """
        # 調整標籤範圍
        y_true_adjusted = y_true - 1 if y_true.min() == 1 else y_true
        y_pred_adjusted = y_pred - 1 if y_pred.min() == 1 else y_pred
        
        report = classification_report(
            y_true_adjusted, 
            y_pred_adjusted,
            target_names=self.class_names,
            digits=4
        )
        
        return report
    
    def evaluate_model(self, y_true: np.ndarray, y_pred: np.ndarray,
                      model_name: str = 'Model', save_dir: str = None) -> Dict:
        """
        完整的模型評估流程
        
        Args:
            y_true: 真實標籤
            y_pred: 預測標籤
            model_name: 模型名稱
            save_dir: 結果儲存目錄
            
        Returns:
            包含所有評估結果的字典
        """
        print(f"\n{'='*60}")
        print(f"評估模型: {model_name}")
        print(f"{'='*60}")
        
        # 計算混淆矩陣
        cm = self.calculate_confusion_matrix(y_true, y_pred)
        
        # 計算評估指標
        metrics = self.calculate_metrics(y_true, y_pred)
        
        # 列印指標
        self.print_metrics(metrics)
        
        # 生成分類報告
        report = self.generate_classification_report(y_true, y_pred)
        print(f"\n詳細分類報告:\n{report}")
        
        # 繪製並儲存混淆矩陣
        if save_dir:
            import os
            os.makedirs(save_dir, exist_ok=True)
            cm_path = os.path.join(save_dir, f'{model_name}_confusion_matrix.png')
            self.plot_confusion_matrix(cm, title=f'{model_name} - 混淆矩陣', save_path=cm_path)
        
        results = {
            'confusion_matrix': cm,
            'metrics': metrics,
            'classification_report': report,
            'model_name': model_name
        }
        
        return results
    
    def compare_models(self, results_list: List[Dict], save_path: str = None):
        """
        比較多個模型的性能
        
        Args:
            results_list: 多個模型的評估結果列表
            save_path: 比較圖表儲存路徑
        """
        # 提取模型名稱和指標
        model_names = [r['model_name'] for r in results_list]
        accuracies = [r['metrics']['accuracy'] for r in results_list]
        precisions = [r['metrics']['precision'] for r in results_list]
        recalls = [r['metrics']['recall'] for r in results_list]
        f1_scores = [r['metrics']['f1_score'] for r in results_list]
        
        # 創建比較表格
        comparison_df = pd.DataFrame({
            '模型': model_names,
            '準確率': [f"{acc*100:.2f}%" for acc in accuracies],
            '精確率': [f"{prec*100:.2f}%" for prec in precisions],
            '召回率': [f"{rec*100:.2f}%" for rec in recalls],
            'F-measure': [f"{f1*100:.2f}%" for f1 in f1_scores]
        })
        
        print("\n" + "="*70)
        print("模型比較")
        print("="*70)
        print(comparison_df.to_string(index=False))
        print("="*70)
        
        # 繪製比較圖
        if save_path:
            self._plot_model_comparison(model_names, accuracies, precisions, 
                                       recalls, f1_scores, save_path)
        
        return comparison_df
    
    def _plot_model_comparison(self, model_names: List[str], 
                              accuracies: List[float], precisions: List[float],
                              recalls: List[float], f1_scores: List[float],
                              save_path: str):
        """
        繪製模型比較圖
        
        Args:
            model_names: 模型名稱列表
            accuracies: 準確率列表
            precisions: 精確率列表
            recalls: 召回率列表
            f1_scores: F1分數列表
            save_path: 儲存路徑
        """
        fig, ax = plt.subplots(figsize=(12, 6))
        
        x = np.arange(len(model_names))
        width = 0.2
        
        ax.bar(x - 1.5*width, accuracies, width, label='準確率', alpha=0.8)
        ax.bar(x - 0.5*width, precisions, width, label='精確率', alpha=0.8)
        ax.bar(x + 0.5*width, recalls, width, label='召回率', alpha=0.8)
        ax.bar(x + 1.5*width, f1_scores, width, label='F-measure', alpha=0.8)
        
        ax.set_xlabel('模型', fontsize=12, fontproperties='Microsoft JhengHei')
        ax.set_ylabel('分數', fontsize=12, fontproperties='Microsoft JhengHei')
        ax.set_title('模型性能比較', fontsize=14, fontweight='bold', fontproperties='Microsoft JhengHei')
        ax.set_xticks(x)
        ax.set_xticklabels(model_names)
        ax.legend(prop={'family': 'Microsoft JhengHei'})
        ax.set_ylim([0, 1.1])
        
        # 在柱狀圖上顯示數值
        for i, (acc, prec, rec, f1) in enumerate(zip(accuracies, precisions, recalls, f1_scores)):
            ax.text(i - 1.5*width, acc + 0.01, f'{acc*100:.1f}%', ha='center', va='bottom', fontsize=8)
            ax.text(i - 0.5*width, prec + 0.01, f'{prec*100:.1f}%', ha='center', va='bottom', fontsize=8)
            ax.text(i + 0.5*width, rec + 0.01, f'{rec*100:.1f}%', ha='center', va='bottom', fontsize=8)
            ax.text(i + 1.5*width, f1 + 0.01, f'{f1*100:.1f}%', ha='center', va='bottom', fontsize=8)
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"\n模型比較圖已儲存至: {save_path}")
        plt.close()


if __name__ == "__main__":
    # 測試評估模組
    print("模型評估模組已載入")
    
    # 創建示例資料
    np.random.seed(42)
    y_true = np.random.randint(1, 4, 1000)  # 標籤為 1, 2, 3
    y_pred = y_true.copy()
    # 添加一些錯誤預測
    error_indices = np.random.choice(1000, 100, replace=False)
    y_pred[error_indices] = np.random.randint(1, 4, 100)
    
    # 創建評估器
    evaluator = ModelEvaluator(class_names=['死亡', '受傷', '未受傷'])
    
    # 評估模型
    results = evaluator.evaluate_model(y_true, y_pred, model_name='測試模型')
    
    print("\n評估模組測試完成！")

