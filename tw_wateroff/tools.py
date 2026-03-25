import logging
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

import requests

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Official open data endpoints (Taiwan Water Corporation / Ministry of Economic Affairs Water Resources Agency)
WATEROFF_JSON_URL = "https://web.water.gov.tw/wateroffapi/openData/export/json"
WATEROFF_CSV_URL = "https://web.water.gov.tw/wateroffapi/openData/export/csv-utf8"


def _parse_dt(value: str) -> Optional[datetime]:
    """Parse datetime string like '2026-03-25 23:00:00'."""
    if not value or value in {"null", "None"}:
        return None
    try:
        return datetime.strptime(value.strip(), "%Y-%m-%d %H:%M:%S")
    except Exception:
        return None


def _fetch_wateroff_records(timeout: int = 12) -> List[Dict[str, Any]]:
    """Fetch raw outage records from official open data endpoint."""
    try:
        resp = requests.get(WATEROFF_JSON_URL, timeout=timeout)
        resp.raise_for_status()
        data = resp.json()
        if isinstance(data, list):
            return data
        return []
    except Exception as e:
        logger.error(f"Failed to fetch water outage data: {e}")
        return []


def list_counties() -> str:
    """List all counties/cities appearing in current outage records."""
    records = _fetch_wateroff_records()
    if not records:
        return "目前無法取得停水資料（請稍後再試）。"

    counties = sorted({r.get("影響縣市") for r in records if r.get("影響縣市") and r.get("影響縣市") != "null"})
    return "可查詢的縣市（依目前資料）:\n- " + "\n- ".join(counties)


def get_outage_by_case(case_id: str) -> str:
    """Get a single outage item by 案件編號."""
    records = _fetch_wateroff_records()
    if not records:
        return "目前無法取得停水資料（請稍後再試）。"

    case_id = case_id.strip()
    for r in records:
        if str(r.get("案件編號", "")).strip() == case_id:
            return _format_outage_detail(r)

    return f"找不到案件編號 {case_id} 的資料。"


def search_outages(keyword: str, limit: int = 10) -> str:
    """Search outages by keyword in area/reason fields."""
    records = _fetch_wateroff_records()
    if not records:
        return "目前無法取得停水資料（請稍後再試）。"

    kw = keyword.strip()
    if not kw:
        return "請提供要搜尋的關鍵字（例如：路名、行政區、營運所）。"

    hits: List[Dict[str, Any]] = []
    for r in records:
        blob = " ".join(
            [
                str(r.get("影響縣市", "")),
                str(r.get("影響行政區", "")),
                str(r.get("停水地區", "")),
                str(r.get("停水原因", "")),
                str(r.get("降壓地區", "")),
                str(r.get("區處", "")),
                str(r.get("場所", "")),
            ]
        )
        if kw in blob:
            hits.append(r)
            if len(hits) >= max(1, min(limit, 50)):
                break

    if not hits:
        return f"找不到包含「{kw}」的停水/降壓案件。"

    lines = [f"🔎 關鍵字搜尋：{kw}（最多 {len(hits)} 筆）"]
    for r in hits:
        lines.append(_format_outage_brief(r))
    return "\n".join(lines)


def list_upcoming_outages(
    county: Optional[str] = None,
    district_keyword: Optional[str] = None,
    outage_type: Optional[str] = None,
    within_hours: int = 48,
    limit: int = 10,
) -> str:
    """List outages happening now or within the next N hours.

    Args:
        county: e.g., "臺北市", "屏東縣". Partial match supported.
        district_keyword: partial match for 影響行政區/停水地區.
        outage_type: "計畫性" or "非計畫性" (optional).
        within_hours: time window from now.
        limit: max items to show.

    Returns:
        Human-readable summary.
    """
    records = _fetch_wateroff_records()
    if not records:
        return "目前無法取得停水資料（請稍後再試）。"

    now = datetime.now()
    window_end = now + timedelta(hours=max(1, min(within_hours, 168)))

    def _match(r: Dict[str, Any]) -> bool:
        start = _parse_dt(str(r.get("案件日期時間", "")))
        end = _parse_dt(str(r.get("恢復日期時間", "")))
        if not start or not end:
            return False

        # overlap with [now, window_end]
        if end < now or start > window_end:
            return False

        if county:
            c = str(r.get("影響縣市", ""))
            if county.replace("台", "臺") not in c:
                return False

        if outage_type:
            if outage_type not in str(r.get("案件類型", "")):
                return False

        if district_keyword:
            blob = " ".join([str(r.get("影響行政區", "")), str(r.get("停水地區", ""))])
            if district_keyword not in blob:
                return False

        return True

    matched = [r for r in records if _match(r)]
    matched.sort(key=lambda r: _parse_dt(str(r.get("案件日期時間", ""))) or datetime.max)

    if not matched:
        parts = [f"⏱️ 近 {within_hours} 小時"]
        if county:
            parts.append(f"縣市={county}")
        if district_keyword:
            parts.append(f"行政區/地區包含={district_keyword}")
        if outage_type:
            parts.append(f"類型={outage_type}")
        return "查無符合條件的停水/降壓案件（" + "、".join(parts) + "）。"

    show = matched[: max(1, min(limit, 30))]
    header = [f"🚰 停水/降壓案件（目前或近 {within_hours} 小時）", f"資料來源：台灣自來水公司 open data（{WATEROFF_JSON_URL}）"]

    lines = []
    for r in show:
        lines.append(_format_outage_brief(r))

    if len(matched) > len(show):
        lines.append(f"…（共 {len(matched)} 筆，已顯示前 {len(show)} 筆；可加上 county / district_keyword / outage_type 篩選）")

    return "\n".join(header + lines)


