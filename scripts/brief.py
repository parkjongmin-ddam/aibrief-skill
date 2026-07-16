#!/usr/bin/env python3
"""aibrief 데일리 AI 브리핑 조회 — 표준 라이브러리만 (추가 의존성 0).

공개 아카이브(raw GitHub)의 정본 JSON을 읽어 오늘/특정일 브리핑·검색·
top_items·태그·통계를 출력한다. API 키·네트워크 서비스 불필요.

사용 예:
    python3 scripts/brief.py latest
    python3 scripts/brief.py get 2026-07-15 --section papers
    python3 scripts/brief.py search "MCP" --tag 에이전트 --limit 10
    python3 scripts/brief.py top --days 7
    python3 scripts/brief.py tags
    python3 scripts/brief.py stats
    python3 scripts/brief.py list --limit 30
모든 명령에 --json 을 붙이면 원자료(JSON)를 그대로 출력한다.
"""
from __future__ import annotations

import argparse
import json
import sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

# 데이터 소스(공개 repo raw). 포크 시 이 URL 만 바꾸면 됨.
BASE = "https://raw.githubusercontent.com/parkjongmin-ddam/aibrief-mcp/main/data"

SECTIONS = ["papers", "releases", "community", "video", "deepdive"]
LABEL = {
    "papers": "📄 논문",
    "releases": "🚀 릴리스",
    "community": "💬 커뮤니티",
    "video": "🎬 영상",
    "deepdive": "🔬 딥다이브",
}


def _get(path: str):
    url = f"{BASE}/{path}"
    try:
        req = Request(url, headers={"User-Agent": "aibrief-skill"})
        with urlopen(req, timeout=20) as r:
            return json.load(r)
    except HTTPError as e:
        sys.exit(f"[fetch 실패] HTTP {e.code}: {url}")
    except (URLError, TimeoutError) as e:
        sys.exit(f"[fetch 실패] {e}: {url}")


def manifest():
    return _get("index.json")  # 최신순(내림차순)


def resolve_date(date: str) -> str:
    m = manifest()
    if not m:
        sys.exit("발행된 브리핑이 없습니다.")
    if date in ("latest", "today"):
        return m[0]["date"]
    if not any(e["date"] == date for e in m):
        sys.exit(f"{date} 브리핑 없음. 최신: {m[0]['date']}")
    return date


def emit(obj, as_json: bool, render):
    if as_json:
        print(json.dumps(obj, ensure_ascii=False, indent=2))
    else:
        render(obj)


def fmt_item(it: dict, idx: int | None = None) -> str:
    head = f"{idx}. " if idx else "- "
    lines = [f"{head}{it['title_ko']}", f"   {it['url']}"]
    if it.get("summary_ko"):
        lines.append(f"   {it['summary_ko']}")
    if it.get("why_it_matters"):
        lines.append(f"   💬 {it['why_it_matters']}")
    if it.get("tags"):
        lines.append(f"   🏷️ {', '.join(it['tags'])}")
    return "\n".join(lines)


def render_brief(date: str, items: list[dict]) -> None:
    print(f"# {date} AI 브리핑 · 총 {len(items)}건\n")
    for s in SECTIONS:
        group = [it for it in items if it.get("section") == s]
        if not group:
            continue
        print(f"## {LABEL[s]} ({len(group)})")
        for i, it in enumerate(group, 1):
            print(fmt_item(it, i))
            print()


# ─── 명령 ────────────────────────────────────────────────────────────────────
def cmd_latest(a):
    d = resolve_date("latest")
    items = _get(f"daily/{d}.json")
    emit({"date": d, "items": items}, a.json, lambda o: render_brief(o["date"], o["items"]))


def cmd_get(a):
    d = resolve_date(a.date)
    items = _get(f"daily/{d}.json")
    if a.section:
        items = [it for it in items if it.get("section") == a.section]
    emit({"date": d, "items": items}, a.json, lambda o: render_brief(o["date"], o["items"]))


def cmd_search(a):
    rows = _get("search.json")  # (date, score) 내림차순
    toks = a.query.lower().split()

    def hay(r):
        return "\n".join(
            [r["title_en"], r["title_ko"], r["summary_ko"], r["why_it_matters"], " ".join(r["tags"])]
        ).lower()

    hits = [
        r
        for r in rows
        if (not a.section or r["section"] == a.section)
        and (not a.tag or a.tag in r["tags"])
        and all(t in hay(r) for t in toks)
    ]
    total = len(hits)
    hits = hits[: a.limit]

    def render(_):
        print(f"# 검색 '{a.query}' · {total}건 중 상위 {len(hits)}\n")
        for i, r in enumerate(hits, 1):
            print(f"{i}. [{r['date']}·{r['section']}] {r['title_ko']}")
            print(f"   {r['url']}")
            if r.get("why_it_matters"):
                print(f"   💬 {r['why_it_matters']}")
            print()

    emit({"query": a.query, "total": total, "results": hits}, a.json, render)


