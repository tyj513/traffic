Write-Host "=================================="
Write-Host "OSM 台南圖資分析環境設定"
Write-Host "=================================="

Write-Host "正在建立 Conda 虛擬環境..."

conda env create -f environment.yml

# 啟用 conda
$condaBase = conda info --base
& "$condaBase\etc\profile.d\conda.ps1"
conda activate osm_tainan

Write-Host "安裝 Python 套件 (如需)..."
pip install osmnx geopandas pandas matplotlib shapely networkx --break-system-packages

Write-Host ""
Write-Host "=================================="
Write-Host "套件安裝完成!"
Write-Host "=================================="
Write-Host ""
Write-Host "可執行的程式:"
Write-Host "1. 基礎版: python osm_tainan_analysis.py"
Write-Host "2. 進階版: python osm_tainan_advanced.py"
Write-Host ""
Write-Host "=================================="
