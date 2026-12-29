# 여덟 상태 v0.1.0 — Playwright 검증 결과

- 실행: 2026-12-30T02:02:26.247101+09:00
- 대상: `file:///workspace/work/ai-eight-states/index.html`
- 검증 항목: **89/89 PASS**, 실패 0
- 콘솔 에러 0 · pageerror 0 · 외부 요청 0

| # | 결과 | 검증 항목 | 확인값 |
|---:|---|---|---|
| 1 | PASS | lang=ko · 제목에 '여덟 상태' | 여덟 상태 — AI 기능 출시 전 체크 |
| 2 | PASS | 8개 상태 섹션 | 8 sections |
| 3 | PASS | 상태 이름 8개가 명세와 일치 | 첫 사용 · 빈 상태 \| 로딩 · 스트리밍 대기 \| 부분 성공 · 불확실 \| 환각 · 근거 부족 \| 거절 · 안전 차단 \| 오류 · 타임아웃 · 폴백 \| 수정 · 피드백 · 재시도 \| 사람 인계 · 취소 · 삭제 |
| 4 | PASS | 총 48개 항목 | 48 items |
| 5 | PASS | 출시 차단 20개 · 권장 28개 | 차단 20 · 권장 28 |
| 6 | PASS | 항목 ID s1-1~s8-6 고유 | unique 48 · idsOk True |
| 7 | PASS | 모든 항목에 판정 버튼 3개(통과/실패/해당 없음)와 메모 입력 |  |
| 8 | PASS | 차례 링크 8개 | 8 |
| 9 | PASS | 프리셋 3장 (rag · image · blank) | ['rag', 'image', 'blank'] |
| 10 | PASS | 프리셋 카드 점수 표시 — 76점 / 88점 | 76점출시 차단 4개 남음 / 88점출시 차단 2개 남음 |
| 11 | PASS | 외부 리소스 태그 0개 | script/link/img/iframe 0 |
| 12 | PASS | 데스크톱 가로 오버플로 없음 | overflow=0 |
| 13 | PASS | 초기 점수 0 · 출시 보류 | 0 · 출시 보류 |
| 14 | PASS | 초기 집계 0/0/0/48 · 남은 차단 20개 | {'pass': '0', 'fail': '0', 'na': '0', 'unchecked': '48'} · 남은 출시 차단 20개 |
| 15 | PASS | 초기 차단 경고 문구 | 출시 차단 항목 20개가 아직 남아 있어요. |
| 16 | PASS | 통과 클릭 → 가중치 2점 반영 (2/68 → 3점), 남은 차단 19 | 3점 · {'pass': '1', 'fail': '0', 'na': '0', 'unchecked': '47'} · 남은 출시 차단 19개 |
| 17 | PASS | 통과한 항목이 차단 경고 목록에서 빠짐 | ['미확인첫 사용 · 빈 상태에서 다음에 할 행동 버튼이 하나는 눈에 띄게 있다', "미확인첫 사용 · 빈 상태와 'AI 호출 실패 후 빈 화면'을 구분한다"] |
| 18 | PASS | 실패로 전환 → 0점, 남은 차단 20개 | 0점 · {'pass': '0', 'fail': '1', 'na': '0', 'unchecked': '47'} · 남은 출시 차단 20개 |
| 19 | PASS | 실패 카드 data-verdict=fail · aria-pressed=true | fail / true |
| 20 | PASS | 선택한 판정을 다시 누르면 미확인으로 해지 | {'pass': '0', 'fail': '0', 'na': '0', 'unchecked': '48'} |
| 21 | PASS | 해당 없음(N/A)은 분모에서 제외 (2/67 → 3점) | 3점 · {'pass': '1', 'fail': '0', 'na': '1', 'unchecked': '46'} |
| 22 | PASS | 차단 항목 두 개 통과 → 4/67 → 6점 | 6점 · 남은 출시 차단 18개 |
| 23 | PASS | 메모 입력이 상태에 저장됨 | {'verdict': 'pass', 'memo': '첫 화면 확인 필요'} |
| 24 | PASS | 프로젝트 이름·팀 입력이 상태에 저장됨 | {'feature': '테스트 기능', 'team': 'QA 팀'} |
| 25 | PASS | 차단 20개 모두 통과 · 권장 미확인 → 차단 경고 0개, '권장 항목 점검' 60점 | 권장 항목 점검 · 60점 · {'pass': '20', 'fail': '0', 'na': '1', 'unchecked': '27'} · 남은 출시 차단 없음 |
| 26 | PASS | 전 항목 통과(N/A 1 제외) → 100점 · '출시 가능' | 출시 가능 · 100점 · {'pass': '47', 'fail': '0', 'na': '1', 'unchecked': '0'} |
| 27 | PASS | 점수 링 100% (dashoffset ≈ 0) | offset=0 |
| 28 | PASS | 출시 차단 1개 실패 → 97점이어도 '출시 보류' (Blocker 게이트) | 출시 보류 · 97점 · 출시 차단 항목 1개가 아직 남아 있어요. |
| 29 | PASS | 새로고침 후 판정·메모·이름 복원 (97점 · 출시 보류) | 97점 · feature='테스트 기능' · memo='첫 화면 확인 필요' · s2-2=fail |
| 30 | PASS | 데스크톱 빈 흐름 콘솔 에러 0 · pageerror 0 | console 0 · pageerror 0 |
| 31 | PASS | 빈 흐름 네트워크 요청은 index.html 1건뿐 | 2 requests: ['file:///workspace/work/ai-eight-states/index.html'] |
| 32 | PASS | RAG 프리셋 → 76점 · 출시 보류 · 35/12/1/0 | 76점 · 출시 보류 · {'pass': '35', 'fail': '12', 'na': '1', 'unchecked': '0'} |
| 33 | PASS | RAG 프리셋 남은 차단 4개 · 목록 2개 + '외 2개' | 남은 출시 차단 4개 · 외 2개 더 있어요. |
| 34 | PASS | RAG 프리셋 실패 항목 '실패' 태그 표시 | ["실패로딩·대기 · 스트리밍 중에는 '멈추기' 버튼을 항상 누를 수 있다", "실패환각·근거 · 최신 정보나 외부 지식이 필요한 질문은 '문서 근거'와 '미리 학습한 지식'을 섞지 않는다"] |
| 35 | PASS | RAG 프리셋 기능 이름·팀 자동 입력 | 사내 규정 RAG 챗봇 / 프로덕트 · 3인 |
| 36 | PASS | RAG 프리셋 항목 판정·메모 채워짐 (s2-2 실패, s1-4 N/A) | 스트리밍 중 멈추기 버튼이 응답이 끝나야 활성화됨. 첫 토큰 전부터 눌려야 함 |
| 37 | PASS | 차례 진행 표시 — s1 '통과 4 · 남음 1' | 통과 4 · 남음 1 |
| 38 | PASS | 프리셋 불러오기 토스트에 되돌리기 버튼 | 'AI 요약·RAG 챗봇 출시 전' 프리셋을 불러왔어요. |
| 39 | PASS | 프리셋 되돌리기 → 빈 상태 0점 · 0/0/0/48 | 0점 · {'pass': '0', 'fail': '0', 'na': '0', 'unchecked': '48'} |
| 40 | PASS | RAG 프리셋 재적용 → 76점 |  |
| 41 | PASS | 차례 링크 클릭 → state-s1로 이동 | top=25.9 |
| 42 | PASS | Markdown 복사 → 클립보드(또는 대체 미리보기)에 담김 | toast='Markdown 체크리스트를 복사했어요.' · sheetHidden=True |
| 43 | PASS | Markdown 헤더·기능명·팀·점수·판정 | # AI 기능 「여덟 상태」 출시 전 체크 — 사내 규정 RAG 챗봇 |
| 44 | PASS | Markdown 집계 줄 |  |
| 45 | PASS | Markdown 상태 8개 제목 | 8 headings |
| 46 | PASS | Markdown 체크박스 48줄 ([x] 35 · [ ] 13) | [x]=35 · [ ]=13 |
| 47 | PASS | Markdown 메모 포함 |  |
| 48 | PASS | Markdown 출시 차단/권장 라벨 |  |
| 49 | PASS | JSON 다운로드 파일명 형식 | ai-eight-states-사내-규정-RAG-챗봇-20261230.json |
| 50 | PASS | JSON 스키마 — app · version · project | ai-eight-states v0.1.0 |
| 51 | PASS | JSON summary — 76점 · 출시 보류 · 35/12/1/0 · 차단 4 | {'score': 76, 'status': '출시 보류', 'statusLine': '출시 차단 항목 4개가 아직 남아 있어요.', 'counts': {'pass': 35, 'fail': 12, 'na': 1, 'unchecked': 0}, 'blockerTotal': 20, 'bloc |
| 52 | PASS | JSON items 48개 · 판정/메모 보존 | items=48 |
| 53 | PASS | JSON exportedAt ISO 형식 | 2026-12-29T17:02:35.323Z |
| 54 | PASS | 이미지 프리셋 → 88점 · 41/6/1/0 · 차단 2개 | 88점 · {'pass': '41', 'fail': '6', 'na': '1', 'unchecked': '0'} · 남은 출시 차단 2개 |
| 55 | PASS | 이미지 프리셋 N/A 차단 항목 1개 제외 안내 | 해당 없음으로 표시한 출시 차단 항목 1개는 경고와 점수에서 제외했어요. |
| 56 | PASS | 이미지 프리셋 s4 '모두 정리됨' | 모두 정리됨 |
| 57 | PASS | JSON 불러오기 → RAG 76점 · 35/12/1/0 복원 | 76점 · {'pass': '35', 'fail': '12', 'na': '1', 'unchecked': '0'} · toast=JSON을 불러왔어요. 점수 76점. |
| 58 | PASS | JSON 불러오기 — 메모·판정 복원 |  |
| 59 | PASS | 다른 앱 JSON 거절 · 점수 유지 | 여덟 상태에서 저장한 JSON 파일이 아니에요. |
| 60 | PASS | 깨진 JSON 거절 · 점수 유지 | JSON을 읽지 못했어요. 파일 형식을 확인해 주세요. |
| 61 | PASS | 인쇄용 요약 열림 · 본문 잠금 |  |
| 62 | PASS | 요약지 핵심 내용 — 제목·기능명·76점·출시 보류 | title/feature/score/table |
| 63 | PASS | 요약지 남은 차단 4개 · 실패한 권장 8개 · 표 10행 | blockers=4 fails=8 rows=10 |
| 64 | PASS | 요약지 첫 차단 항목 — 로딩·대기 · 실패 · 메모 | 실패 \| 로딩·대기 · 스트리밍 중에는 '멈추기' 버튼을 항상 누를 수 있다 \| 메모 · 스트리밍 중 멈추기 버튼이 응답이 끝나야 활성화됨. 첫 토큰 전부터 눌려야 함 |
| 65 | PASS | 요약지 날짜 포함 |  |
| 66 | PASS | 인쇄 미디어 — 본문 숨김 · 요약만 표시 · 툴바 숨김 | {'app': 'none', 'overlay': 'block', 'toolbar': 'none', 'position': 'static'} |
| 67 | PASS | 인쇄 PDF 생성 (A4, > 10KB, %PDF) | 717328 bytes |
| 68 | PASS | Esc로 인쇄용 요약 닫기 · 본문 잠금 해제 |  |
| 69 | PASS | 이미지 프리셋 재적용 → 88점 |  |
| 70 | PASS | 모두 비우기 1차 클릭 → 확인 문구, 상태 유지 | 정말 비울까요? 한 번 더 |
| 71 | PASS | 모두 비우기 2차 클릭 → 0점 · 빈 상태 | 0점 · {'pass': '0', 'fail': '0', 'na': '0', 'unchecked': '48'} |
| 72 | PASS | 모두 비우기 되돌리기 → 88점 복원 |  |
| 73 | PASS | 새로고침 후 이미지 프리셋 88점 유지 | 88점 · {'pass': '41', 'fail': '6', 'na': '1', 'unchecked': '0'} |
| 74 | PASS | 프리셋·내보내기 흐름 콘솔 에러 0 · pageerror 0 | console 0 · pageerror 0 |
| 75 | PASS | 모바일 390px 가로 오버플로 0 | overflow=0 · innerWidth=390 |
| 76 | PASS | 모바일에서 상단 도구 숨김 · 브랜드 표시 (점수 카드에 도구 버튼 존재) | topActions=none |
| 77 | PASS | 모바일 글자 크기 — H1 ≥ 36px · 항목 제목 ≥ 16px · 메모 ≥ 13px | H1 42px · item 17.2px · memo 13.4px |
| 78 | PASS | 모바일에서 프리셋 전환 → 76점 · 출시 보류 | 76점 · {'pass': '35', 'fail': '12', 'na': '1', 'unchecked': '0'} |
| 79 | PASS | 모바일 프리셋 후 가로 오버플로 0 |  |
| 80 | PASS | 모바일 차례 칩 바가 상단에 고정 (sticky · 가로 스크롤 가능) | {'top': 0, 'height': 58.90625, 's1Top': 69.640625, 'position': 'sticky', 'scrollable': True, 'overflow': 0} |
| 81 | PASS | 모바일 판정 클릭 → s1-5 실패→통과, 점수 76→78 실시간 계산 | 78점 · {'pass': '36', 'fail': '11', 'na': '1', 'unchecked': '0'} |
| 82 | PASS | 모바일 판정 버튼 터치 영역 높이 ≥ 38px | height=38.1px |
| 83 | PASS | 모바일 메모 입력 저장 | PDF·DOCX, 50쪽까지 안내 추가함 |
| 84 | PASS | 모바일 카드·섹션 가로 넘침 없음 | [] |
| 85 | PASS | 모바일 콘솔 에러 0 · pageerror 0 | console 0 · pageerror 0 |
| 86 | PASS | 전체 콘솔 에러 0 | console errors: [] |
| 87 | PASS | 전체 pageerror 0 | page errors: [] |
| 88 | PASS | 외부 네트워크 요청 0 | external: [] |
| 89 | PASS | index.html 외부 의존성 없음 (단일 파일) | 104,412 bytes |

## 스크린샷

- `desktop-1440x900.png` — `/workspace/downloads/ai-eight-states-shots/desktop-1440x900.png`
- `desktop-all-pass-1440x900.png` — `/workspace/downloads/ai-eight-states-shots/desktop-all-pass-1440x900.png`
- `desktop-print-preview-1440x900.png` — `/workspace/downloads/ai-eight-states-shots/desktop-print-preview-1440x900.png`
- `print-summary.pdf` — `/workspace/downloads/ai-eight-states-shots/print-summary.pdf`
- `desktop-preset-rag-1440x900.png` — `/workspace/downloads/ai-eight-states-shots/desktop-preset-rag-1440x900.png`
- `desktop-checklist-s1-1440x900.png` — `/workspace/downloads/ai-eight-states-shots/desktop-checklist-s1-1440x900.png`
- `desktop-preset-image-1440x900.png` — `/workspace/downloads/ai-eight-states-shots/desktop-preset-image-1440x900.png`
- `mobile-390x844.png` — `/workspace/downloads/ai-eight-states-shots/mobile-390x844.png`
- `mobile-preset-rag-390x844.png` — `/workspace/downloads/ai-eight-states-shots/mobile-preset-rag-390x844.png`
- `mobile-checklist-s1-390x844.png` — `/workspace/downloads/ai-eight-states-shots/mobile-checklist-s1-390x844.png`
- `mobile-checklist-item-390x844.png` — `/workspace/downloads/ai-eight-states-shots/mobile-checklist-item-390x844.png`
