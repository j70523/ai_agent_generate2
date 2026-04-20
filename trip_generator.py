import os
import json
import argparse
import time
from datetime import datetime
from dotenv import load_dotenv
from google import genai
from google.genai import types

# 載入 .env 檔案中的環境變數
load_dotenv()

# 取出 Google API Key
api_key = os.getenv("GOOGLE_API_KEY")

if not api_key or api_key == "your_api_key_here":
    print("錯誤：請先在 .env 檔案中填寫正確的 GOOGLE_API_KEY")
    exit(1)

# 初始化新版的 genai Client
client = genai.Client(api_key=api_key)

def generate_trip_chain(agent, date_str):
    """根據 Agent 特徵與日期生成當日的旅次鍊"""
    identity = agent.get("identity", {})
    chars = agent.get("characteristics", {})
    
    agent_info = f"""
    姓名: {identity.get('name', '未知')}
    性別: {identity.get('gender', '未知')}
    年齡: {identity.get('age', 0)}歲
    職業: {identity.get('occupation', '未知')}
    個人月薪: {identity.get('salary', 0)}元
    家庭月收: {identity.get('household_income', 0)}元
    車輛擁有: {identity.get('vehicle_ownership', '未知')}
    生活態度: {chars.get('attitude', '未知')}
    日常習慣: {chars.get('habit', '未知')}
    決策傾向: {chars.get('decision_making', '未知')}
    經濟偏好: {chars.get('economic_preference', '未知')}
    權衡取捨: {chars.get('trade_offs', '未知')}
    """
    
    prompt = f"""
    你是一個專業的人類行為模擬與城市交通分析專家。
    以下有一位虛擬人物(Agent)的背景身分資料與特徵：
    {agent_info}
    
    現在的情境日期是: {date_str} (請自行判斷這天是平日還是假日，並安排這天合理的生活行程)。
    
    請根據這個人的職業、年齡與個性，推斷他/她在這一天從離開家門開始，直到最後回到家的完整「一整天的旅次鍊(Trip Chain)」。
    旅次鍊是一連串的起點與迄點，代表他去了哪裡。例如：家->學校->餐廳->家。每個地點只要一個簡單的名詞(例如：家, 公司, 學校, 超市, 餐廳 等)。
    
    請回傳純 JSON 格式的陣列(Array)，陣列中的每一個物件代表一個旅次，必須包含以下兩個欄位：
    - "origin" (字串，出發地點的類型)
    - "destination" (字串，抵達地點的類型)
    
    注意：
    1. 第一個旅次的 origin 應該要是 "家" (除非這個人的屬性很特殊晚上不回家)。
    2. 最後一個旅次的 destination 應該要是 "家"。
    3. 每個旅次的 origin 必須與上一個旅次的 destination 相同。
    4. 請回傳純 JSON 的陣列，不要有 ```json 或是多餘的 markdown。
    """
    
    max_retries = 3
    for attempt in range(max_retries):
        try:
            response = client.models.generate_content(
                model='gemini-2.5-flash',
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                )
            )
            text = response.text.strip()
            data = json.loads(text)
            return data
        except Exception as e:
            err_msg = str(e).lower()
            if "503" in err_msg or "unavailable" in err_msg or "high demand" in err_msg:
                if attempt < max_retries - 1:
                    wait_time = (attempt + 1) * 5
                    print(f"    ⚠️ [伺服器忙碌中] 503 錯誤，等待 {wait_time} 秒後自動為 {identity.get('name', '未知')} 重試 ({attempt+1}/{max_retries-1})...")
                    time.sleep(wait_time)
                    continue
            print(f"為 {identity.get('name', '未知')} 生成旅次時發生錯誤: {e}")
            return None

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Agent 旅次鍊生成模組')
    parser.add_argument('--input', type=str, default='agents.json', help='輸入的 Agent JSON 檔案路徑 (預設為 agents.json)')
    parser.add_argument('--output', type=str, default='agents_with_trips.json', help='輸出加上旅次鍊的 JSON 檔案路徑 (預設為 agents_with_trips.json)')
    parser.add_argument('--date', type=str, default=datetime.now().strftime('%Y-%m-%d'), help='模擬的日期 (YYYY-MM-DD)，預設為今天')
    args = parser.parse_args()

    if not os.path.exists(args.input):
        print(f"錯誤：找不到輸入檔案 {args.input}。請先執行 main.py 生成 Agent 並儲存為 json 檔。")
        exit(1)

    with open(args.input, "r", encoding="utf-8") as f:
        agents = json.load(f)

    # 判斷是星期幾，讓印出來的訊息更清楚
    date_obj = datetime.strptime(args.date, '%Y-%m-%d')
    weekday_str = ["星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日"][date_obj.weekday()]

    print(f"模擬情境日期: {args.date} ({weekday_str})")
    print(f"開始為 {len(agents)} 位 Agent 生成一天的旅次鍊...\n")
    print("-" * 50)

    for idx, agent in enumerate(agents):
        name = agent.get('identity', {}).get('name', f"Agent_{idx+1}")
        print(f"正在生成 {name} ({agent.get('identity', {}).get('occupation', '未知職業')}) 的旅次鍊...")
        
        trips = generate_trip_chain(agent, args.date)
        if trips:
            agent['trip_chain'] = trips
            # 將旅次轉為 字串箭頭格式 來呈現，讓結果更易讀
            if isinstance(trips, list) and len(trips) > 0:
                locations = [trips[0].get('origin', '?')] + [t.get('destination', '?') for t in trips]
                path_str = " ➔ ".join(locations)
                print(f"  ✅ 旅次鍊設定完成：\n     {path_str}\n")
            else:
                 print(f"  ⚠️ LLM 生成的旅次格式不如預期。\n")
        else:
            print(f"  ❌ 旅次鍊生成失敗。\n")

    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(agents, f, ensure_ascii=False, indent=4)
        
    print("-" * 50)
    print(f"🎉 所有結果已經儲存至 {args.output}")
