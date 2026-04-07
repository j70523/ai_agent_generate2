import os
import json
import argparse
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

def generate_agents(num: int):
    prompt = f"""
    你是一個專業的行為經濟學與社會學虛擬人物設定助手。
    請幫我隨機且多樣化地生成 {num} 筆虛擬人物 (agent) 的資料。
    人物需具備高度的真實感，他們的收入、職業、決策傾向與習慣之間必須合理且具有邏輯關聯，並像真實存在的人。
    
    每筆資料必須是以 JSON 格式輸出，要有以下兩個主要物件分類：
    
    1. "identity" (身分):
        - "name" (字串，姓名，例如：王小明)
        - "age" (整數，年齡，範圍大約 18~85)
        - "occupation" (字串，具體真實的職業，例如：急診室護理師、接案平面設計師)
        - "salary" (整數，預估個人月薪，以台幣計算)
        - "household_income" (整數，預估家庭總月收入，以台幣計算)
        - "vehicle_ownership" (字串，車輛擁有情況，請具體描述，例如：無車機車代步、10年二手國產車、進口豪華休旅車)
        
    2. "characteristics" (特徵):
        - "attitude" (字串，生活或是工作上的態度，例如：完美主義者，對工作要求高但容易焦慮)
        - "habit" (字串，日常中最能代表其個性的習慣，例如：每天都會記帳到個位數、習慣把薪水花光買名牌)
        - "decision_making" (字串，決策傾向，例如：極度依賴網路評價、容易受朋友推薦影響而衝動購物)
        - "economic_preference" (字串，經濟偏好，例如：保守型只放定存、積極操作虛擬貨幣與槓桿)
        - "trade_offs" (字串，面臨資源有限時的權衡取捨，例如：為了提早退休願意忍受每日通勤 2 小時、寧願月光也要享受高品質旅遊)
    
    請直接回傳純 JSON 陣列 (Array)，不能包含 markdown 的 ```json 等多餘字元。
    """
    
    try:
        # 使用新版的 SDK 呼叫 API，並支援強制的 JSON 格式設定
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
            )
        )
        
        # 解析返回的 JSON 字串
        text = response.text.strip()
        data = json.loads(text)
        return data
    except Exception as e:
        print(f"生成資料時發生錯誤: {e}")
        return None

if __name__ == "__main__":
    # 稍微預設生成數量降至 3 筆，內容多看起來版面比較清爽
    parser = argparse.ArgumentParser(description='深度擬真 Agent 資料生成器')
    parser.add_argument('--num', type=int, default=3, help='要生成的 Agent 數量 (預設為 3)')
    args = parser.parse_args()
    
    print(f"正在使用 Google Gemini API 生成 {args.num} 筆深度 Agent 資料...\n")
    agents = generate_agents(args.num)
    
    if agents:
        print("🎉 生成結果：")
        print("=" * 70)
        for i, agent in enumerate(agents, 1):
            identity = agent.get("identity", {})
            chars = agent.get("characteristics", {})
            print(f"🕵️  Agent {i:02d}: {identity.get('name', '無名氏')} ({identity.get('age', '?')}歲) - {identity.get('occupation', '未知職業')}")
            print("  ▍身分 (Identity)")
            print(f"    ├─ 個人月薪: {identity.get('salary', 0):,} 元")
            print(f"    ├─ 家庭月入: {identity.get('household_income', 0):,} 元")
            print(f"    └─ 車輛擁有: {identity.get('vehicle_ownership', '未知')}")
            print("  ▍特徵 (Characteristics)")
            print(f"    ├─ 態    度: {chars.get('attitude', '未知')}")
            print(f"    ├─ 習    慣: {chars.get('habit', '未知')}")
            print(f"    ├─ 決策傾向: {chars.get('decision_making', '未知')}")
            print(f"    ├─ 經濟偏好: {chars.get('economic_preference', '未知')}")
            print(f"    └─ 權衡取捨: {chars.get('trade_offs', '未知')}")
            print("=" * 70)
    else:
        print("未能成功生成資料。")
