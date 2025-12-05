"""
使用範例
展示如何使用本系統進行交通事故嚴重性預測
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from data_preprocessing import DataPreprocessor
from resampling import DataResampler
from models import RandomForestModel, CatBoostModel
from evaluation import ModelEvaluator
from feature_analysis import FeatureAnalyzer


def example_basic_usage():
    """範例 1: 基本使用方法"""
    print("=" * 80)
    print("範例 1: 基本使用方法")
    print("=" * 80)
    
    # 設定資料路徑
    cause_injury_path = "c:/Users/USCC/Desktop/論文/dataset_standardized/臺南市道路交通事故原因傷亡統計"
    party_path = "c:/Users/USCC/Desktop/論文/dataset_standardized/臺南市道路交通事故當事者區分統計"
    
    # 1. 資料預處理
    print("\n步驟 1: 資料預處理")
    preprocessor = DataPreprocessor()
    df, features, target = preprocessor.prepare_data(cause_injury_path, party_path)
    
    # 2. 準備過採樣資料
    print("\n步驟 2: 準備過採樣資料")
    resampler = DataResampler(random_state=42)
    data = resampler.prepare_oversampled_data(df, features, target)
    
    # 3. 訓練模型
    print("\n步驟 3: 訓練 Random Forest 模型")
    model = RandomForestModel(n_estimators=50, random_state=42)
    model.train(data['X_train'], data['y_train'])
    
    # 4. 預測
    print("\n步驟 4: 進行預測")
    y_pred = model.predict(data['X_test'])
    
    # 5. 評估
    print("\n步驟 5: 評估模型")
    evaluator = ModelEvaluator(class_names=['死亡', '受傷', '未受傷'])
    results = evaluator.evaluate_model(
        data['y_test'], y_pred,
        model_name='Random Forest',
        save_dir='results/example1'
    )
    
    print("\n✓ 範例 1 完成！")


def example_compare_models():
    """範例 2: 比較多個模型"""
    print("\n" + "=" * 80)
    print("範例 2: 比較 Random Forest 和 CatBoost")
    print("=" * 80)
    
    # 設定資料路徑
    cause_injury_path = "c:/Users/USCC/Desktop/論文/dataset_standardized/臺南市道路交通事故原因傷亡統計"
    party_path = "c:/Users/USCC/Desktop/論文/dataset_standardized/臺南市道路交通事故當事者區分統計"
    
    # 準備資料
    preprocessor = DataPreprocessor()
    df, features, target = preprocessor.prepare_data(cause_injury_path, party_path)
    
    resampler = DataResampler(random_state=42)
    data = resampler.prepare_oversampled_data(df, features, target)
    
    # 訓練 Random Forest
    print("\n訓練 Random Forest...")
    rf_model = RandomForestModel(n_estimators=50, random_state=42)
    rf_model.train(data['X_train'], data['y_train'])
    y_pred_rf = rf_model.predict(data['X_test'])
    
    # 訓練 CatBoost
    print("\n訓練 CatBoost...")
    cb_model = CatBoostModel(iterations=100, random_state=42, verbose=50)
    cb_model.train(data['X_train'], data['y_train'])
    y_pred_cb = cb_model.predict(data['X_test'])
    
    # 評估兩個模型
    evaluator = ModelEvaluator(class_names=['死亡', '受傷', '未受傷'])
    
    rf_results = evaluator.evaluate_model(
        data['y_test'], y_pred_rf,
        model_name='Random Forest'
    )
    
    cb_results = evaluator.evaluate_model(
        data['y_test'], y_pred_cb,
        model_name='CatBoost'
    )
    
    # 比較結果
    print("\n比較兩個模型...")
    comparison = evaluator.compare_models(
        [rf_results, cb_results],
        save_path='results/example2/model_comparison.png'
    )
    
    print("\n✓ 範例 2 完成！")


def example_feature_importance():
    """範例 3: 特徵重要性分析"""
    print("\n" + "=" * 80)
    print("範例 3: 特徵重要性分析")
    print("=" * 80)
    
    # 設定資料路徑
    cause_injury_path = "c:/Users/USCC/Desktop/論文/dataset_standardized/臺南市道路交通事故原因傷亡統計"
    party_path = "c:/Users/USCC/Desktop/論文/dataset_standardized/臺南市道路交通事故當事者區分統計"
    
    # 準備資料
    preprocessor = DataPreprocessor()
    df, features, target = preprocessor.prepare_data(cause_injury_path, party_path)
    
    resampler = DataResampler(random_state=42)
    data = resampler.prepare_oversampled_data(df, features, target)
    
    # 訓練模型
    print("\n訓練模型...")
    model = RandomForestModel(n_estimators=50, random_state=42)
    model.train(data['X_train'], data['y_train'])
    
    # 分析特徵重要性
    print("\n分析特徵重要性...")
    analyzer = FeatureAnalyzer(features)
    importance_df = analyzer.get_feature_importance(model.model, features)
    
    print("\n前 5 個最重要的特徵:")
    print(importance_df.head(5)[['feature_cn', 'importance']])
    
    # 繪製特徵重要性圖
    analyzer.plot_feature_importance(
        importance_df,
        model_name='Random Forest',
        save_path='results/example3/feature_importance.png'
    )
    
    # 生成報告
    report = analyzer.generate_feature_report(
        [importance_df],
        ['Random Forest'],
        save_dir='results/example3'
    )
    
    print("\n✓ 範例 3 完成！")


def example_undersampling():
    """範例 4: 使用欠採樣"""
    print("\n" + "=" * 80)
    print("範例 4: 使用欠採樣 (Cluster Centroid)")
    print("=" * 80)
    
    # 設定資料路徑
    cause_injury_path = "c:/Users/USCC/Desktop/論文/dataset_standardized/臺南市道路交通事故原因傷亡統計"
    party_path = "c:/Users/USCC/Desktop/論文/dataset_standardized/臺南市道路交通事故當事者區分統計"
    
    # 準備資料
    preprocessor = DataPreprocessor()
    df, features, target = preprocessor.prepare_data(cause_injury_path, party_path)
    
    # 使用欠採樣
    print("\n使用欠採樣...")
    resampler = DataResampler(random_state=42)
    data = resampler.prepare_undersampled_data(df, features, target)
    
    # 訓練模型
    print("\n訓練 CatBoost 模型...")
    model = CatBoostModel(iterations=100, random_state=42, verbose=50)
    model.train(data['X_train'], data['y_train'])
    
    # 預測和評估
    y_pred = model.predict(data['X_test'])
    
    evaluator = ModelEvaluator(class_names=['死亡', '受傷', '未受傷'])
    results = evaluator.evaluate_model(
        data['y_test'], y_pred,
        model_name='CatBoost (Undersampling)',
        save_dir='results/example4'
    )
    
    print("\n✓ 範例 4 完成！")


def example_cross_validation():
    """範例 5: 使用交叉驗證"""
    print("\n" + "=" * 80)
    print("範例 5: 10-fold 交叉驗證")
    print("=" * 80)
    
    # 設定資料路徑
    cause_injury_path = "c:/Users/USCC/Desktop/論文/dataset_standardized/臺南市道路交通事故原因傷亡統計"
    party_path = "c:/Users/USCC/Desktop/論文/dataset_standardized/臺南市道路交通事故當事者區分統計"
    
    # 準備資料
    preprocessor = DataPreprocessor()
    df, features, target = preprocessor.prepare_data(cause_injury_path, party_path)
    
    resampler = DataResampler(random_state=42)
    data = resampler.prepare_oversampled_data(df, features, target)
    
    # 創建模型
    print("\n創建 Random Forest 模型...")
    model = RandomForestModel(n_estimators=50, random_state=42)
    
    # 進行 10-fold 交叉驗證
    print("\n進行 10-fold 交叉驗證...")
    cv_results = model.cross_validate(
        data['X_train'], data['y_train'],
        cv=10
    )
    
    print(f"\n交叉驗證結果:")
    print(f"  平均準確率: {cv_results['mean_score']:.4f}")
    print(f"  標準差:     {cv_results['std_score']:.4f}")
    print(f"  最小準確率: {cv_results['min_score']:.4f}")
    print(f"  最大準確率: {cv_results['max_score']:.4f}")
    
    print("\n✓ 範例 5 完成！")


if __name__ == "__main__":
    print("\n" + "=" * 80)
    print("交通事故嚴重性預測系統 - 使用範例")
    print("=" * 80)
    
    print("\n請選擇要執行的範例：")
    print("1. 基本使用方法")
    print("2. 比較多個模型")
    print("3. 特徵重要性分析")
    print("4. 使用欠採樣")
    print("5. 交叉驗證")
    print("6. 執行所有範例")
    print("0. 退出")
    
    choice = input("\n請輸入選項 (0-6): ").strip()
    
    examples = {
        '1': example_basic_usage,
        '2': example_compare_models,
        '3': example_feature_importance,
        '4': example_undersampling,
        '5': example_cross_validation,
    }
    
    if choice == '0':
        print("\n再見！")
    elif choice == '6':
        print("\n執行所有範例...")
        for func in examples.values():
            try:
                func()
            except Exception as e:
                print(f"\n錯誤: {str(e)}")
                import traceback
                traceback.print_exc()
        print("\n所有範例執行完成！")
    elif choice in examples:
        try:
            examples[choice]()
        except Exception as e:
            print(f"\n錯誤: {str(e)}")
            import traceback
            traceback.print_exc()
    else:
        print("\n無效的選項！")
    
    print("\n" + "=" * 80)