def summarize_outages_by_county(within_hours: int = 48) -> str:
    """Summarize number of outages by county in the next N hours."""
    records = _fetch_wateroff_records()
    if not records:
        return "目前無法取得停水資料（請稍後再試）。"

    now = datetime.now()
    window_end = now + timedelta(hours=max(1, min(within_hours, 168)))

    counts: Dict[str, int] = {}
    for r in records:
        start = _parse_dt(str(r.get("案件日期時間", "")))
        end = _parse_dt(str(r.get("恢復日期時間", "")))
        if not start or not end:
            continue
        if end < now or start > window_end:
            continue

        county = str(r.get("影響縣市", ""))
        if not county or county == "null":
            continue
        counts[county] = counts.get(county, 0) + 1

    if not counts:
        return f"近 {within_hours} 小時內，資料中未顯示任何停水/降壓案件。"

    items = sorted(counts.items(), key=lambda x: (-x[1], x[0]))
    lines = [f"📌 近 {within_hours} 小時停水/降壓案件縣市統計："]
    for county, n in items:
        lines.append(f"- {county}: {n} 筆")
    lines.append("\n想看明細：可用 list_upcoming_outages(county=...)。")
    return "\n".join(lines)


def water_storage_advice(people: int = 1, days: float = 1.0) -> str:
    """Give simple water storage advice.

    This is a practical guideline, not an official instruction.
    """
    people = max(1, min(int(people), 20))
    days = max(0.5, min(float(days), 7.0))

    # Rule of thumb: 3L drinking + 15L basic living per person per day (very rough)
    drink = 3.0
    living = 15.0
    total_per_person = drink + living
    total = total_per_person * people * days

    return (
        "🧴 停水備水建議（粗估，非官方標準）\n"
        f"- 人數：{people} 人\n"
        f"- 目標天數：{days:g} 天\n"
        f"- 建議備水量：每人每日約 {total_per_person:g} L（飲用 {drink:g} L + 基本生活 {living:g} L）\n"
        f"- 合計約：{total:.0f} L\n\n"
        "實務小提醒：先裝滿洗衣桶/浴缸（清潔用），飲用水請用乾淨容器密封保存。"
    )


def _format_outage_brief(r: Dict[str, Any]) -> str:
    case_id = r.get("案件編號", "")
    county = r.get("影響縣市", "")
    admin = r.get("影響行政區", "")
    start = r.get("案件日期時間", "")
    end = r.get("恢復日期時間", "")
    typ = r.get("案件類型", "")
    households = r.get("影響戶數", "")

    return (
        f"- 🧾 {case_id} | {typ} | {county} {admin}\n"
        f"  🕒 {start} → {end} | 👥 影響戶數：約 {households} 戶\n"
        f"  🔎 可用 get_outage_by_case(case_id='{case_id}') 看詳細"
    )


def _format_outage_detail(r: Dict[str, Any]) -> str:
    case_id = r.get("案件編號", "")
    typ = r.get("案件類型", "")
    timed = r.get("定時案件", "")
    duration = r.get("案件時長(小時)", "")

    org = r.get("區處", "")
    place = r.get("場所", "")
    phone = r.get("連絡電話", "")

    county = r.get("影響縣市", "")
    admin = r.get("影響行政區", "")
    outage_area = r.get("停水地區", "")
    outage_reason = r.get("停水原因", "")
    pressure_area = r.get("降壓地區", "")
    pressure_reason = r.get("降壓原因", "")

    start = r.get("案件日期時間", "")
    end = r.get("恢復日期時間", "")
    households = r.get("影響戶數", "")

    lines = [
        f"🚰 **停水/降壓案件詳情**",
        f"- 案件編號：{case_id}",
        f"- 類型：{typ}（定時案件：{timed}，時長：約 {duration} 小時）",
        f"- 時間：{start} → {end}",
        f"- 影響：{county} {admin} | 影響戶數：約 {households} 戶",
        "",
        f"📍 停水地區：{outage_area}",
        f"🧾 停水原因：{outage_reason}",
        "",
        f"📉 降壓地區：{pressure_area}",
        f"🧾 降壓原因：{pressure_reason}",
        "",
        f"☎️ 聯絡：{org} / {place} / {phone}",
        f"🔗 資料來源：{WATEROFF_JSON_URL}",
    ]
    return "\n".join(lines)
