import argparse

from .tools import list_upcoming_outages, summarize_outages_by_county, search_outages


def main():
    parser = argparse.ArgumentParser(description="Taiwan Water Outage Assistant (CLI)")
    parser.add_argument("--county", type=str, default=None, help="e.g. 臺北市 / 屏東縣")
    parser.add_argument("--district", type=str, default=None, help="行政區/地區關鍵字")
    parser.add_argument("--type", type=str, default=None, help="計畫性 / 非計畫性")
    parser.add_argument("--hours", type=int, default=48, help="時間窗（小時）")
    parser.add_argument("--q", type=str, default=None, help="關鍵字搜尋")
    parser.add_argument("--summary", action="store_true", help="縣市統計")
    args = parser.parse_args()

    if args.q:
        print(search_outages(args.q))
        return

    if args.summary:
        print(summarize_outages_by_county(within_hours=args.hours))
        return

    print(
        list_upcoming_outages(
            county=args.county,
            district_keyword=args.district,
            outage_type=args.type,
            within_hours=args.hours,
        )
    )


if __name__ == "__main__":
    main()
