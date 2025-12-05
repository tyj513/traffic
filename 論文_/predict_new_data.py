"""
交通事故嚴重性預測 - 預測新數據
使用訓練好的模型進行預測
"""

import pandas as pd
import pickle
from accident_severity_prediction import AccidentSeverityPredictor

def predict_accident_severity(predictor, accident_data):
    """
    預測單筆事故的嚴重程度
    
    Parameters:
    -----------
    predictor : AccidentSeverityPredictor
        已訓練的預測器
    accident_data : dict
        事故資料
    
    Returns:
    --------
    dict : 預測結果
    """
    # 特徵名稱
    feature_names = ['month', 'time', 'weather', 'speed', 'road_type', 
                    'sign', 'location', 'reason', 'gender', 'age', 'vehicle']
    
    # 轉換為 DataFrame
    df = pd.DataFrame([accident_data])
    
    # 確保欄位順序正確
    X = df[feature_names]
    
    # 預測 (需要模型物件，此處為示範)
    severity_map = {1: '死亡', 2: '受傷', 3: '未受傷'}
    
    # 實際使用時需要傳入訓練好的模型
    # prediction = model.predict(X)[0]
    
    return {
        'data': accident_data,
        'features': X.to_dict('records')[0]
    }


def example_predictions():
    """示範預測範例"""
    
    # 範例 1: 機車騎士在交叉路口的事故
    example1 = {
        'month': 6,           # 6月
        'time': 14,           # 下午2點
        'weather': 1,         # 晴天
        'speed': 40,          # 速限40
        'road_type': 1,       # 交叉路口
        'sign': 2,            # 有號誌
        'location': 1,        # 都市
        'reason': 6,          # 未注意車前狀態
        'gender': 1,          # 男性
        'age': 25,            # 25歲
        'vehicle': 2          # 機車
    }
    
    # 範例 2: 行人在路段的事故
    example2 = {
        'month': 12,          # 12月
        'time': 20,           # 晚上8點
        'weather': 3,         # 雨天
        'speed': 50,          # 速限50
        'road_type': 2,       # 路段
        'sign': 1,            # 無號誌
        'location': 2,        # 鄉村
        'reason': 8,          # 行人疏失
        'gender': 2,          # 女性
        'age': 65,            # 65歲
        'vehicle': 3          # 行人
    }
    
    # 範例 3: 小客車在高速限道路
    example3 = {
        'month': 3,           # 3月
        'time': 8,            # 早上8點
        'weather': 1,         # 晴天
        'speed': 60,          # 速限60
        'road_type': 2,       # 路段
        'sign': 1,            # 無號誌
        'location': 1,        # 都市
        'reason': 1,          # 超速
        'gender': 1,          # 男性
        'age': 35,            # 35歲
        'vehicle': 1          # 小客車
    }
    
    examples = [
        ('機車騎士在交叉路口', example1),
        ('行人在雨天路段', example2),
        ('小客車超速', example3)
    ]
    
    print("="*80)
    print("預測範例")
    print("="*80)
    
    for name, data in examples:
        print(f"\n{name}:")
        print(f"  月份: {data['month']}月")
        print(f"  時間: {data['time']}時")
        print(f"  天氣: {['晴', '陰', '雨'][data['weather']-1]}")
        print(f"  車種: {['小客車/小貨車', '機車', '行人', '其他'][data['vehicle']-1]}")
        print(f"  年齡: {data['age']}歲")
        print(f"  性別: {['男', '女'][data['gender']-1]}")
        
        # 這裡需要先訓練模型才能預測
        # result = predict_accident_severity(predictor, data)
        # print(f"  預測結果: {result['severity']}")


def interactive_prediction():
    """互動式預測"""
    print("="*80)
    print("交通事故嚴重性預測 - 互動模式")
    print("="*80)
    
    print("\n請輸入事故資料:")
    
    try:
        accident_data = {
            'month': int(input("發生月份 (1-12): ")),
            'time': int(input("發生時間 (0-23): ")),
            'weather': int(input("天氣 (1=晴, 2=陰, 3=雨): ")),
            'speed': int(input("速限 (0-100): ")),
            'road_type': int(input("事故位置 (1=交叉路口, 2=路段, 3=其他): ")),
            'sign': int(input("號誌類型 (1=無號誌, 2=有號誌, 3=行人號誌, 4=閃光號誌): ")),
            'location': int(input("地點 (1=都市, 2=鄉村): ")),
            'reason': int(input("肇因 (1=超速, 2=闖紅燈, 3=跟車過近, 4=車道錯誤, 5=未禮讓, 6=其他駕駛因素, 7=機件故障, 8=行人疏失, 9=設施缺陷, 10=其他): ")),
            'gender': int(input("性別 (1=男, 2=女): ")),
            'age': int(input("年齡: ")),
            'vehicle': int(input("車種 (1=小客車/小貨車, 2=機車, 3=行人, 4=其他): "))
        }
        
        print("\n您輸入的資料:")
        for key, value in accident_data.items():
            print(f"  {key}: {value}")
        
        print("\n提示: 需要先訓練模型才能進行預測")
        print("請執行 run_prediction.py 訓練模型")
        
    except ValueError:
        print("輸入格式錯誤，請輸入數字")


def main():
    """主程序"""
    print("選擇模式:")
    print("1. 查看預測範例")
    print("2. 互動式預測")
    
    choice = input("\n請選擇 (1 或 2): ")
    
    if choice == '1':
        example_predictions()
    elif choice == '2':
        interactive_prediction()
    else:
        print("無效的選擇")


if __name__ == "__main__":
    main()
