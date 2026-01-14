# 🚀 快速啟動指南

## 第一次使用（推薦使用虛擬環境）

### 步驟 1：打開終端

在 Mac 上，按 `Command + 空格`，輸入「終端」或「Terminal」

### 步驟 2：進入專案目錄

```bash
cd /Users/erichuang/Documents/code/cursor/app/3_math_game
```

### 步驟 3：創建虛擬環境（只需要做一次）

```bash
python3 -m venv venv
```

### 步驟 4：啟用虛擬環境

```bash
source venv/bin/activate
```

啟用成功後，您會看到命令提示符前面出現 `(venv)` 字樣。

### 步驟 5：安裝依賴（只需要做一次）

```bash
pip install -r requirements.txt
```

或者：

```bash
pip install streamlit streamlit-extras
```

### 步驟 6：啟動遊戲

```bash
streamlit run app.py
```

遊戲會自動在瀏覽器開啟！🎮

## 之後使用

之後每次使用時執行以下步驟：

```bash
# 1. 進入專案目錄
cd /Users/erichuang/Documents/code/cursor/app/3_math_game

# 2. 啟用虛擬環境
source venv/bin/activate

# 3. 啟動遊戲
streamlit run app.py
```

## 退出虛擬環境

當您用完遊戲後，可以退出虛擬環境：

```bash
deactivate
```

## 停止遊戲

在終端按 `Control + C` 即可停止

## 為什麼使用虛擬環境？

✅ **優點：**
- 避免套件衝突
- 保持專案依賴獨立
- 不影響系統 Python
- 更容易管理和部署

## 疑難排解

### 如果顯示「找不到 streamlit」

確保已啟用虛擬環境：

```bash
source venv/bin/activate
pip install streamlit streamlit-extras
```

### 如果顯示「找不到 Python」

```bash
# 安裝 Python 3
brew install python3
```

### 如果瀏覽器沒有自動開啟

手動訪問：http://localhost:8501

## 📁 專案結構

```
3_math_game/
├── app.py              ← 主程式
├── requirements.txt    ← 套件清單
├── README.md          ← 專案說明
├── QUICKSTART.md      ← 本文件
├── TESTING.md         ← 測試指南
├── idea.md            ← 設計構思
└── sounds/            ← 音效資料夾
    └── README.md      ← 音效說明
```

## 🎵 添加音效（可選）

1. 參考 `sounds/README.md` 下載音效
2. 將以下檔案放入 `sounds/` 資料夾：
   - `correct.mp3` - 答對音效
   - `wrong.mp3` - 答錯音效
   - `celebrate.mp3` - 慶祝音效

沒有音效檔案遊戲仍可正常運行！

## 🎮 遊戲說明

- 總共 10 題乘法題目
- 每題 5 秒時間限制
- 從 3 個選項中選擇答案
- 答對有叮咚聲，答錯有逼逼聲
- 全對會有撒花慶祝！🎉

祝您的女兒玩得開心！❤️
