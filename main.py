import os
import json
import argparse
import random
import time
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

# --- 人口結構統計參數 (配額設定) ---
GENDER_RATIO = {"男": 47.90, "女": 52.10}

AGE_STRUCT = {
    (0, 4): 2.30,   (5, 9): 4.62,   (10, 14): 5.46, (15, 19): 3.81,
    (20, 24): 4.35, (25, 29): 5.32, (30, 34): 5.85, (35, 39): 6.19,
    (40, 44): 8.32, (45, 49): 8.33, (50, 54): 7.53, (55, 59): 7.68,
    (60, 64): 7.77, (65, 69): 7.15, (70, 74): 6.31, (75, 79): 3.71,
    (80, 84): 2.69, (85, 89): 1.64, (90, 94): 0.73, (95, 99): 0.20,
    (100, 104): 0.02
}

def generate_demographics(num: int):
    """依照人口結構比例，隨機分配這批 Agent 的性別與年齡"""
    genders = random.choices(
        population=list(GENDER_RATIO.keys()),
        weights=list(GENDER_RATIO.values()),
        k=num
    )
    age_brackets = random.choices(
        population=list(AGE_STRUCT.keys()),
        weights=list(AGE_STRUCT.values()),
        k=num
    )
    # 從年齡區間中隨機挑選一個具體歲數
    ages = [random.randint(b[0], b[1]) for b in age_brackets]
    return [{"gender": g, "age": a} for g, a in zip(genders, ages)]

def generate_agents(num: int):
    # 預先由程式根據統計比例分配所有的性別與年齡配額
    demographics = generate_demographics(num)
    demographics_str = "\n    ".join([f"人物 {i+1}: 性別 {d['gender']}, 年齡 {d['age']}歲" for i, d in enumerate(demographics)])

    prompt = f"""
    你是一個專業的行為經濟學與社會學虛擬人物設定助手。
    請幫我生成 {num} 筆虛擬人物 (agent) 的資料。
    
    【重要配額限制】
    我已經根據真實世界的人口結構統計資料，為這 {num} 個虛擬人物分配好了特定的性別與年齡如下：
    {demographics_str}
    
    請「嚴格遵守」上述每一位人物的性別與年齡設定，並基於這些條件，合理推斷他們的背景特徵，例如幼童的職業可為幼稚園/學生、薪水為 0 等。
    人物需具備高度的真實感，他們的收入、職業、決策傾向與習慣之間必須合理與其年齡及性別符合邏輯關聯，並像真實存在的人。
    
    每筆資料必須是以 JSON 格式輸出，要有以下兩個主要物件分類：
    
    1. "identity" (身分):
        - "name" (字串，姓名，需符合其性別與年齡時代感)
        - "gender" (字串，請填入我分配的性別)
        - "age" (整數，請填入我分配的年齡)
        - "occupation" (字串，具體真實的職業。孩童可填學生，長者可填退休/無業)
        - "salary" (整數，預估個人月薪，以台幣計算。學生或無業請填 0)
        - "household_income" (整數，預估家庭總月收入，以台幣計算)
        - "vehicle_ownership" (字串，車輛擁有情況，請具體描述)
        
    2. "characteristics" (特徵):
        - "attitude" (字串，生活或是學習/工作上的態度)
        - "habit" (字串，日常中最能代表其個性的習慣)
        - "decision_making" (字串，決策傾向，例如：依賴父母決策、容易受網路影響)
        - "economic_preference" (字串，經濟偏好，例如：無經濟能力、保守存錢)
        - "trade_offs" (字串，面臨資源有限時的權衡取捨)
    
    請直接回傳純 JSON 陣列 (Array)，不能包含 markdown 的 ```json 等多餘字元。確保返回的陣列中包含剛好 {num} 個物件。
    """
    
    max_retries = 3
    for attempt in range(max_retries):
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
            err_msg = str(e).lower()
            if "503" in err_msg or "unavailable" in err_msg or "high demand" in err_msg:
                if attempt < max_retries - 1:
                    wait_time = (attempt + 1) * 5
                    print(f"[伺服器忙碌中] 遇到 503 錯誤，稍等 {wait_time} 秒後自動重試 ({attempt+1}/{max_retries-1})...")
                    time.sleep(wait_time)
                    continue
            print(f"生成資料時發生錯誤: {e}")
            return None

if __name__ == "__main__":
    # 稍微預設生成數量降至 3 筆，內容多看起來版面比較清爽
    parser = argparse.ArgumentParser(description='深度擬真 Agent 資料生成器')
    parser.add_argument('--num', type=int, default=3, help='要生成的 Agent 數量 (預設為 3)')
    parser.add_argument('--output', type=str, default='agents.json', help='產出的資料存檔檔名 (預設為 agents.json)')
    args = parser.parse_args()
    
    print(f"正在使用 Google Gemini API 生成 {args.num} 筆深度 Agent 資料...\n")
    agents = generate_agents(args.num)
    
    if agents:
        print("🎉 生成結果：")
        print("=" * 70)
        for i, agent in enumerate(agents, 1):
            identity = agent.get("identity", {})
            chars = agent.get("characteristics", {})
            print(f"🕵️  Agent {i:02d}: {identity.get('name', '無名氏')} ({identity.get('gender', '未知')} / {identity.get('age', '?')}歲) - {identity.get('occupation', '未知職業')}")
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
            
        # 儲存結果為 JSON 檔案
        with open(args.output, "w", encoding="utf-8") as f:
            json.dump(agents, f, ensure_ascii=False, indent=4)
        print(f"\n✅ 資料已成功儲存至 {args.output}")
    else:
        print("未能成功生成資料。")

