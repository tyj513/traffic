"""
修復 threadpoolctl 問題的臨時腳本
"""

import subprocess
import sys

print("正在修復 threadpoolctl 相關問題...")
print("\n選項 1: 降級 threadpoolctl 版本")
print("選項 2: 設置環境變數繞過問題")
print("選項 3: 在程式中設置 n_jobs=1 避免多線程")

print("\n建議先嘗試選項 1:")
print("執行命令: pip install threadpoolctl==3.1.0")

choice = input("\n是否現在執行選項 1? (y/n): ")

if choice.lower() == 'y':
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "threadpoolctl==3.1.0"], check=True)
        print("\n✓ 安裝完成!")
        print("請重新執行 'python main.py'")
    except Exception as e:
        print(f"\n✗ 安裝失敗: {e}")
        print("\n請手動執行: pip install threadpoolctl==3.1.0")
else:
    print("\n請手動執行以下命令之一:")
    print("1. pip install threadpoolctl==3.1.0")
    print("2. 或在程式開頭加入: import os; os.environ['OMP_NUM_THREADS'] = '1'")
