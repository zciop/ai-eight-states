#!/usr/bin/env python3
"""여덟 상태 — AI 기능 출시 전 체크 v0.1.0 E2E 검증 (Playwright)

실행:
    python3 work/ai-eight-states/test_e2e.py

산출물:
    work/ai-eight-states/test-results.json    (검증 결과)
    work/ai-eight-states/test-results.md      (사람이 읽는 요약)
    downloads/ai-eight-states-shots/*.png     (데스크톱 1440×900 · 모바일 390×844 등)
    downloads/ai-eight-states-shots/print-summary.pdf
"""
from __future__ import annotations

import json
import os
import pathlib
import re
import sys
from datetime import datetime

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
HTML_PATH = HERE / "index.html"
HTML_URI = HTML_PATH.resolve().as_uri()
SHOTS_DIR = pathlib.Path(os.environ.get("AI8_SHOTS_DIR", str(ROOT / "downloads" / "ai-eight-states-shots")))
ART_DIR = HERE / "test-artifacts"

# 이 실행 환경에는 Chromium 런타임 라이브러리가 따로 풀려 있다. 일반 PC에는 없어도 된다.
_LOCAL_LIBS = ROOT / ".browser-libs"
if _LOCAL_LIBS.exists():
    _lib_paths = [
        str(_LOCAL_LIBS / "usr" / "lib" / "x86_64-linux-gnu"),
        str(_LOCAL_LIBS / "lib" / "x86_64-linux-gnu"),
    ]
    _cur = os.environ.get("LD_LIBRARY_PATH", "")
    os.environ["LD_LIBRARY_PATH"] = ":".join(_lib_paths + ([_cur] if _cur else []))

from playwright.sync_api import sync_playwright  # noqa: E402

EXPECTED_STATES = [
    "첫 사용 · 빈 상태",
    "로딩 · 스트리밍 대기",
    "부분 성공 · 불확실",
    "환각 · 근거 부족",
    "거절 · 안전 차단",
    "오류 · 타임아웃 · 폴백",
    "수정 · 피드백 · 재시도",
    "사람 인계 · 취소 · 삭제",
]

results: list[dict] = []
console_errors: list[str] = []
page_errors: list[str] = []
external_requests: list[str] = []
screenshots: dict[str, str] = {}


def check(name: str, ok: bool, detail: str = "") -> bool:
    ok = bool(ok)
    results.append({"name": name, "pass": ok, "detail": str(detail)})
    print(("  PASS  " if ok else "  FAIL  ") + name + (f" — {detail}" if detail else ""))
    return ok


def attach_diagnostics(page, label: str, record_requests: list[str] | None = None):
    page.on("pageerror", lambda exc: page_errors.append(f"[{label}] {exc}"))
    page.on("console", lambda msg: console_errors.append(f"[{label}] {msg.text}") if msg.type == "error" else None)

    def _on_request(req):
        url = req.url
        if record_requests is not None:
            record_requests.append(url)
        if not (url == HTML_URI or url.startswith("data:") or url.startswith("blob:")):
            external_requests.append(f"[{label}] {url}")

    page.on("request", _on_request)


def goto(page):
    page.goto(HTML_URI)
    page.evaluate("() => document.fonts.ready")
    page.wait_for_timeout(450)


def read_score(page) -> dict:
    return page.evaluate(
        """() => ({
            score: document.getElementById('scoreValue').textContent,
            status: document.getElementById('scoreStatus').textContent,
            statusClass: document.getElementById('scoreStatus').className,
            line: document.getElementById('scoreLine').textContent,
            stats: {
                pass: document.querySelector('.stat[data-stat="pass"] b').textContent,
                fail: document.querySelector('.stat[data-stat="fail"] b').textContent,
                na: document.querySelector('.stat[data-stat="na"] b').textContent,
                unchecked: document.querySelector('.stat[data-stat="unchecked"] b').textContent
            },
            blockerHead: document.getElementById('blockerHead').textContent.trim(),
            blockerList: Array.from(document.querySelectorAll('#blockerList li')).map(li => li.textContent.trim()),
            blockerMore: document.getElementById('blockerMore').textContent.trim(),
            naNote: document.getElementById('blockerNaNote').textContent.trim(),
            blockerClear: document.getElementById('blockerBox').classList.contains('is-clear')
        })"""
    )


def click_verdict(page, item_id: str, verdict: str):
    loc = page.locator(f'.item[data-id="{item_id}"] .v-btn[data-verdict="{verdict}"]')
    loc.scroll_into_view_if_needed()
    loc.click()
    page.wait_for_timeout(80)


