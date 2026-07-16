---
name: aibrief
description: >-
  Fetches and presents the daily curated Korean-language AI news briefing from the
  aibrief archive — summarized research papers (arXiv, Hugging Face), model/product
  releases (OpenAI, Google, Anthropic, Meta), Hacker News & community discussion,
  YouTube, and deep-dive blogs, each with a Korean summary, a one-line "why it
  matters", and tags. Use this when the user asks for today's or this week's AI news,
  says "오늘 AI 뉴스", "AI 브리핑", "요즘 AI 소식", asks for trending AI papers, or wants to
  search the curated AI-news archive by keyword, tag, or date. Runs a bundled Python
  script that reads a public JSON archive — no API key, no network service, no cost.
license: MIT
---

# aibrief — 데일리 AI 브리핑

매일 큐레이션된 **한국어 AI 브리핑**을 조회한다. 상위 파이프라인 `aibrief`가
수집→랭킹→요약해 만든 정본을 공개 JSON 아카이브로 서빙하며, 이 스킬은 그것을
읽어 보여준다. 요약이 이미 계산돼 있어 **추가 API 호출·과금이 없다.**

## 언제 쓰나

- "오늘/이번 주 AI 뉴스", "AI 브리핑 보여줘", "요즘 뜨는 AI 논문"
- 특정 날짜의 브리핑, 특정 섹션(논문/릴리스/커뮤니티/영상/딥다이브)만
- 키워드·태그로 아카이브 검색 (예: "MCP 관련", "에이전트 태그")

## 사용법

번들 스크립트 `scripts/brief.py`를 `bash`로 실행하고 그 출력을 사용자에게 정리해
전달한다 (Python 3, 표준 라이브러리만 — 설치 불필요). 사람이 읽는 텍스트가 기본,
`--json`을 붙이면 원자료를 준다.

```bash
python3 scripts/brief.py latest                          # 최신 브리핑 전체
python3 scripts/brief.py get 2026-07-15 --section papers  # 특정일·섹션
python3 scripts/brief.py search "MCP" --tag 에이전트        # 키워드+태그 검색
python3 scripts/brief.py top --days 7                     # 최근 7일 베스트(섹션별)
python3 scripts/brief.py tags                             # 태그 목록+건수
python3 scripts/brief.py stats                            # 아카이브 개요
python3 scripts/brief.py list --limit 30                  # 발행 날짜 목록
```

`get`/`section`의 날짜에는 `latest` 또는 `today`를 쓸 수 있다.

## 데이터 모델

각 항목(`CuratedItem`)의 필드:

| 필드 | 뜻 |
|------|----|
| `section` | `papers` · `releases` · `community` · `video` · `deepdive` |
| `title_ko` / `title_en` | 한국어 / 원문 제목 |
| `summary_ko` | 2~4문장 한국어 요약 |
| `why_it_matters` | 왜 중요한지 한 줄 |
| `tags` | `LLM` · `RAG` · `에이전트` · `인프라` · `오픈소스` |
| `url` | 원문 링크 |
| `score` | 큐레이션 점수 (커뮤니티/논문은 신호 기반 밴딩, 그 외 최신성) |
| `published_at` | 원문 게시 시각 |

## 응답 지침

- 사용자에게는 **섹션별로 묶어** 제목·요약·왜중요·원문 링크를 정리해 보여준다.
- 요약·정보는 **스크립트 출력에 있는 것만** 쓴다. 없는 사실을 지어내지 않는다
  (원문을 읽지 않았다면 링크만 제시).
- 링크는 항상 원문 URL을 함께 준다.

## 데이터 출처

스크립트는 다음 공개 경로에서 읽는다(포크 시 `scripts/brief.py`의 `BASE`만 교체):
`https://raw.githubusercontent.com/parkjongmin-ddam/aibrief-mcp/main/data`
(`index.json` = 날짜 매니페스트, `search.json` = 평면 검색 인덱스,
`daily/<date>.json` = 일자 정본)
