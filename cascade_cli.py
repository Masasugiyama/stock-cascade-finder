import os, json, urllib.request
from typing import List, Optional
from pydantic import BaseModel

class StockCandidate(BaseModel):
    ticker: str
    name: str
    market: str
    role: str
    reason: str

class CascadeResult(BaseModel):
    theme: str
    upstream: List[StockCandidate]
    tier1: List[StockCandidate]
    tier2: List[StockCandidate]
    tier3_unexpected: List[StockCandidate]
    source: str

def _load_env_key() -> str:
    key = os.getenv("GEMINI_API_KEY", "").strip()
    if key:
        return key
    if os.path.exists(".env"):
        with open(".env", encoding="utf-8-sig") as f:
            for line in f:
                if line.startswith("GEMINI_API_KEY="):
                    return line.split("=", 1)[1].strip().strip('"').strip("'")
    return ""


def _normalize_cascade_payload(parsed, theme: str) -> dict:
    buckets = {"upstream": [], "tier1": [], "tier2": [], "tier3_unexpected": []}
    allowed = set(StockCandidate.model_fields.keys()) if hasattr(StockCandidate, "model_fields") else None

    def _to_candidate(item: dict, tier: str) -> dict:
        ticker = str(item.get("ticker") or item.get("code") or item.get("symbol") or "").strip()
        name = str(item.get("name") or item.get("company") or item.get("category") or "").strip()
        market = str(item.get("market") or "JP/US").strip()
        reason = str(
            item.get("reason")
            or item.get("rationale")
            or item.get("description")
            or f"{theme}に関連する候補"
        ).strip()
        role = str(item.get("role") or f"{tier} ({market})").strip()
        raw_obj = {
            "ticker": ticker,
            "name": name,
            "market": market,
            "role": role,
            "reason": reason,
            "rationale": reason,
        }
        if allowed:
            return {k: v for k, v in raw_obj.items() if k in allowed}
        return raw_obj

    if isinstance(parsed, dict):
        for k in buckets:
            raw = parsed.get(k, [])
            if isinstance(raw, list):
                for item in raw:
                    if isinstance(item, dict):
                        buckets[k].append(_to_candidate(item, k))
    elif isinstance(parsed, list):
        for item in parsed:
            if isinstance(item, dict):
                cat = str(item.get("category") or "tier1")
                key = cat if cat in buckets else "tier1"
                buckets[key].append(_to_candidate(item, key))
    return {"theme": theme, **buckets}

def run_cascade(theme: str, model: str = "gemini-flash-lite-latest") -> CascadeResult:
    key = _load_env_key()
    if not key:
        return CascadeResult(
            theme=theme,
            upstream=[StockCandidate(ticker="FALLBACK", name="ローカル仮データ", market="JP", role="upstream", reason="GEMINI_API_KEY 未設定のためフォールバック表示")],
            tier1=[], tier2=[], tier3_unexpected=[], source="local-fallback"
        )
    prompt = (
        f"テーマ「{theme}」の連想受益株を upstream, tier1, tier2, tier3_unexpected に分けてJSONで返してください。"
        "各要素は ticker, name, market, role, reason を持つ配列にしてください。"
    )
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"
    import re, time, urllib.error
    payload = json.dumps({"contents": [{"parts": [{"text": f"テーマ「{theme}」の株式サプライチェーン連想銘柄を、必ずJSONオブジェクト形式で返してください。キーは upstream, tier1, tier2, tier3_unexpected の4つとし、各配列に {{\"ticker\": \"...\", \"name\": \"...\", \"market\": \"JP/US\", \"rationale\": \"...\"}} のオブジェクトを2〜3件ずつ入れてください。\n" + prompt}]}], "generationConfig": {"responseMimeType": "application/json"}}).encode("utf-8")
    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"}, method="POST")
    for i in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            break
        except urllib.error.HTTPError as e:
            if e.code == 503 and i < 2:
                time.sleep(2 * (i + 1))
                continue
            raise
    text = data["candidates"][0]["content"]["parts"][0]["text"].strip()
    start = text.find("{")
    if start != -1:
        parsed, _ = json.JSONDecoder().raw_decode(text[start:])
    else:
        parsed = json.loads(text)
    norm = _normalize_cascade_payload(parsed, theme)
    return CascadeResult(
        theme=theme,
        upstream=[StockCandidate(**x) for x in norm["upstream"]],
        tier1=[StockCandidate(**x) for x in norm["tier1"]],
        tier2=[StockCandidate(**x) for x in norm["tier2"]],
        tier3_unexpected=[StockCandidate(**x) for x in norm["tier3_unexpected"]],
        source=f"gemini:{model}"
    )


def main() -> None:
    import argparse
    parser = argparse.ArgumentParser(description="Stock Cascade Finder CLI")
    parser.add_argument("theme", nargs="?", default="防衛ドローン", help="抽出テーマ")
    parser.add_argument("--model", default="gemini-3.5-flash-lite", help="Gemini モデル名")
    parser.add_argument("--json", action="store_true", help="JSON形式で出力")
    args = parser.parse_args()
    result = run_cascade(args.theme, args.model)
    if args.json:
        print(result.model_dump_json(indent=2))
    else:
        print(f"[{result.theme}] ({result.source})")
        for tier in ("upstream", "tier1", "tier2", "tier3_unexpected"):
            items = getattr(result, tier)
            print(f"- {tier}: {len(items)}件")
            for it in items:
                print(f"  * {it.ticker} {it.name} ({it.market}) - {it.reason}")

if __name__ == "__main__":
    main()