def test_desktop_blank(browser, report):
    print("\n[1] 데스크톱 1440×900 · 초기 렌더링과 빈 체크리스트 상호작용")
    ctx = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
    ctx.grant_permissions(["clipboard-read", "clipboard-write"])
    page = ctx.new_page()
    reqs: list[str] = []
    attach_diagnostics(page, "desktop-blank", reqs)
    goto(page)

    # ── 구조 ───────────────────────────────────────────────
    info = page.evaluate(
        """() => {
            const items = Array.from(document.querySelectorAll('.item'));
            const ids = items.map(el => el.dataset.id);
            const sections = Array.from(document.querySelectorAll('.state-section'));
            return {
                lang: document.documentElement.lang,
                title: document.title,
                sections: sections.length,
                sectionNames: sections.map(s => s.querySelector('h2').textContent.trim()),
                items: items.length,
                blockers: items.filter(el => el.dataset.kind === 'blocker').length,
                recommended: items.filter(el => el.dataset.kind === 'recommended').length,
                uniqueIds: new Set(ids).size,
                idsOk: ids.every(id => /^s[1-8]-[1-6]$/.test(id)),
                eachThreeButtons: items.every(el => el.querySelectorAll('.v-btn').length === 3),
                eachMemo: items.every(el => el.querySelector('.memo-input')),
                tocLinks: document.querySelectorAll('.toc-link').length,
                presets: Array.from(document.querySelectorAll('.preset-card')).map(b => b.dataset.preset),
                presetMetaRag: document.querySelector('[data-preset-meta="rag"]').textContent.trim(),
                presetMetaImage: document.querySelector('[data-preset-meta="image"]').textContent.trim(),
                extNodes: document.querySelectorAll('script[src], link[href]:not([href^="data:"]), img[src^="http"], iframe, video, audio').length,
                overflow: document.documentElement.scrollWidth - window.innerWidth,
                docHeight: document.documentElement.scrollHeight
            };
        }"""
    )
    check("lang=ko · 제목에 '여덟 상태'", info["lang"] == "ko" and "여덟 상태" in info["title"], info["title"])
    check("8개 상태 섹션", info["sections"] == 8, f"{info['sections']} sections")
    check("상태 이름 8개가 명세와 일치", info["sectionNames"] == EXPECTED_STATES, " | ".join(info["sectionNames"]))
    check("총 48개 항목", info["items"] == 48, f"{info['items']} items")
    check("출시 차단 20개 · 권장 28개", info["blockers"] == 20 and info["recommended"] == 28, f"차단 {info['blockers']} · 권장 {info['recommended']}")
    check("항목 ID s1-1~s8-6 고유", info["uniqueIds"] == 48 and info["idsOk"], f"unique {info['uniqueIds']} · idsOk {info['idsOk']}")
    check("모든 항목에 판정 버튼 3개(통과/실패/해당 없음)와 메모 입력", info["eachThreeButtons"] and info["eachMemo"])
    check("차례 링크 8개", info["tocLinks"] == 8, f"{info['tocLinks']}")
    check("프리셋 3장 (rag · image · blank)", info["presets"] == ["rag", "image", "blank"], str(info["presets"]))
    check("프리셋 카드 점수 표시 — 76점 / 88점", "76점" in info["presetMetaRag"] and "차단 4개" in info["presetMetaRag"] and "88점" in info["presetMetaImage"] and "차단 2개" in info["presetMetaImage"], info["presetMetaRag"] + " / " + info["presetMetaImage"])
    check("외부 리소스 태그 0개", info["extNodes"] == 0, f"script/link/img/iframe {info['extNodes']}")
    check("데스크톱 가로 오버플로 없음", info["overflow"] <= 0, f"overflow={info['overflow']}")

    s0 = read_score(page)
    check("초기 점수 0 · 출시 보류", s0["score"] == "0" and s0["status"] == "출시 보류" and "tone-warn" in s0["statusClass"], f"{s0['score']} · {s0['status']}")
    check("초기 집계 0/0/0/48 · 남은 차단 20개", s0["stats"] == {"pass": "0", "fail": "0", "na": "0", "unchecked": "48"} and "20" in s0["blockerHead"], f"{s0['stats']} · {s0['blockerHead']}")
    check("초기 차단 경고 문구", s0["line"] == "출시 차단 항목 20개가 아직 남아 있어요.", s0["line"])

    # 요구 스크린샷 ① 데스크톱 1440×900 (초기 렌더링)
    shots_dir = SHOTS_DIR
    page.evaluate("window.scrollTo(0,0)")
    page.wait_for_timeout(150)
    p = shots_dir / "desktop-1440x900.png"
    page.screenshot(path=str(p))
    screenshots["desktop-1440x900.png"] = str(p)

    # ── 클릭 상호작용 ─────────────────────────────────────
    click_verdict(page, "s1-1", "pass")
    s = read_score(page)
    check("통과 클릭 → 가중치 2점 반영 (2/68 → 3점), 남은 차단 19", s["score"] == "3" and s["stats"]["pass"] == "1" and "19" in s["blockerHead"], f"{s['score']}점 · {s['stats']} · {s['blockerHead']}")
    check("통과한 항목이 차단 경고 목록에서 빠짐", all("한 문장으로 알려 준다" not in t for t in s["blockerList"]), str(s["blockerList"]))

    click_verdict(page, "s1-1", "fail")
    s = read_score(page)
    check("실패로 전환 → 0점, 남은 차단 20개", s["score"] == "0" and s["stats"]["fail"] == "1" and "20" in s["blockerHead"], f"{s['score']}점 · {s['stats']} · {s['blockerHead']}")
    item_state = page.locator('.item[data-id="s1-1"]').get_attribute("data-verdict")
    pressed = page.locator('.item[data-id="s1-1"] .v-btn[data-verdict="fail"]').get_attribute("aria-pressed")
    check("실패 카드 data-verdict=fail · aria-pressed=true", item_state == "fail" and pressed == "true", f"{item_state} / {pressed}")

    click_verdict(page, "s1-1", "fail")
    s = read_score(page)
    check("선택한 판정을 다시 누르면 미확인으로 해지", s["score"] == "0" and s["stats"] == {"pass": "0", "fail": "0", "na": "0", "unchecked": "48"} and page.locator('.item[data-id="s1-1"]').get_attribute("data-verdict") == "none", str(s["stats"]))

    click_verdict(page, "s1-1", "pass")
    click_verdict(page, "s1-4", "na")
    s = read_score(page)
    check("해당 없음(N/A)은 분모에서 제외 (2/67 → 3점)", s["score"] == "3" and s["stats"] == {"pass": "1", "fail": "0", "na": "1", "unchecked": "46"}, f"{s['score']}점 · {s['stats']}")

    click_verdict(page, "s1-2", "pass")
    s = read_score(page)
    check("차단 항목 두 개 통과 → 4/67 → 6점", s["score"] == "6" and s["stats"]["pass"] == "2" and "18" in s["blockerHead"], f"{s['score']}점 · {s['blockerHead']}")

    # 메모 · 프로젝트 이름
    page.locator('.item[data-id="s1-1"] .memo-input').scroll_into_view_if_needed()
    page.locator('.item[data-id="s1-1"] .memo-input').fill("첫 화면 확인 필요")
    page.locator('#projectFeature').fill("테스트 기능")
    page.locator('#projectTeam').fill("QA 팀")
    st = page.evaluate("() => window.AI8.getState()")
    check("메모 입력이 상태에 저장됨", st["items"].get("s1-1", {}).get("memo") == "첫 화면 확인 필요", str(st["items"].get("s1-1")))
    check("프로젝트 이름·팀 입력이 상태에 저장됨", st["project"] == {"feature": "테스트 기능", "team": "QA 팀"}, str(st["project"]))

    # 모든 출시 차단 항목 → 통과 (실제 버튼 클릭 이벤트)
    page.evaluate(
        """() => {
            document.querySelectorAll('.item[data-kind="blocker"]').forEach(el => {
                const b = el.querySelector('.v-btn[data-verdict="pass"]');
                if (b.getAttribute('aria-pressed') !== 'true') b.click();
            });
        }"""
    )
    page.wait_for_timeout(120)
    s = read_score(page)
    check("차단 20개 모두 통과 · 권장 미확인 → 차단 경고 0개, '권장 항목 점검' 60점", s["blockerClear"] and s["blockerHead"] == "남은 출시 차단 없음" and s["status"] == "권장 항목 점검" and s["score"] == "60" and s["statusClass"].endswith("tone-low"), f"{s['status']} · {s['score']}점 · {s['stats']} · {s['blockerHead']}")

    # 모든 권장 항목 → 통과 (N/A로 표시한 s1-4는 그대로 둔다)
    page.evaluate(
        """() => {
            document.querySelectorAll('.item[data-kind="recommended"]').forEach(el => {
                if (el.dataset.verdict === 'na') return;
                const b = el.querySelector('.v-btn[data-verdict="pass"]');
                if (b.getAttribute('aria-pressed') !== 'true') b.click();
            });
        }"""
    )
    page.wait_for_timeout(120)
    s = read_score(page)
    check("전 항목 통과(N/A 1 제외) → 100점 · '출시 가능'", s["score"] == "100" and s["status"] == "출시 가능" and "tone-ready" in s["statusClass"] and s["stats"] == {"pass": "47", "fail": "0", "na": "1", "unchecked": "0"}, f"{s['status']} · {s['score']}점 · {s['stats']}")
    ring_offset = page.evaluate("parseFloat(document.getElementById('ringValue').style.strokeDashoffset)")
    check("점수 링 100% (dashoffset ≈ 0)", abs(ring_offset) < 0.5, f"offset={ring_offset}")
    page.evaluate("window.scrollTo(0,0)")
    page.wait_for_timeout(200)
    p = shots_dir / "desktop-all-pass-1440x900.png"
    page.screenshot(path=str(p))
    screenshots["desktop-all-pass-1440x900.png"] = str(p)

    # 차단 항목 하나를 실패로 → 게이트 검증
    click_verdict(page, "s2-2", "fail")
    s = read_score(page)
    check("출시 차단 1개 실패 → 97점이어도 '출시 보류' (Blocker 게이트)", s["score"] == "97" and s["status"] == "출시 보류" and "1개" in s["line"] and len(s["blockerList"]) == 1, f"{s['status']} · {s['score']}점 · {s['line']}")

    # 새로고침 후 localStorage 복원
    goto(page)
    s = read_score(page)
    feat = page.locator("#projectFeature").input_value()
    memo = page.locator('.item[data-id="s1-1"] .memo-input').input_value()
    v22 = page.locator('.item[data-id="s2-2"]').get_attribute("data-verdict")
    check("새로고침 후 판정·메모·이름 복원 (97점 · 출시 보류)", s["score"] == "97" and s["status"] == "출시 보류" and feat == "테스트 기능" and memo == "첫 화면 확인 필요" and v22 == "fail", f"{s['score']}점 · feature={feat!r} · memo={memo!r} · s2-2={v22}")

    check("데스크톱 빈 흐름 콘솔 에러 0 · pageerror 0", not [e for e in console_errors if e.startswith("[desktop-blank]")] and not [e for e in page_errors if e.startswith("[desktop-blank]")], f"console {len(console_errors)} · pageerror {len(page_errors)}")
    check("빈 흐름 네트워크 요청은 index.html 1건뿐", len(reqs) >= 1 and all(u == HTML_URI for u in reqs), f"{len(reqs)} requests: {sorted(set(u[:70] for u in reqs))}")
    ctx.close()
    report["blank_flow"] = {"score_after_all_pass": 100, "score_after_one_blocker_fail": 97, "screenshot": "desktop-all-pass-1440x900.png"}


