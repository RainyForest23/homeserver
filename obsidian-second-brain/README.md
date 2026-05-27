# Obsidian Second Brain

Obsidian 볼트를 AI 지식 허브로 구축하는 프로젝트입니다.  
iCloud를 단일 진실 소스로 사용하고, Ubuntu 서버에서 RAG 파이프라인을 운영합니다.

## 아키텍처

```
Mac Obsidian  ◄──── Syncthing ────►  Ubuntu Server (/vault/RainyForest/)
     │                                        │
     │ iCloud 자동 sync                       │ rclone (백업, 1시간)
     ▼                                        ▼
iCloud Drive 2TB                     Ollama + ChromaDB + FastAPI
(iPhone / iPad / 백업)               watchdog → 자동 인덱싱
```

| 레이어 | 도구 | 역할 | 지연 |
|--------|------|------|------|
| 실시간 | Syncthing | Mac ↔ Ubuntu P2P | ~1초 |
| 백업 | rclone | Ubuntu → iCloud | 1시간 |
| AI 검색 | Ollama + ChromaDB | RAG 쿼리 | - |
| Claude 연동 | obsidian-mcp | Claude Code ↔ 볼트 | - |

## 볼트 구조 (PARA)

```
RainyForest/
├── I. Project/       # 진행 중 프로젝트
├── II. Area/         # 지속 관심 영역
├── III. Resource/    # 참고자료·강의노트
├── IV. Archive/      # 완료·휴면
├── Daily/            # Periodic Notes
├── agent-logs/       # Ubuntu agent 자동 기록
├── Templates/        # Templater 템플릿
└── assets/           # 이미지·첨부파일
```

## Obsidian 플러그인

| 플러그인 | 역할 |
|---------|------|
| Smart Connections | 인-앱 AI 유사도 검색 |
| Obsidian Git | 버전관리 |
| Local REST API | 외부 프로그램 연동 |
| Periodic Notes | Daily/Weekly 노트 |
| Kanban | 프로젝트 보드 |
| Excalidraw | 다이어그램 |
| Homepage | 대시보드 홈 |

## RAG 서비스 (Ubuntu)

```bash
cd ~/second-brain/rag
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# 초기 인덱싱 + 감시 시작
python watcher.py

# API 서버
uvicorn server:app --host 0.0.0.0 --port 8080
```

### API 엔드포인트

```bash
# 상태 확인
curl http://server-ip:8080/status

# 자연어 검색
curl "http://server-ip:8080/query?q=ASR+세그멘테이션&top_k=3"

# 특정 파일 인덱싱
curl -X POST "http://server-ip:8080/index?path=/path/to/note.md"
```

## Agent 로그 컨벤션

Ubuntu agent가 작업 완료 시 `agent-logs/`에 자동 기록합니다.

```bash
# 로그 작성
~/second-brain/write_log.sh ironclaw asr-preprocessing completed /tmp/result.txt
```

```markdown
---
date: 2026-05-27
agent: ironclaw
task: asr-preprocessing
status: completed
tags: [agent-log, ubuntu]
---
```

Obsidian에서 Dataview로 실시간 조회:
```
TABLE agent, task, status FROM "agent-logs" SORT date DESC
```

## 설정 파일

- [설계 스펙](./design-spec.md)
- [구현 계획](./setup-plan.md)
- [RAG 소스코드](./rag/)