def cmd_top(a):
    rows = _get("search.json")
    dates = sorted({r["date"] for r in rows}, reverse=True)[: a.days]
    dset = set(dates)
    win = [r for r in rows if r["date"] in dset]
    window = {"days": len(dates), "dates": dates}

    if a.section:
        items = sorted(
            [r for r in win if r["section"] == a.section], key=lambda r: r["score"], reverse=True
        )[: a.limit]
        obj = {"window": window, "section": a.section, "items": items}

        def render(_):
            print(f"# 최근 {len(dates)}일 top · {LABEL[a.section]}\n")
            for i, r in enumerate(items, 1):
                print(f"{i}. [{r['date']}] {r['title_ko']}  (score {r['score']:.2f})")
                print(f"   {r['url']}\n")

        emit(obj, a.json, render)
        return

    sections = {
        s: sorted([r for r in win if r["section"] == s], key=lambda r: r["score"], reverse=True)[
            : a.limit
        ]
        for s in SECTIONS
    }

    def render(_):
        print(f"# 최근 {len(dates)}일 top (섹션별)\n")
        for s in SECTIONS:
            if not sections[s]:
                continue
            print(f"## {LABEL[s]}")
            for i, r in enumerate(sections[s], 1):
                print(f"{i}. [{r['date']}] {r['title_ko']}  (score {r['score']:.2f})")
                print(f"   {r['url']}")
            print()

    emit({"window": window, "sections": sections}, a.json, render)


def cmd_tags(a):
    rows = _get("search.json")
    counts: dict[str, int] = {}
    for r in rows:
        for t in r["tags"]:
            counts[t] = counts.get(t, 0) + 1
    tags = sorted(({"tag": k, "count": v} for k, v in counts.items()), key=lambda x: -x["count"])
    emit(
        {"tags": tags},
        a.json,
        lambda _: print("\n".join(f"{t['tag']}: {t['count']}" for t in tags)),
    )


def cmd_stats(a):
    rows = _get("search.json")
    dates = sorted({r["date"] for r in rows})
    by_section: dict[str, int] = {}
    by_tag: dict[str, int] = {}
    for r in rows:
        by_section[r["section"]] = by_section.get(r["section"], 0) + 1
        for t in r["tags"]:
            by_tag[t] = by_tag.get(t, 0) + 1
    obj = {
        "total_days": len(dates),
        "total_items": len(rows),
        "earliest": dates[0] if dates else None,
        "latest": dates[-1] if dates else None,
        "by_section": by_section,
        "by_tag": by_tag,
    }

    def render(_):
        print(f"총 {obj['total_days']}일 · {obj['total_items']}건 ({obj['earliest']} ~ {obj['latest']})")
        print("섹션별:", by_section)
        print("태그별:", by_tag)

    emit(obj, a.json, render)


def cmd_list(a):
    m = manifest()[: a.limit]
    emit(
        {"count": len(m), "days": m},
        a.json,
        lambda _: print("\n".join(f"{e['date']}  ({e['total']}건)" for e in m)),
    )


def main():
    p = argparse.ArgumentParser(description="aibrief 데일리 AI 브리핑 조회")
    p.add_argument("--json", action="store_true", help="원자료(JSON) 출력")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("latest", help="최신 브리핑 전체")

    g = sub.add_parser("get", help="특정일 브리핑")
    g.add_argument("date", help='YYYY-MM-DD 또는 "latest"/"today"')
    g.add_argument("--section", choices=SECTIONS)

    s = sub.add_parser("search", help="아카이브 검색")
    s.add_argument("query")
    s.add_argument("--section", choices=SECTIONS)
    s.add_argument("--tag")
    s.add_argument("--limit", type=int, default=20)

    t = sub.add_parser("top", help="최근 N일 베스트")
    t.add_argument("--days", type=int, default=7)
    t.add_argument("--section", choices=SECTIONS)
    t.add_argument("--limit", type=int, default=10)

    sub.add_parser("tags", help="태그 목록+건수")
    sub.add_parser("stats", help="아카이브 개요")

    ls = sub.add_parser("list", help="발행 날짜 목록")
    ls.add_argument("--limit", type=int, default=60)

    a = p.parse_args()
    {
        "latest": cmd_latest,
        "get": cmd_get,
        "search": cmd_search,
        "top": cmd_top,
        "tags": cmd_tags,
        "stats": cmd_stats,
        "list": cmd_list,
    }[a.cmd](a)


if __name__ == "__main__":
    main()