def test_presets_exports_print(browser, report):
    print("\n[2] 데스크톱 1440×900 · 프리셋 2종 · Markdown · JSON · 인쇄용 요약")
    ctx = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1, accept_downloads=True)
    ctx.grant_permissions(["clipboard-read", "clipboard-write"])
    page = ctx.new_page()
    attach_diagnostics(page, "desktop-presets")
    goto(page)

    # ── 프리셋 RAG ────────────────────────────────────────
    page.locator('.preset-card[data-preset="rag"]').click()
    page.wait_for_timeout(500)
    s = read_score(page)
    check("RAG 프리셋 → 76점 · 출시 보류 · 35/12/1/0", s["score"] == "76" and s["status"] == "출시 보류" and s["stats"] == {"pass": "35", "fail": "12", "na": "1", "unchecked": "0"}, f"{s['score']}점 · {s['status']} · {s['stats']}")
    check("RAG 프리셋 남은 차단 4개 · 목록 2개 + '외 2개'", "4개" in s["blockerHead"] and len(s["blockerList"]) == 2 and s["blockerMore"] == "외 2개 더 있어요.", f"{s['blockerHead']} · {s['blockerMore']}")
    check("RAG 프리셋 실패 항목 '실패' 태그 표시", all("실패" in t for t in s["blockerList"]) and len(s["blockerList"]) == 2, str(s["blockerList"]))
    check("RAG 프리셋 기능 이름·팀 자동 입력", page.locator("#projectFeature").input_value() == "사내 규정 RAG 챗봇" and page.locator("#projectTeam").input_value() == "프로덕트 · 3인", page.locator("#projectFeature").input_value() + " / " + page.locator("#projectTeam").input_value())
    check("RAG 프리셋 항목 판정·메모 채워짐 (s2-2 실패, s1-4 N/A)", page.locator('.item[data-id="s2-2"]').get_attribute("data-verdict") == "fail" and page.locator('.item[data-id="s1-4"]').get_attribute("data-verdict") == "na" and "멈추기 버튼" in page.locator('.item[data-id="s2-2"] .memo-input').input_value(), page.locator('.item[data-id="s2-2"] .memo-input').input_value())
    toc1 = page.locator('.toc-link[data-state="s1"] .toc-meta').text_content()
    check("차례 진행 표시 — s1 '통과 4 · 남음 1'", toc1 == "통과 4 · 남음 1", toc1)
    check("프리셋 불러오기 토스트에 되돌리기 버튼", page.locator("#toast").get_attribute("class").find("is-on") != -1 and page.locator("#toastAction").is_visible() and "AI 요약·RAG 챗봇 출시 전" in page.locator("#toastMsg").text_content(), page.locator("#toastMsg").text_content())

    # ── 되돌리기 ─────────────────────────────────────────
    page.locator("#toastAction").click()
    page.wait_for_timeout(250)
    s = read_score(page)
    check("프리셋 되돌리기 → 빈 상태 0점 · 0/0/0/48", s["score"] == "0" and s["status"] == "출시 보류" and s["stats"] == {"pass": "0", "fail": "0", "na": "0", "unchecked": "48"} and page.locator("#projectFeature").input_value() == "", f"{s['score']}점 · {s['stats']}")

    # 다시 RAG 프리셋
    page.locator('.preset-card[data-preset="rag"]').click()
    page.wait_for_timeout(500)
    check("RAG 프리셋 재적용 → 76점", read_score(page)["score"] == "76")

    # ── 차례 링크 클릭(부드러운 스크롤) ──────────────────
    page.locator('.toc-link[href="#state-s1"]').click()
    page.wait_for_timeout(900)
    top = page.evaluate("document.getElementById('state-s1').getBoundingClientRect().top")
    check("차례 링크 클릭 → state-s1로 이동", -5 <= top <= 140, f"top={top:.1f}")

    # ── Markdown 복사 ────────────────────────────────────
    page.evaluate("window.scrollTo(0,0)")
    page.locator('.score-card [data-action="copy-md"]').click()
    page.wait_for_timeout(500)
    sheet_hidden = page.evaluate("document.getElementById('copySheet').hidden")
    toast_msg = page.locator("#toastMsg").text_content()
    if sheet_hidden:
        md = page.evaluate("navigator.clipboard.readText()")
    else:
        md = page.locator("#copyText").input_value()
    check("Markdown 복사 → 클립보드(또는 대체 미리보기)에 담김", "Markdown 체크리스트를 복사했어요." == toast_msg and sheet_hidden, f"toast={toast_msg!r} · sheetHidden={sheet_hidden}")
    check("Markdown 헤더·기능명·팀·점수·판정", "# AI 기능 「여덟 상태」 출시 전 체크 — 사내 규정 RAG 챗봇" in md and "- 팀·담당: 프로덕트 · 3인" in md and "- 출시 가능 점수: 76점 / 100" in md and "- 판정: 출시 보류 — 출시 차단 항목 4개가 아직 남아 있어요." in md, md.split("\n")[0])
    check("Markdown 집계 줄", "- 집계: 통과 35 · 실패 12 · 해당 없음 1 · 미확인 0 (출시 차단 20개 중 남음 4개)" in md)
    headings = re.findall(r"^## \d+\. .+$", md, flags=re.M)
    boxes_checked = len(re.findall(r"^- \[x\] ", md, flags=re.M))
    boxes_empty = len(re.findall(r"^- \[ \] ", md, flags=re.M))
    check("Markdown 상태 8개 제목", len(headings) == 8 and headings[0] == "## 1. 첫 사용 · 빈 상태" and headings[-1] == "## 8. 사람 인계 · 취소 · 삭제", f"{len(headings)} headings")
    check("Markdown 체크박스 48줄 ([x] 35 · [ ] 13)", boxes_checked == 35 and boxes_empty == 13, f"[x]={boxes_checked} · [ ]={boxes_empty}")
    check("Markdown 메모 포함", "  - 메모: 스트리밍 중 멈추기 버튼이 응답이 끝나야 활성화됨. 첫 토큰 전부터 눌려야 함" in md)
    check("Markdown 출시 차단/권장 라벨", "- [x] [출시 차단] AI 기능이 하는 일과 하지 않는 일을 첫 화면에서 한 문장으로 알려 준다 — 통과" in md and "[권장]" in md)
    if not sheet_hidden:
        page.locator("#btnCloseCopy").click()
        page.wait_for_timeout(150)

    # ── JSON 저장 ────────────────────────────────────────
    ART_DIR.mkdir(parents=True, exist_ok=True)
    with page.expect_download() as dl_info:
        page.locator('.score-card [data-action="save-json"]').click()
    dl = dl_info.value
    rag_json_path = ART_DIR / "rag-export.json"
    dl.save_as(str(rag_json_path))
    fname = dl.suggested_filename
    check("JSON 다운로드 파일명 형식", bool(re.match(r"^ai-eight-states-사내-규정-RAG-챗봇-\d{8}\.json$", fname)), fname)
    data = json.loads(rag_json_path.read_text(encoding="utf-8"))
    check("JSON 스키마 — app · version · project", data.get("app") == "ai-eight-states" and data.get("version") == "0.1.0" and data.get("project") == {"feature": "사내 규정 RAG 챗봇", "team": "프로덕트 · 3인"}, f"{data.get('app')} v{data.get('version')}")
    check("JSON summary — 76점 · 출시 보류 · 35/12/1/0 · 차단 4", data["summary"]["score"] == 76 and data["summary"]["status"] == "출시 보류" and data["summary"]["counts"] == {"pass": 35, "fail": 12, "na": 1, "unchecked": 0} and data["summary"]["blockerRemaining"] == 4 and data["summary"]["blockerNa"] == 0, str(data["summary"]))
    check("JSON items 48개 · 판정/메모 보존", len(data["items"]) == 48 and data["items"]["s2-2"]["verdict"] == "fail" and "멈추기 버튼" in data["items"]["s2-2"]["memo"] and data["items"]["s1-4"]["verdict"] == "na" and data["items"]["s1-1"]["verdict"] == "pass", f"items={len(data['items'])}")
    check("JSON exportedAt ISO 형식", bool(re.match(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}", data.get("exportedAt", ""))), data.get("exportedAt", ""))

    # ── 이미지 프리셋 → JSON 불러오기 ───────────────────
    page.locator('.preset-card[data-preset="image"]').click()
    page.wait_for_timeout(450)
    s = read_score(page)
    check("이미지 프리셋 → 88점 · 41/6/1/0 · 차단 2개", s["score"] == "88" and s["status"] == "출시 보류" and s["stats"] == {"pass": "41", "fail": "6", "na": "1", "unchecked": "0"} and "2개" in s["blockerHead"], f"{s['score']}점 · {s['stats']} · {s['blockerHead']}")
    check("이미지 프리셋 N/A 차단 항목 1개 제외 안내", s["naNote"] == "해당 없음으로 표시한 출시 차단 항목 1개는 경고와 점수에서 제외했어요." and len(s["blockerList"]) == 2, s["naNote"])
    toc4 = page.locator('.toc-link[data-state="s4"] .toc-meta').text_content()
    check("이미지 프리셋 s4 '모두 정리됨'", toc4 == "모두 정리됨", toc4)

    page.set_input_files("#fileInput", str(rag_json_path))
    page.wait_for_timeout(450)
    s = read_score(page)
    check("JSON 불러오기 → RAG 76점 · 35/12/1/0 복원", s["score"] == "76" and s["stats"] == {"pass": "35", "fail": "12", "na": "1", "unchecked": "0"} and page.locator("#projectFeature").input_value() == "사내 규정 RAG 챗봇" and "JSON을 불러왔어요" in page.locator("#toastMsg").text_content(), f"{s['score']}점 · {s['stats']} · toast={page.locator('#toastMsg').text_content()}")
    check("JSON 불러오기 — 메모·판정 복원", page.locator('.item[data-id="s2-2"]').get_attribute("data-verdict") == "fail" and "멈추기 버튼" in page.locator('.item[data-id="s2-2"] .memo-input').input_value())

    bad_path = ART_DIR / "not-ai-eight-states.json"
    bad_path.write_text(json.dumps({"app": "something-else", "items": {}}), encoding="utf-8")
    page.set_input_files("#fileInput", str(bad_path))
    page.wait_for_timeout(350)
    check("다른 앱 JSON 거절 · 점수 유지", read_score(page)["score"] == "76" and "여덟 상태에서 저장한 JSON 파일이 아니에요." in page.locator("#toastMsg").text_content(), page.locator("#toastMsg").text_content())
    bad2 = ART_DIR / "broken.json"
    bad2.write_text("{not valid json", encoding="utf-8")
    page.set_input_files("#fileInput", str(bad2))
    page.wait_for_timeout(350)
    check("깨진 JSON 거절 · 점수 유지", read_score(page)["score"] == "76" and "JSON을 읽지 못했어요" in page.locator("#toastMsg").text_content(), page.locator("#toastMsg").text_content())

    # ── 인쇄용 요약 뷰 ───────────────────────────────────
    page.evaluate("window.scrollTo(0,0)")
    page.locator('.score-card [data-action="open-print"]').click()
    page.wait_for_timeout(400)
    pv = page.evaluate(
        """() => {
            const sheet = document.getElementById('printSheet');
            return {
                hidden: document.getElementById('printView').hidden,
                text: sheet.innerText,
                blockerLis: sheet.querySelectorAll('.ps-blockers li').length,
                failLis: sheet.querySelectorAll('.ps-fails li').length,
                rows: sheet.querySelectorAll('.ps-table .ps-row').length,
                firstBlocker: sheet.querySelector('.ps-blockers li') ? sheet.querySelector('.ps-blockers li').innerText : '',
                chips: Array.from(sheet.querySelectorAll('.ps-chip')).map(x => x.textContent),
                bodyLocked: document.body.style.overflow
            };
        }"""
    )
    check("인쇄용 요약 열림 · 본문 잠금", pv["hidden"] is False and pv["bodyLocked"] == "hidden")
    check("요약지 핵심 내용 — 제목·기능명·76점·출시 보류", all(k in pv["text"] for k in ["출시 전 체크 요약", "사내 규정 RAG 챗봇", "프로덕트 · 3인", "76", "/ 100", "출시 보류", "여덟 상태 한눈에", "통과 35", "실패 12"]), "title/feature/score/table")
    check("요약지 남은 차단 4개 · 실패한 권장 8개 · 표 10행", pv["blockerLis"] == 4 and pv["failLis"] == 8 and pv["rows"] == 10, f"blockers={pv['blockerLis']} fails={pv['failLis']} rows={pv['rows']}")
    check("요약지 첫 차단 항목 — 로딩·대기 · 실패 · 메모", "로딩·대기" in pv["firstBlocker"] and "실패" in pv["firstBlocker"] and "메모 ·" in pv["firstBlocker"], pv["firstBlocker"].replace("\n", " | ")[:160])
    check("요약지 날짜 포함", bool(re.search(r"\d{4}-\d{2}-\d{2}", pv["text"])))
    p = SHOTS_DIR / "desktop-print-preview-1440x900.png"
    page.screenshot(path=str(p))
    screenshots["desktop-print-preview-1440x900.png"] = str(p)

    # 인쇄 미디어 CSS + PDF
    page.emulate_media(media="print")
    page.wait_for_timeout(150)
    styles = page.evaluate(
        """() => ({
            app: getComputedStyle(document.getElementById('app')).display,
            overlay: getComputedStyle(document.getElementById('printView')).display,
            toolbar: getComputedStyle(document.querySelector('.print-toolbar')).display,
            position: getComputedStyle(document.getElementById('printView')).position
        })"""
    )
    check("인쇄 미디어 — 본문 숨김 · 요약만 표시 · 툴바 숨김", styles["app"] == "none" and styles["overlay"] != "none" and styles["toolbar"] == "none", str(styles))
    pdf_path = SHOTS_DIR / "print-summary.pdf"
    page.pdf(path=str(pdf_path), format="A4", print_background=True, margin={"top": "15mm", "bottom": "15mm", "left": "14mm", "right": "14mm"})
    pdf_bytes = pdf_path.read_bytes()
    check("인쇄 PDF 생성 (A4, > 10KB, %PDF)", pdf_bytes.startswith(b"%PDF") and len(pdf_bytes) > 10000, f"{len(pdf_bytes)} bytes")
    screenshots["print-summary.pdf"] = str(pdf_path)
    page.emulate_media(media="screen")
    page.keyboard.press("Escape")
    page.wait_for_timeout(250)
    check("Esc로 인쇄용 요약 닫기 · 본문 잠금 해제", page.evaluate("document.getElementById('printView').hidden") is True and page.evaluate("document.body.style.overflow") == "")

    # ── 프리셋 화면 캡처(토스트 사라진 뒤) ───────────────
    # 현재 상태는 RAG 76점으로 복원됨
    page.wait_for_timeout(5400)
    page.evaluate("window.scrollTo(0,0)")
    page.wait_for_timeout(200)
    p = SHOTS_DIR / "desktop-preset-rag-1440x900.png"
    page.screenshot(path=str(p))
    screenshots["desktop-preset-rag-1440x900.png"] = str(p)

    # state-s1 체크리스트 섹션 캡처
    page.evaluate("document.getElementById('state-s1').scrollIntoView(); window.scrollBy(0,-24)")
    page.wait_for_timeout(250)
    p = SHOTS_DIR / "desktop-checklist-s1-1440x900.png"
    page.screenshot(path=str(p))
    screenshots["desktop-checklist-s1-1440x900.png"] = str(p)

    # 이미지 프리셋 캡처
    page.evaluate("window.scrollTo(0,0)")
    page.locator('.preset-card[data-preset="image"]').click()
    page.wait_for_timeout(5400)
    page.evaluate("window.scrollTo(0,0)")
    page.wait_for_timeout(200)
    p = SHOTS_DIR / "desktop-preset-image-1440x900.png"
    page.screenshot(path=str(p))
    screenshots["desktop-preset-image-1440x900.png"] = str(p)
    check("이미지 프리셋 재적용 → 88점", read_score(page)["score"] == "88")

    # ── 모두 비우기 2단계 + 되돌리기 + 새로고침 ──────────
    page.locator("#resetBtn").scroll_into_view_if_needed()
    page.locator("#resetBtn").click()
    page.wait_for_timeout(150)
    armed_text = page.locator("#resetBtn").text_content()
    check("모두 비우기 1차 클릭 → 확인 문구, 상태 유지", armed_text == "정말 비울까요? 한 번 더" and read_score(page)["score"] == "88", armed_text)
    page.locator("#resetBtn").click()
    page.wait_for_timeout(300)
    s = read_score(page)
    check("모두 비우기 2차 클릭 → 0점 · 빈 상태", s["score"] == "0" and s["stats"] == {"pass": "0", "fail": "0", "na": "0", "unchecked": "48"} and page.locator("#projectFeature").input_value() == "", f"{s['score']}점 · {s['stats']}")
    page.locator("#toastAction").click()
    page.wait_for_timeout(300)
    check("모두 비우기 되돌리기 → 88점 복원", read_score(page)["score"] == "88" and page.locator("#projectFeature").input_value() == "상품 사진 AI 스튜디오")
    goto(page)
    s = read_score(page)
    check("새로고침 후 이미지 프리셋 88점 유지", s["score"] == "88" and page.locator("#projectFeature").input_value() == "상품 사진 AI 스튜디오" and s["stats"] == {"pass": "41", "fail": "6", "na": "1", "unchecked": "0"}, f"{s['score']}점 · {s['stats']}")

    errs = [e for e in console_errors if e.startswith("[desktop-presets]")]
    perrs = [e for e in page_errors if e.startswith("[desktop-presets]")]
    check("프리셋·내보내기 흐름 콘솔 에러 0 · pageerror 0", not errs and not perrs, f"console {len(errs)} · pageerror {len(perrs)}")

    report["presets"] = {
        "rag": {"score": 76, "counts": {"pass": 35, "fail": 12, "na": 1, "unchecked": 0}, "blockerRemaining": 4},
        "image": {"score": 88, "counts": {"pass": 41, "fail": 6, "na": 1, "unchecked": 0}, "blockerRemaining": 2, "blockerNa": 1},
    }
    report["exports"] = {
        "markdown_chars": len(md),
        "markdown_checked": boxes_checked,
        "markdown_empty": boxes_empty,
        "json_file": str(rag_json_path),
        "json_items": len(data["items"]),
        "print_pdf_bytes": len(pdf_bytes),
    }
    ctx.close()


def test_mobile(browser, report):
    print("\n[3] 모바일 390×844 · 반응형 · 터치 크기 · 판정/프리셋")
    ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    page = ctx.new_page()
    attach_diagnostics(page, "mobile")
    goto(page)

    metrics = page.evaluate(
        """() => {
            const h1 = document.getElementById('heroTitle');
            const fs = parseFloat(getComputedStyle(h1).fontSize);
            const itemTitle = document.querySelector('.item-title');
            const memoInput = document.querySelector('.memo-input');
            return {
                overflow: document.documentElement.scrollWidth - window.innerWidth,
                innerWidth: window.innerWidth,
                h1Font: fs,
                itemTitleFont: parseFloat(getComputedStyle(itemTitle).fontSize),
                memoFont: parseFloat(getComputedStyle(memoInput).fontSize),
                topActionsDisplay: getComputedStyle(document.querySelector('.top-actions')).display,
                brandVisible: document.querySelector('.brand').getBoundingClientRect().width > 0,
                bodyScrollWidth: document.body.scrollWidth
            };
        }"""
    )
    check("모바일 390px 가로 오버플로 0", metrics["overflow"] <= 0 and metrics["bodyScrollWidth"] <= 390, f"overflow={metrics['overflow']} · innerWidth={metrics['innerWidth']}")
    check("모바일에서 상단 도구 숨김 · 브랜드 표시 (점수 카드에 도구 버튼 존재)", metrics["topActionsDisplay"] == "none" and metrics["brandVisible"] and page.locator('.score-card [data-action="copy-md"]').is_visible(), f"topActions={metrics['topActionsDisplay']}")
    check("모바일 글자 크기 — H1 ≥ 36px · 항목 제목 ≥ 16px · 메모 ≥ 13px", metrics["h1Font"] >= 36 and metrics["itemTitleFont"] >= 16 and metrics["memoFont"] >= 13, f"H1 {metrics['h1Font']}px · item {metrics['itemTitleFont']}px · memo {metrics['memoFont']}px")

    # 요구 스크린샷 ② 모바일 390×844 (초기 렌더링)
    p = SHOTS_DIR / "mobile-390x844.png"
    page.screenshot(path=str(p))
    screenshots["mobile-390x844.png"] = str(p)

    # 프리셋 전환
    page.locator('.preset-card[data-preset="rag"]').scroll_into_view_if_needed()
    page.locator('.preset-card[data-preset="rag"]').click()
    page.wait_for_timeout(650)
    s = read_score(page)
    check("모바일에서 프리셋 전환 → 76점 · 출시 보류", s["score"] == "76" and s["status"] == "출시 보류" and s["stats"] == {"pass": "35", "fail": "12", "na": "1", "unchecked": "0"}, f"{s['score']}점 · {s['stats']}")
    check("모바일 프리셋 후 가로 오버플로 0", page.evaluate("document.documentElement.scrollWidth - window.innerWidth") <= 0)
    page.wait_for_timeout(5200)
    page.evaluate("window.scrollTo(0,0)")
    page.wait_for_timeout(200)
    p = SHOTS_DIR / "mobile-preset-rag-390x844.png"
    page.screenshot(path=str(p))
    screenshots["mobile-preset-rag-390x844.png"] = str(p)

    # 체크리스트로 이동 — 실제 차례 칩 클릭(고정 sticky 확인)
    toc_chip = page.locator('.toc-link[href="#state-s1"]')
    toc_chip.scroll_into_view_if_needed()
    toc_chip.click()
    page.wait_for_timeout(900)
    sticky = page.evaluate(
        """() => {
            const toc = document.querySelector('.toc');
            const r = toc.getBoundingClientRect();
            const s1 = document.getElementById('state-s1').getBoundingClientRect();
            const list = document.getElementById('tocList');
            return {
                top: r.top, height: r.height, s1Top: s1.top,
                position: getComputedStyle(toc).position,
                scrollable: list.scrollWidth > list.clientWidth,
                overflow: document.documentElement.scrollWidth - window.innerWidth
            };
        }"""
    )
    check("모바일 차례 칩 바가 상단에 고정 (sticky · 가로 스크롤 가능)", sticky["position"] == "sticky" and -1 <= sticky["top"] <= 2 and sticky["scrollable"] and sticky["overflow"] <= 0 and sticky["s1Top"] >= sticky["height"], str(sticky))
    p = SHOTS_DIR / "mobile-checklist-s1-390x844.png"
    page.screenshot(path=str(p))
    screenshots["mobile-checklist-s1-390x844.png"] = str(p)

    # 실제 터치(클릭)로 판정 변경: s1-5 실패 → 통과 (권장 +1점 → 77.6 → 78점)
    btn = page.locator('.item[data-id="s1-5"] .v-btn[data-verdict="pass"]')
    btn.scroll_into_view_if_needed()
    box = btn.bounding_box()
    btn.click()
    page.wait_for_timeout(250)
    s = read_score(page)
    check("모바일 판정 클릭 → s1-5 실패→통과, 점수 76→78 실시간 계산", s["score"] == "78" and page.locator('.item[data-id="s1-5"]').get_attribute("data-verdict") == "pass" and btn.get_attribute("aria-pressed") == "true", f"{s['score']}점 · {s['stats']}")
    check("모바일 판정 버튼 터치 영역 높이 ≥ 38px", box is not None and box["height"] >= 38, f"height={box['height'] if box else None:.1f}px")

    # 메모 입력
    memo = page.locator('.item[data-id="s1-5"] .memo-input')
    memo.scroll_into_view_if_needed()
    memo.fill("PDF·DOCX, 50쪽까지 안내 추가함")
    page.wait_for_timeout(150)
    st = page.evaluate("() => window.AI8.getState()")
    check("모바일 메모 입력 저장", st["items"]["s1-5"]["memo"] == "PDF·DOCX, 50쪽까지 안내 추가함", st["items"]["s1-5"]["memo"])

    page.evaluate("document.getElementById('state-s1').scrollIntoView(); window.scrollBy(0, 360)")
    page.wait_for_timeout(300)
    p = SHOTS_DIR / "mobile-checklist-item-390x844.png"
    page.screenshot(path=str(p))
    screenshots["mobile-checklist-item-390x844.png"] = str(p)

    # 항목 카드 폭이 화면을 넘지 않는지
    widths = page.evaluate(
        """() => {
            const vw = window.innerWidth;
            const bad = [];
            document.querySelectorAll('.item, .preset-card, .score-card, .state-section').forEach(el => {
                const r = el.getBoundingClientRect();
                if (r.right > vw + 1 || r.left < -1) bad.push({ cls: el.className, left: r.left, right: r.right });
            });
            return bad.slice(0, 5);
        }"""
    )
    check("모바일 카드·섹션 가로 넘침 없음", len(widths) == 0, str(widths))
    check("모바일 콘솔 에러 0 · pageerror 0", not [e for e in console_errors if e.startswith("[mobile]")] and not [e for e in page_errors if e.startswith("[mobile]")], f"console {len(console_errors)} · pageerror {len(page_errors)}")

    report["mobile"] = {"viewport": "390x844", "h1FontPx": metrics["h1Font"], "itemTitleFontPx": metrics["itemTitleFont"], "scoreAfterEdit": 78}
    ctx.close()


def main():
    SHOTS_DIR.mkdir(parents=True, exist_ok=True)
    ART_DIR.mkdir(parents=True, exist_ok=True)

    report: dict = {}
    started = datetime.now().astimezone()
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--font-render-hinting=none"])
        try:
            test_desktop_blank(browser, report)
            test_presets_exports_print(browser, report)
            test_mobile(browser, report)
        finally:
            browser.close()

    print("\n[4] 전체 진단")
    check("전체 콘솔 에러 0", len(console_errors) == 0, f"console errors: {console_errors[:3]}")
    check("전체 pageerror 0", len(page_errors) == 0, f"page errors: {page_errors[:3]}")
    check("외부 네트워크 요청 0", len(external_requests) == 0, f"external: {external_requests[:3]}")
    check("index.html 외부 의존성 없음 (단일 파일)", HTML_PATH.stat().st_size > 20000 and "http" not in HTML_URI and len([s for s in [HTML_PATH] if s.exists()]) == 1, f"{HTML_PATH.stat().st_size:,} bytes")

    passed = sum(1 for r in results if r["pass"])
    failed = len(results) - passed
    out = {
        "app": "ai-eight-states",
        "version": "0.1.0",
        "ranAt": started.isoformat(),
        "finishedAt": datetime.now().astimezone().isoformat(),
        "target": HTML_URI,
        "summary": {
            "totalChecks": len(results),
            "passed": passed,
            "failed": failed,
            "allPassed": failed == 0,
            "consoleErrors": len(console_errors),
            "pageErrors": len(page_errors),
            "externalRequests": len(external_requests),
        },
        "screenshots": screenshots,
        "sections": report,
        "checks": results,
    }
    (HERE / "test-results.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    md_lines = [
        "# 여덟 상태 v0.1.0 — Playwright 검증 결과",
        "",
        f"- 실행: {out['ranAt']}",
        f"- 대상: `{HTML_URI}`",
        f"- 검증 항목: **{passed}/{len(results)} PASS**, 실패 {failed}",
        f"- 콘솔 에러 {len(console_errors)} · pageerror {len(page_errors)} · 외부 요청 {len(external_requests)}",
        "",
        "| # | 결과 | 검증 항목 | 확인값 |",
        "|---:|---|---|---|",
    ]
    for i, r in enumerate(results, 1):
        detail = r["detail"].replace("|", "\\|").replace("\n", " ")[:160]
        md_lines.append(f"| {i} | {'PASS' if r['pass'] else 'FAIL'} | {r['name'].replace('|', '\\|')} | {detail} |")
    md_lines += ["", "## 스크린샷", ""]
    for name, path in screenshots.items():
        md_lines.append(f"- `{name}` — `{path}`")
    (HERE / "test-results.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")

    print(f"\n결과: {passed}/{len(results)} PASS · failed={failed} · consoleErrors={len(console_errors)} · pageErrors={len(page_errors)} · externalRequests={len(external_requests)}")
    print(f"저장: {HERE / 'test-results.json'}")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
