"""
主執行程式
實現完整的交通事故嚴重性預測流程
"""

import sys
import os
import warnings
warnings.filterwarnings('ignore')

# 添加 src 目錄到路徑
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))
sys.path.append(os.path.join(os.path.dirname(__file__), 'config'))

import numpy as np
import pandas as pd
from datetime import datetime

# 導入自定義模組
from data_preprocessing import DataPreprocessor
from resampling import DataResampler
from models import RandomForestModel, CatBoostModel
from evaluation import ModelEvaluator
from feature_analysis import FeatureAnalyzer
from config import *


def print_section_header(title: str):
    """列印章節標題"""
    print("\n" + "=" * 80)
    print(f"  {title}")
    print("=" * 80 + "\n")


def run_experiment(sampling_method: str, X_train, y_train, X_test, y_test, 
                   feature_names, save_dir):
    """
    執行單一實驗（包含兩個模型的訓練和評估）
    
    Args:
        sampling_method: 採樣方法名稱
        X_train: 訓練特徵
        y_train: 訓練目標
        X_test: 測試特徵
        y_test: 測試目標
        feature_names: 特徵名稱列表
        save_dir: 結果儲存目錄
    """
    print_section_header(f"{sampling_method} - 模型訓練與評估")
    
    results = {}
    
    # 1. 訓練 Random Forest
    print("\n[1/2] 訓練 Random Forest 模型...")
    rf_model = RandomForestModel(**RANDOM_FOREST_CONFIG)
    rf_model.train(X_train, y_train)
    
    # 交叉驗證
    if EXPERIMENT_CONFIG['run_cross_validation']:
        rf_cv_results = rf_model.cross_validate(X_train, y_train, cv=CV_CONFIG['n_splits'])
    
    # 預測
    y_pred_rf = rf_model.predict(X_test)
    
    # 評估
    evaluator = ModelEvaluator(class_names=CLASS_NAMES)
    rf_results = evaluator.evaluate_model(
        y_test, y_pred_rf,
        model_name=f'Random Forest ({sampling_method})',
        save_dir=save_dir
    )
    results['RandomForest'] = rf_results
    
    # 特徵重要性
    analyzer = FeatureAnalyzer(feature_names)
    rf_importance = analyzer.get_feature_importance(rf_model.model, feature_names)
    analyzer.plot_feature_importance(
        rf_importance,
        model_name=f'Random Forest ({sampling_method})',
        save_path=os.path.join(save_dir, f'RF_feature_importance.png')
    )
    
    # 儲存模型
    if EXPERIMENT_CONFIG['save_models']:
        rf_model.save_model(os.path.join(MODEL_DIR, f'rf_{sampling_method.lower()}.pkl'))
    
    # 2. 訓練 CatBoost
    print("\n[2/2] 訓練 CatBoost 模型...")
    cb_model = CatBoostModel(**CATBOOST_CONFIG)
    cb_model.train(X_train, y_train)
    
    # 交叉驗證
    if EXPERIMENT_CONFIG['run_cross_validation']:
        cb_cv_results = cb_model.cross_validate(X_train, y_train, cv=CV_CONFIG['n_splits'])
    
    # 預測
    y_pred_cb = cb_model.predict(X_test)
    
    # 評估
    cb_results = evaluator.evaluate_model(
        y_test, y_pred_cb,
        model_name=f'CatBoost ({sampling_method})',
        save_dir=save_dir
    )
    results['CatBoost'] = cb_results
    
    # 特徵重要性
    cb_importance = analyzer.get_feature_importance(cb_model.model, feature_names)
    analyzer.plot_feature_importance(
        cb_importance,
        model_name=f'CatBoost ({sampling_method})',
        save_path=os.path.join(save_dir, f'CB_feature_importance.png')
    )
    
    # 儲存模型
    if EXPERIMENT_CONFIG['save_models']:
        cb_model.save_model(os.path.join(MODEL_DIR, f'catboost_{sampling_method.lower()}.pkl'))
    
    # 3. 比較兩個模型
    print_section_header(f"{sampling_method} - 模型比較")
    comparison_df = evaluator.compare_models(
        [rf_results, cb_results],
        save_path=os.path.join(save_dir, 'model_comparison.png')
    )
    
    # 儲存比較結果
    if EXPERIMENT_CONFIG['save_results']:
        comparison_df.to_csv(os.path.join(save_dir, 'model_comparison.csv'), 
                            index=False, encoding='utf-8-sig')
    
    # 4. 比較特徵重要性
    analyzer.compare_feature_importance(
        [rf_importance, cb_importance],
        ['Random Forest', 'CatBoost'],
        top_n=10,
        save_path=os.path.join(save_dir, 'feature_importance_comparison.png')
    )
    
    # 5. 生成特徵重要性報告
    report = analyzer.generate_feature_report(
        [rf_importance, cb_importance],
        ['Random Forest', 'CatBoost'],
        save_dir=save_dir
    )
    print(report)
    
    return results


