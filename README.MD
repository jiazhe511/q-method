# 🧠 Q-Methodology Online Research Platform
# Q 方法論線上研究平台 (Python/Flask)

這是一個基於 Python Flask 框架開發的全功能 Q 方法論研究工具。
系統支援 **多專案管理**，整合了**前台問卷收集 (兩階段分類)**、**後台研究設計 (CMS)** 以及 **自動化統計分析儀表板**，讓研究者能夠從頭到尾獨立完成專業的 Q 方法研究。

---

## ✨ 核心功能 (Key Features)

### 1. 📝 受試者填答系統 (Front-end)
* **兩階段分類法 (2-Step Sort)**：模擬真實操作，先進行粗略分類（同意/中立/反對），再進行詳細排序。
* **拖曳排序 (Drag & Drop)**：使用 SortableJS 技術，提供流暢的卡片拖曳體驗。
* **動態金字塔架構**：網頁根據後台設定，自動生成對應數量的分類格子。
* **質性訪談 (Post-Sort Interview)**：提交前自動詢問受試者對於兩極端卡片的看法。
* **防呆機制**：自動檢查每個格子的容量上限，防止填答錯誤。

### 2. 🔧 後台管理系統 (Admin CMS)
* **多研究專案管理**：可同時建立並管理多個不同的研究專案 (Multi-Study Support)。
* **視覺化研究設計**：不需寫程式，透過介面即可設定量表範圍 (Range) 與每個分數的容量。
* **即時預覽**：設定金字塔結構時，可即時預覽分佈形狀 (Bar Chart)。
* **數據匯出**：一鍵匯出完整 Excel 報表（包含分數矩陣、訪談內容、題目對照）。
* **資料管理**：即時監控樣本數，並支援一鍵重置資料庫。

### 3. 📊 自動化分析儀表板 (Dashboard)
* **相關係數熱力圖 (Heatmap)**：視覺化呈現受試者之間的觀點相似度 (Pearson Correlation)。
* **因素分析 (Factor Analysis)**：
    * 自動執行 PCA (Principal Component Analysis)。
    * 支援 Varimax 轉軸。
    * 自動計算因素負荷量 (Factor Loadings)。
* **觀點特徵萃取**：
    * 使用 Z-Score 標準化與加權平均法 (Weighted Average)。
    * 自動列出每個觀點類型 (Factor Type) 「最同意」與「最反對」的題目。

---

## 🛠️ 安裝指南 (首次使用)

如果您是第一次在電腦上執行此專案，請依照以下步驟設定環境。

### 1. 安裝 Python
請確保您的電腦已安裝 [Python](https://www.python.org/downloads/) (建議版本 3.8 以上)。

### 2. 建立專案環境
開啟終端機 (Terminal) 或 VS Code，進入專案資料夾：


# 建立虛擬環境 (Virtual Environment)
python -m venv venv

### 3. 啟動虛擬環境
Windows:venv\Scripts\activate
Mac / Linux:source venv/bin/activate
(成功啟動後，指令列最前方會出現綠色的 (venv) 字樣)
### 4. 安裝必要套件複製並執行以下指令，一次安裝所有依賴庫（包含 Excel 處理套件 openpyxl）：
pip install flask pandas numpy seaborn matplotlib factor_analyzer openpyxl


## 🚀 啟動與操作流程
### 1. 啟動伺服器
在虛擬環境 (venv) 下執行：python app.py
當看到 Running on http://127.0.0.1:5000 代表啟動成功。

### 2. 操作流程
打開瀏覽器，依照以下順序操作：
步驟,頁面,網址,功能說明
1,專案大廳,http://127.0.0.1:5000/admin,建立一個新的研究專案。
2,單一研究後台,(由大廳點選進入),設定該研究的題目、金字塔結構。
3,受試者填答,/study/<id>,將此連結傳給受試者進行填答。
4,分析儀表板,/study/<id>/dashboard,查看即時統計分析與圖表。


### 3. 關閉伺服器在終端機視窗中，按下鍵盤組合鍵：Ctrl + C

### 4. 退出虛擬環境若要結束開發工作，可輸入：deactivate

## 📂 檔案結構說明PlaintextQ-Method-Project/
│
├── app.py                  # 核心後端程式 (Flask, 分析演算法, 資料庫邏輯)
├── qstudy.db               # SQLite 資料庫 (系統自動生成)
├── README.md               # 專案說明文件
│
├── static/                 # 靜態檔案
│   └── css/
│       └── style.css       # 全站統一樣式表 (美化介面用)
│
└── templates/              # 前端網頁模板 (HTML/JS)
    ├── admin_lobby.html    # 後台：專案大廳 (管理所有研究)
    ├── admin_study.html    # 後台：單一研究管理 (題目與設定)
    ├── sort.html           # 前台：兩階段問卷填答頁
    └── dashboard.html      # 分析：數據儀表板

## ❓ 常見問題排除 (Troubleshooting)
### Q1: 儀表板顯示 "Singular Matrix" 或出現天文數字？
原因：測試數據過於完美（例如多位受試者填得完全一模一樣，或完全相反），導致數學矩陣無法計算反矩陣。
解法：請到前台使用不同暱稱，隨意亂填一份「排列順序不一樣」的問卷，再次重新整理儀表板即可消除錯誤。

### Q2: VS Code 裡面的 HTML 充滿紅色錯誤？
原因：VS Code 誤將 Python Jinja2 模板語法 ({{ ... }}) 當作 JavaScript 檢查。
解法：這不影響程式執行。程式碼中已使用 <script type="application/json"> 技術優化，若仍有紅線提示可忽略。

### Q3: 修改了資料庫結構報錯？
解法：若您修改了 app.py 中的資料表欄位，請直接刪除 qstudy.db 檔案，重新執行 python app.py，系統會自動建立全新的資料庫結構。

## 📝 開發者筆記
前端框架：Bootstrap 5, SortableJS, Google Fonts (Noto Sans TC)
後端框架：Flask
數據分析：Pandas, NumPy, FactorAnalyzer
圖表繪製：Matplotlib, Seaborn
資料匯出：OpenPyXL
參考網站：https://qmethodsoftware.com/