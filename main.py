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
    你是一個資料生成助手。
    請幫我隨機且多樣化地生成 {num} 筆虛擬人物 (agent) 的資料，包含不同年齡層、學歷及性別分佈。
    每筆資料必須是以 JSON 格式輸出，要有以下三個屬性：
    - "age" (整數，代表年齡，範圍建議在 18 到 80 歲)
    - "education" (字串，代表學歷，例如：高中、大學、碩士、博士等)
    - "gender" (字串，代表性別，例如：男、女)
    
    輸出應為包含多個物件的 JSON 陣列 (Array)。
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
    # 設定命令列參數
    parser = argparse.ArgumentParser(description='Agent 資料生成器')
    parser.add_argument('--num', type=int, default=5, help='要生成的 Agent 數量 (預設為 5)')
    args = parser.parse_args()
    
    print(f"正在使用新版 Google GenAI SDK 呼叫 gemini-3-flash 生成 {args.num} 筆 Agent 資料...\n")
    agents = generate_agents(args.num)
    
    if agents:
        print("生成結果：")
        print("-" * 50)
        for i, agent in enumerate(agents, 1):
            print(f"Agent {i:02d} | 年齡: {agent.get('age'):>2}歲 | 學歷: {agent.get('education'):<4} | 性別: {agent.get('gender')}")
        print("-" * 50)
    else:
        print("未能成功生成資料。")
