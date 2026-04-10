# AI Agent Generator (深度擬真 Agent 資料生成器)

這是一個基於 Python 與 Google Gemini API (使用最新的 `google-genai` SDK 與 `gemini-2.5-flash` 模型) 開發的虛擬人物 (Agent) 資料生成器。

此專案可以幫助使用者快速產生具有高度真實感的虛擬人物設定，包含他們的身分特徵（年齡、職業、收入等）與行為特徵（價值觀、消費習慣、決策傾向等），非常適合用於行為經濟學研究、社會學模擬、或者是需要深度角色設定的各類專案。

## 專案特色

- **深度擬真的角色設定**：生成的資料確保收入、職業、決策傾向與習慣之間具有合理的邏輯關聯。
- **結構化 JSON 輸出**：直接透過 API 強制回傳結構化的 JSON 格式資料，方便後續程式處理與分析。
- **美觀的終端機輸出**：以更易讀、清爽的排版將 JSON 資料印出在終端機上。

## 取得 Google Gemini API Key

本專案依賴 Google 的 Gemini API 來生成資料，因此您需要先取得一組 API Key：
1. 前往 [Google AI Studio](https://aistudio.google.com/) 網站。
2. 使用您的 Google 帳號登入。
3. 點擊頁面左側的 **Get API key**，然後選擇 **Create API key** 來產生金鑰。
4. 將生成的那一串文字（API Key）複製起來，稍後設定環境環境時會用到。

## 詳細操作過程 (安裝與執行)

### 步驟 1：準備專案環境
1. **下載專案**：將本專案的所有檔案下載至您的電腦中（例如：存放在您的工作區資料夾中）。
2. **安裝 Python**：確保您的電腦已安裝 Python (建議版本 3.8 以上)。您可以打開終端機或命令提示字元 (cmd) 輸入 `python --version` 來確認。

### 步驟 2：開啟終端機 (Terminal) 或 命令提示字元 (CMD)
請進入您的專案目錄下（也就是能看到 `main.py` 的那一層資料夾）來開啟終端機：
- **Windows 用戶**:
  - 方法一：在專案資料夾空白處，按住鍵盤的 `Shift` 鍵不放，同時點擊「滑鼠右鍵」，然後選擇「在此處開啟 PowerShell 視窗」或「在終端機中開啟」。
  - 方法二：打開資料夾上方路徑列，直接輸入 `cmd` 然後按 Enter。
- **Mac / Linux 用戶**:
  - 打開終端機 (Terminal) 應用程式，並使用 `cd` 指令切換路徑到該資料夾內。

### 步驟 3：安裝依賴套件
在終端機視窗中，輸入以下指令並按下 Enter 鍵，安裝專案需要的官方套件：
```bash
pip install -r requirements.txt
```
*(補充：這會幫您安裝 `google-genai` 和 `python-dotenv`。如果您熟悉 Python 虛擬環境，也建議您可以先建立並啟動虛擬環境 (venv) 後再進行安裝。)*

### 步驟 4：設定環境變數檔案 (.env)
1. 在專案的根目錄下，建立一個名為 `.env` 的檔案。
   *(Windows 小提醒：如果遇到系統不允許直接建立開頭為「點」的檔案，您可以打開「記事本」，內容輸入完畢後選擇「另存新檔」，將存檔類型選為「所有檔案」，並將檔名命名為 `.env`)*
2. 使用記事本或您的程式編輯器打開 `.env` 檔案。
3. 將以下內容貼入，並把 `your_api_key_here` 替換成您在步驟 1 取得的真實 Google API Key：
   ```env
   GOOGLE_API_KEY=your_api_key_here
   ```
4. 儲存檔案並關閉。

### 步驟 5：執行程式生成資料
一切準備就緒後，回到您的終端機視窗，輸入以下指令執行主程式：

```bash
python main.py
```
稍等幾秒鐘由 Google Gemini 進行生成，結束後就會在終端機畫面上印出 **3 筆** 深度擬真的人物資料。

### 進階：自訂生成的數量

您可以輕易地使用 `--num` 參數來指定想要生成的 Agent 數量。例如，我們想要一次生成 5 筆資料：

```bash
python main.py --num 5
```

## 產出資料結構說明

程式生成的每一筆 Agent 資料都會包含兩個主要屬性：`identity` (身分) 與 `characteristics` (特徵)。

- **Identity (身分)**:
  - `name`: 姓名
  - `age`: 年齡
  - `occupation`: 職業
  - `salary`: 個人預估月薪
  - `household_income`: 家庭預估總月收入
  - `vehicle_ownership`: 車輛擁有情況描述

- **Characteristics (特徵)**:
  - `attitude`: 生活或工作上的態度 (如：完美主義者)
  - `habit`: 最能代表個性的日常習慣
  - `decision_making`: 決策傾向 (如：衝動購物、依賴評價)
  - `economic_preference`: 經濟偏好 (如：保守理財、積極投資)
  - `trade_offs`: 面臨資源有限時的權衡取捨 (如：寧願通勤也要省錢)

## 使用技術與依賴

- Python 3.x
- [google-genai](https://pypi.org/project/google-genai/) (Google Gemini API 官方最新 SDK)
- [python-dotenv](https://pypi.org/project/python-dotenv/) (用於載入環境變數)
