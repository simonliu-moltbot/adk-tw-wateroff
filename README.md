# 💧 台灣停水/降壓小幫手（Google ADK）

一個以 **Google ADK (Agent Development Kit)** 打造的台灣生活型 AI 代理，串接台灣自來水公司公開資料，協助你快速查詢 **停水 / 降壓** 案件、影響範圍與恢復時間。

- 資料來源（官方 Open Data）：
  - JSON: https://web.water.gov.tw/wateroffapi/openData/export/json
  - CSV: https://web.water.gov.tw/wateroffapi/openData/export/csv-utf8

> 注意：此專案提供的是「公開資料彙整」與便民查詢介面，資訊可能延遲或臨時變更；若需最準確資訊，仍請以台水官方公告與現場通知為準。

---

## ✅ 快速開始（繁中）

### 1) 需求
- Python 3.11+
- 或 Docker

### 2) 設定環境變數
建立 `.env`：
```bash
GOOGLE_API_KEY=YOUR_KEY_HERE
# Optional
MODEL_NAME=gemini-2.5-flash
```

### 3) Web UI（推薦）
```bash
make dev
```
然後打開： http://localhost:8000

### 4) Docker
```bash
make build
make run
```

### 5) CLI 測試
```bash
python -m tw_wateroff.main --summary --hours 48
python -m tw_wateroff.main --county 屏東縣 --hours 48
python -m tw_wateroff.main --q 來新路
```

---

## 🇺🇸 English

### What is this?
A Google ADK agent that helps users query Taiwan water outage / low-pressure events using official open data.

### Setup
Create `.env`:
```bash
GOOGLE_API_KEY=YOUR_KEY_HERE
MODEL_NAME=gemini-2.5-flash
```

### Run (Web UI)
```bash
make dev
```
Open: http://localhost:8000

### Run (Docker)
```bash
make build
make run
```

### CLI
```bash
python -m tw_wateroff.main --summary --hours 48
```
