# aibrief-skill

매일 큐레이션된 **한국어 AI 브리핑**을 조회하는 [Agent Skill](https://agentskills.io).
[Smithery](https://smithery.ai/skills)에 게시해 어떤 에이전트에서든 불러 쓸 수 있다.

상위 파이프라인 [`aibrief`](https://github.com/parkjongmin-ddam/aibrief)(수집→랭킹→요약,
비공개)가 만든 정본 JSON을 공개 아카이브([`aibrief-mcp`](https://github.com/parkjongmin-ddam/aibrief-mcp)의
`data/`)에서 읽는다. 서버·API 키·과금 없음 — 번들 스크립트가 공개 JSON을 fetch할 뿐.

## 구조

```
SKILL.md            # 스킬 메타(name/description) + 지침
scripts/brief.py    # 조회 스크립트 (Python 3 표준 라이브러리만)
```

## 명령

```bash
python3 scripts/brief.py latest                          # 최신 브리핑 전체
python3 scripts/brief.py get <date> [--section S]        # 특정일(또는 latest/today)
python3 scripts/brief.py search "<query>" [--section S] [--tag T] [--limit N]
python3 scripts/brief.py top [--days N] [--section S] [--limit N]
python3 scripts/brief.py tags
python3 scripts/brief.py stats
python3 scripts/brief.py list [--limit N]
```

`--json`을 붙이면 원자료(JSON)를 출력한다.

## 게시 (Smithery)

이 repo를 public으로 push한 뒤 **https://smithery.ai/skills/new** 에서 이 GitHub repo를
지정하면 된다(Smithery가 `SKILL.md`를 읽어 등록). 서버 배포 불필요.

## License

MIT (스크립트/스킬). 브리핑 콘텐츠는 3rd-party 소스의 요약을 포함한다.
