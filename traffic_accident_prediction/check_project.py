"""
專案檢查與驗證腳本
檢查專案結構和相依套件是否正確安裝
"""

import os
import sys
from pathlib import Path


def print_header(title):
    """列印標題"""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def check_directory_structure():
    """檢查目錄結構"""
    print_header("檢查目錄結構")
    
    base_dir = Path(__file__).parent
    
    required_dirs = [
        "src",
        "config",
        "models",
        "results",
        "results/oversampling",
        "results/undersampling"
    ]
    
    all_exist = True
    for dir_name in required_dirs:
        dir_path = base_dir / dir_name
        exists = dir_path.exists()
        status = "✓" if exists else "✗"
        print(f"  [{status}] {dir_name}/")
        if not exists:
            all_exist = False
    
    return all_exist


def check_source_files():
    """檢查原始碼檔案"""
    print_header("檢查原始碼檔案")
    
    base_dir = Path(__file__).parent
    
    required_files = {
        "src/__init__.py": "套件初始化",
        "src/data_preprocessing.py": "資料預處理模組",
        "src/resampling.py": "資料重採樣模組",
        "src/models.py": "機器學習模型模組",
        "src/evaluation.py": "模型評估模組",
        "src/feature_analysis.py": "特徵分析模組",
        "config/config.py": "配置檔案",
        "main.py": "主執行程式",
        "examples.py": "使用範例",
        "requirements.txt": "相依套件清單"
    }
    
    all_exist = True
    for file_path, description in required_files.items():
        full_path = base_dir / file_path
        exists = full_path.exists()
        status = "✓" if exists else "✗"
        print(f"  [{status}] {file_path:<30} - {description}")
        if not exists:
            all_exist = False
    
    return all_exist


def check_dependencies():
    """檢查相依套件"""
    print_header("檢查相依套件")
    
    required_packages = {
        "numpy": "資料處理",
        "pandas": "資料分析",
        "sklearn": "機器學習（scikit-learn）",
        "imblearn": "不平衡資料處理",
        "catboost": "CatBoost 模型",
        "matplotlib": "資料視覺化",
        "seaborn": "進階視覺化",
        "joblib": "模型儲存"
    }
    
    all_installed = True
    for package, description in required_packages.items():
        try:
            __import__(package)
            print(f"  [✓] {package:<15} - {description}")
        except ImportError:
            print(f"  [✗] {package:<15} - {description} (未安裝)")
            all_installed = False
    
    return all_installed


def check_data_path():
    """檢查資料路徑"""
    print_header("檢查資料路徑")
    
    data_base = Path("c:/Users/USCC/Desktop/論文/dataset_standardized")
    
    required_data_dirs = [
        "臺南市道路交通事故原因傷亡統計",
        "臺南市道路交通事故當事者區分統計"
    ]
    
    all_exist = True
    for dir_name in required_data_dirs:
        dir_path = data_base / dir_name
        exists = dir_path.exists()
        status = "✓" if exists else "✗"
        print(f"  [{status}] {dir_path}")
        
        if exists:
            # 檢查是否有 JSON 檔案
            json_files = list(dir_path.glob("*.json"))
            print(f"       找到 {len(json_files)} 個 JSON 檔案")
        else:
            all_exist = False
            print(f"       警告: 資料目錄不存在！")
    
    return all_exist


def check_python_version():
    """檢查 Python 版本"""
    print_header("檢查 Python 版本")
    
    version = sys.version_info
    print(f"  Python 版本: {version.major}.{version.minor}.{version.micro}")
    
    if version.major >= 3 and version.minor >= 8:
        print(f"  [✓] Python 版本符合要求（需要 3.8+）")
        return True
    else:
        print(f"  [✗] Python 版本過舊，建議升級至 3.8 或以上")
        return False


def check_documentation():
    """檢查文件"""
    print_header("檢查文件")
    
    base_dir = Path(__file__).parent
    
    doc_files = {
        "README.md": "專案說明",
        "QUICKSTART.md": "快速啟動指南",
        "DOCUMENTATION.md": "詳細文件",
        "PROJECT_OVERVIEW.md": "專案總覽"
    }
    
    all_exist = True
    for file_name, description in doc_files.items():
        file_path = base_dir / file_name
        exists = file_path.exists()
        status = "✓" if exists else "✗"
        print(f"  [{status}] {file_name:<25} - {description}")
        if not exists:
            all_exist = False
    
    return all_exist


def run_basic_import_test():
    """執行基本匯入測試"""
    print_header("執行基本匯入測試")
    
    # 添加 src 目錄到路徑
    sys.path.insert(0, str(Path(__file__).parent / "src"))
    
    modules_to_test = [
        ("data_preprocessing", "DataPreprocessor"),
        ("resampling", "DataResampler"),
        ("models", "RandomForestModel"),
        ("models", "CatBoostModel"),
        ("evaluation", "ModelEvaluator"),
        ("feature_analysis", "FeatureAnalyzer")
    ]
    
    all_passed = True
    for module_name, class_name in modules_to_test:
        try:
            module = __import__(module_name)
            cls = getattr(module, class_name)
            print(f"  [✓] {module_name}.{class_name}")
        except Exception as e:
            print(f"  [✗] {module_name}.{class_name} - 錯誤: {str(e)}")
            all_passed = False
    
    return all_passed


def generate_report():
    """生成檢查報告"""
    print("\n" + "=" * 70)
    print("  專案檢查報告")
    print("=" * 70)
    
    checks = {
        "Python 版本": check_python_version(),
        "目錄結構": check_directory_structure(),
        "原始碼檔案": check_source_files(),
        "相依套件": check_dependencies(),
        "資料路徑": check_data_path(),
        "文件": check_documentation(),
        "模組匯入": run_basic_import_test()
    }
    
    print("\n" + "=" * 70)
    print("  檢查結果總結")
    print("=" * 70)
    
    all_passed = True
    for check_name, result in checks.items():
        status = "通過" if result else "失敗"
        symbol = "✓" if result else "✗"
        print(f"  [{symbol}] {check_name:<20} - {status}")
        if not result:
            all_passed = False
    
    print("\n" + "=" * 70)
    
    if all_passed:
        print("\n  🎉 所有檢查通過！專案已準備就緒。")
        print("\n  下一步:")
        print("    1. 執行 'python main.py' 開始完整實驗")
        print("    2. 或執行 'python examples.py' 查看使用範例")
    else:
        print("\n  ⚠️  部分檢查失敗，請修正後再執行。")
        print("\n  建議:")
        print("    1. 確認已安裝所有相依套件: pip install -r requirements.txt")
        print("    2. 確認資料檔案路徑正確")
        print("    3. 檢查 Python 版本是否符合要求（3.8+）")
    
    print("=" * 70 + "\n")
    
    return all_passed


if __name__ == "__main__":
    print("\n交通事故嚴重性預測系統 - 專案檢查")
    result = generate_report()
    sys.exit(0 if result else 1)