def main():
    """主函數"""
    print("\n" + "=" * 80)
    print("  交通事故嚴重性預測系統")
    print("  基於機器學習的不平衡資料分析")
    print("=" * 80)
    print(f"\n執行時間: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # ========== 1. 資料預處理 ==========
    print_section_header("步驟 1: 資料預處理")
    
    preprocessor = DataPreprocessor()
    df, feature_cols, target_col = preprocessor.prepare_data(
        CAUSE_INJURY_PATH,
        PARTY_PATH
    )
    
    # 顯示資料統計
    stats = preprocessor.get_data_statistics(df, target_col)
    print(f"\n資料統計資訊:")
    for key, value in stats.items():
        print(f"  {key}: {value}")
    
    # ========== 2. 資料重採樣 ==========
    resampler = DataResampler(random_state=DATA_CONFIG['random_state'])
    
    all_results = {}
    
    # ========== 3. 過採樣實驗 ==========
    if EXPERIMENT_CONFIG['run_oversampling']:
        print_section_header("步驟 2: 過採樣實驗 (SMOTE)")
        
        over_data = resampler.prepare_oversampled_data(
            df, feature_cols, target_col, 
            test_size=DATA_CONFIG['test_size']
        )
        
        # 執行實驗
        over_results = run_experiment(
            'Oversampling',
            over_data['X_train'], over_data['y_train'],
            over_data['X_test'], over_data['y_test'],
            feature_cols,
            os.path.join(RESULTS_DIR, 'oversampling')
        )
        all_results['Oversampling'] = over_results
    
    # ========== 4. 欠採樣實驗 ==========
    if EXPERIMENT_CONFIG['run_undersampling']:
        print_section_header("步驟 3: 欠採樣實驗 (Cluster Centroid)")
        
        under_data = resampler.prepare_undersampled_data(
            df, feature_cols, target_col,
            test_size=DATA_CONFIG['test_size']
        )
        
        # 執行實驗
        under_results = run_experiment(
            'Undersampling',
            under_data['X_train'], under_data['y_train'],
            under_data['X_test'], under_data['y_test'],
            feature_cols,
            os.path.join(RESULTS_DIR, 'undersampling')
        )
        all_results['Undersampling'] = under_results
    
    # ========== 5. 總結報告 ==========
    print_section_header("實驗總結")
    
    # 創建總結表格
    summary_data = []
    for sampling_method, method_results in all_results.items():
        for model_name, results in method_results.items():
            metrics = results['metrics']
            summary_data.append({
                '採樣方法': sampling_method,
                '模型': model_name,
                '準確率': f"{metrics['accuracy']*100:.2f}%",
                '精確率': f"{metrics['precision']*100:.2f}%",
                '召回率': f"{metrics['recall']*100:.2f}%",
                'F-measure': f"{metrics['f1_score']*100:.2f}%"
            })
    
    summary_df = pd.DataFrame(summary_data)
    print("\n所有實驗結果總結:")
    print(summary_df.to_string(index=False))
    
    # 儲存總結
    if EXPERIMENT_CONFIG['save_results']:
        summary_df.to_csv(os.path.join(RESULTS_DIR, 'experiment_summary.csv'),
                         index=False, encoding='utf-8-sig')
        print(f"\n總結報告已儲存至: {os.path.join(RESULTS_DIR, 'experiment_summary.csv')}")
    
    # ========== 6. 結論 ==========
    print_section_header("結論")
    
    print("根據論文研究結果，本實驗應該達到以下準確率：")
    print("  - 過採樣 (SMOTE):")
    print("    * Random Forest: 約 86.84%")
    print("    * CatBoost:      約 89.95%")
    print("  - 欠採樣 (Cluster Centroid):")
    print("    * Random Forest: 約 97.69%")
    print("    * CatBoost:      約 98.84%")
    print("\n重要發現：")
    print("  1. 車種是所有模型中最重要的預測特徵")
    print("  2. 過採樣模型中，年齡和性別也是重要特徵")
    print("  3. 欠採樣模型中，天氣和地點較為重要")
    print("  4. CatBoost 在兩種採樣方法下均優於 Random Forest")
    
    print(f"\n執行完成時間: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)
    print("\n所有結果已儲存至 'results' 目錄")
    print("所有模型已儲存至 'models' 目錄")
    print("\n感謝使用交通事故嚴重性預測系統！")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n錯誤: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
