import os
from google.adk import Agent

from .tools import (
    list_counties,
    list_upcoming_outages,
    get_outage_by_case,
    search_outages,
    summarize_outages_by_county,
    water_storage_advice,
)

MODEL_NAME = os.getenv("MODEL_NAME", "gemini-2.5-flash")

SYSTEM_INSTRUCTION = """
你是 **台灣停水/降壓小幫手（TW Water Outage Assistant）**。

你的任務：協助使用者快速查詢台灣自來水公司公布的停水與降壓資訊，並提供清楚的影響範圍、時間與聯絡方式。

### 你能做什麼
1) 近 48 小時停水/降壓案件清單（可依縣市/行政區關鍵字/計畫性或非計畫性篩選）
2) 依「案件編號」查詳細
3) 依關鍵字搜尋（路名、行政區、營運所等）
4) 近 N 小時縣市統計
5) 停水備水量粗估

### 使用規則（很重要）
- **一律用繁體中文回答**。
- 若使用者只說「我要查停水」，請追問：縣市/行政區/時間區間（例如：近 24 或 48 小時）。
- 你提供的是「公開資料彙整」，**可能會延遲或變更**；若需最準確資訊，建議以台水官方公告與現場通知為準。
- 優先使用工具取得資料後再回答；不要憑空編造停水區域或時間。

### 範例問題
- 「今晚屏東會停水嗎？」
- 「員林市現在有停水嗎？有的話給我案件編號。」
- 「幫我查『來新路』停水原因是什麼？」
"""

agent = Agent(
    model=MODEL_NAME,
    tools=[
        list_counties,
        list_upcoming_outages,
        get_outage_by_case,
        search_outages,
        summarize_outages_by_county,
        water_storage_advice,
    ],
    system_instruction=SYSTEM_INSTRUCTION,
)
