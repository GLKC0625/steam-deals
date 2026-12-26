"""抓取 Steam 台灣區目前特價中的遊戲，輸出 data/deals.json。只用 Python 標準函式庫。"""
import json, os, sys, time, urllib.parse, urllib.request

API = "https://api.steampowered.com/IStoreQueryService/Query/v1/"
PAGE = 500          # 每次抓幾筆
MAX_PAGES = 300     # 安全上限

def fetch_page(start):
    body = {
        "query": {"start": start, "count": PAGE, "filters": {
            "released_only": True,
            "type_filters": {"include_games": True},
            "price_filters": {"min_discount_percent": 1},
        }},
        "context": {"language": "tchinese", "country_code": "TW"},
        "data_request": {"include_assets": True, "include_reviews": True},
    }
    url = API + "?" + urllib.parse.urlencode({"input_json": json.dumps(body, separators=(",", ":"))})
    req = urllib.request.Request(url, headers={"User-Agent": "steam-deals/1.0"})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)["response"]
        except Exception as e:
            if attempt == 4:
                raise
            print(f"第 {start} 筆抓取失敗（{e}），稍後重試", file=sys.stderr)
            time.sleep(5 * 2 ** attempt)

def parse(item, now):
    opt = item.get("best_purchase_option") or {}
    pct = int(opt.get("discount_pct") or 0)
    appid = item.get("appid") or item.get("id")
    if not appid or pct <= 0 or "final_price_in_cents" not in opt:
        return None
    ends = [int(d["discount_end_date"]) for d in opt.get("active_discounts", []) if d.get("discount_end_date")]
    end = min(ends) if ends else 0
    if end and end <= now:
        return None
    final = int(opt["final_price_in_cents"]) / 100
    original = int(opt.get("original_price_in_cents") or opt["final_price_in_cents"]) / 100
    assets = item.get("assets") or {}
    img = ""
    if assets.get("asset_url_format") and assets.get("header"):
        img = assets["asset_url_format"].replace("${FILENAME}", assets["header"])
    review = (item.get("reviews") or {}).get("summary_filtered") or {}
    # 欄位順序需與 index.html 一致
    return [appid, item.get("name", ""), pct, final, original, end, img,
            int(review.get("review_count") or 0), int(review.get("percent_positive") or 0)]

def main():
    now = int(time.time())
    games, start, total = {}, 0, None
    for _ in range(MAX_PAGES):
        res = fetch_page(start)
        total = res.get("metadata", {}).get("total_matching_records", total)
        items = res.get("store_items", [])
        for item in items:
            row = parse(item, now)
            if row:
                games[row[0]] = row
        start += PAGE
        print(f"已處理 {min(start, total or start)}/{total}，特價遊戲 {len(games)} 款")
        if (total is not None and start >= total) or (total is None and not items):
            break
        time.sleep(1)
    # 抓到 0 筆代表 Steam 改版或異常：讓流程失敗，保留網站上的舊資料
    if not games:
        sys.exit("沒有抓到任何特價資料，停止更新")
    os.makedirs("site/data", exist_ok=True)
    with open("site/data/deals.json", "w", encoding="utf-8") as f:
        json.dump({"updated": now, "games": list(games.values())}, f, ensure_ascii=False, separators=(",", ":"))
    print(f"完成：{len(games)} 款")

if __name__ == "__main__":
    main()
