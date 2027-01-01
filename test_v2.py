#!/usr/bin/env python3
"""ai-eight-states v2 검증 — 점검 이력(직전 대비 변화) · MD 리포트 내려받기 · 교차 퍼널/감사 문의 링크.
결과: v2-results.json · 스크린샷: v2-shots/
"""
import json, os
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
HTML_URI = (ROOT / 'index.html').resolve().as_uri()
SHOTS = ROOT / 'v2-shots'
SHOTS.mkdir(exist_ok=True)

checks = []
def check(name, ok, detail=''):
    checks.append({'name': name, 'pass': bool(ok), 'detail': str(detail)[:300]})
    print(('PASS ' if ok else 'FAIL ') + name + (' — ' + str(detail)[:150] if detail != '' else ''))

console_errors, page_errors, external = [], [], []
def hook(page):
    page.on('console', lambda m: console_errors.append(m.text) if m.type == 'error' else None)
    page.on('pageerror', lambda e: page_errors.append(str(e)))
    page.on('request', lambda r: external.append(r.url) if not r.url.startswith('file://') and not r.url.startswith('data:') and not r.url.startswith('blob:') else None)

def new_page(browser, w=1440, h=900, **kw):
    ctx = browser.new_context(viewport={'width': w, 'height': h}, locale='ko-KR', accept_downloads=True, **kw)
    page = ctx.new_page(); hook(page)
    page.goto(HTML_URI); page.wait_for_timeout(250)
    return ctx, page

with sync_playwright() as p:
    browser = p.chromium.launch(args=['--no-sandbox'])
    ctx, page = new_page(browser)

    # 1) 초기: 이력 없음 → 숨김
    check('초기 이력 박스 숨김', page.locator('#historyBox').is_hidden())

    # 2) 프리셋 불러오기 → 오늘 첫 기록
    page.locator('.preset-card[data-preset="rag"]').click(); page.wait_for_timeout(350)
    check('프리셋 후 이력 박스 표시', page.locator('#historyBox').is_visible())
    delta = page.locator('#historyDelta').inner_text()
    check('첫 기록 문구', '첫 점검 기록' in delta and '76점' in delta, delta)
    hist = page.evaluate('window.AI8.getHistory()')
    check('이력 1건 저장', len(hist) == 1 and hist[-1]['score'] == 76, hist)
    check('이력 목록 1줄', page.locator('#historyList li').count() == 1, page.locator('#historyList li').count())

    # 3) reload 후 이력 유지
    page.reload(); page.wait_for_timeout(300)
    hist = page.evaluate('window.AI8.getHistory()')
    check('reload 후 이력 유지', len(hist) == 1 and hist[-1]['score'] == 76, hist)

    # 4) 어제 기록을 심고 reload → 직전 대비 변화 표시
    page.evaluate("""() => {
      const h = JSON.parse(localStorage.getItem('ai-eight-states:history:v1'));
      h.unshift({ at:'2026-12-30T10:00:00.000Z', date:'2026-12-30', time:'10:00', score:70, pass:30, fail:15, na:1, unchecked:2, blockers:4, feature:'사내 규정 RAG 챗봇' });
      h[h.length-1].score = 76;
      localStorage.setItem('ai-eight-states:history:v1', JSON.stringify(h));
    }""")
    page.reload(); page.wait_for_timeout(300)
    delta = page.locator('#historyDelta').inner_text()
    check('직전 대비 ▲6점 문구', '직전 점검(12월 30일)' in delta and '70점' in delta and '76점' in delta and '▲6점' in delta, delta)
    check('이력 목록 2줄', page.locator('#historyList li').count() == 2, page.locator('#historyList li').count())
    check('목록에 ▲6 표시', '▲6' in page.locator('#historyList').inner_text(), page.locator('#historyList').inner_text().replace('\n', ' | '))
    page.locator('#scoreCard').scroll_into_view_if_needed(); page.wait_for_timeout(150)
    page.screenshot(path=str(SHOTS / 'desktop-history-funnel.png'))

    # 5) 판정 변경 → 오늘 칸이 갱신(개수 유지)
    page.locator('.item[data-id="s1-1"] .v-btn[data-verdict="fail"]').click(); page.wait_for_timeout(200)
    hist2 = page.evaluate('window.AI8.getHistory()')
    check('판정 변경 시 오늘 칸 갱신(개수 유지)', len(hist2) == 2 and hist2[-1]['date'] == hist[-1]['date'], [h['score'] for h in hist2])
    check('오늘 점수 변화 반영', hist2[-1]['score'] != hist[-1]['score'], f"{hist[-1]['score']} -> {hist2[-1]['score']}")

    # 6) '이번 점검 기록' 버튼 → 오늘 기록 1건 추가
    n_before = len(hist2)
    page.locator('.hist-save').click(); page.wait_for_timeout(200)
    hist3 = page.evaluate('window.AI8.getHistory()')
    check('이번 점검 기록 버튼 → 1건 추가', len(hist3) == n_before + 1, f'{n_before} -> {len(hist3)}')
    check('기록 토스트', '이번 점검을 기록했어요' in page.locator('#toastMsg').inner_text(), page.locator('#toastMsg').inner_text())

    # 7) MD 리포트 저장
    with page.expect_download() as dl:
        page.locator('.top-actions [data-action="save-md"]').click()
    md_path = SHOTS / '_report_tmp.md'
    dl.value.save_as(str(md_path))
    md = md_path.read_text(encoding='utf-8')
    check('MD 파일명 .md · 기능명 포함', dl.value.suggested_filename.endswith('.md') and '사내-규정-RAG-챗봇' in dl.value.suggested_filename, dl.value.suggested_filename)
    check('MD 리포트 헤더·점수', md.startswith('# AI 기능 「여덟 상태」 출시 전 체크') and '출시 가능 점수:' in md, md.split('\n')[0])
    check('MD 리포트 직전 대비 줄', '직전 점검 대비' in md, [l for l in md.split('\n') if '직전' in l][:1])
    check('MD 리포트 48항목', md.count('- [x] [') + md.count('- [ ] [') == 48, md.count('- [x] [') + md.count('- [ ] ['))
    md_path.unlink()

    # 8) 교차 퍼널 · 감사 문의 링크
    cards = page.locator('.funnel-card')
    check('퍼널 카드 4장', cards.count() == 4, cards.count())
    hrefs = [cards.nth(i).get_attribute('href') for i in range(cards.count())]
    check('jopan-i 링크', hrefs[0] == 'https://zciop.github.io/jopan-i/', hrefs[0])
    check('hangul-ui-lint 링크', hrefs[1] == 'https://github.com/zciop/hangul-ui-lint', hrefs[1])
    check('steam-page-lint 링크', hrefs[2] == 'https://github.com/zciop/steam-page-lint', hrefs[2])
    check('감사 문의 이슈 템플릿 링크', hrefs[3] == 'https://github.com/zciop/ai-eight-states/issues/new?template=audit-request.yml', hrefs[3])
    tgt = [cards.nth(i).get_attribute('target') for i in range(cards.count())]
    rel = [cards.nth(i).get_attribute('rel') for i in range(cards.count())]
    check('새 탭 + rel=noopener', all(t == '_blank' for t in tgt) and all(r == 'noopener' for r in rel), f'{tgt} {rel}')
    tpl = (ROOT / '.github' / 'ISSUE_TEMPLATE' / 'audit-request.yml')
    check('감사 문의 이슈 템플릿 파일 존재', tpl.exists() and 'name:' in tpl.read_text(encoding='utf-8'), tpl.exists())
    page.locator('#nextTitle').scroll_into_view_if_needed(); page.wait_for_timeout(200)
    page.screenshot(path=str(SHOTS / 'desktop-funnel.png'))

    ov = page.evaluate('document.documentElement.scrollWidth - window.innerWidth')
    check('데스크톱 가로 넘침 0', ov <= 0, ov)
    ctx.close()

    # ── 모바일 390 ──
    mctx, mp = new_page(browser, 390, 844, is_mobile=True, has_touch=True)
    mp.locator('.preset-card[data-preset="rag"]').click(); mp.wait_for_timeout(350)
    mp.locator('#historyBox').scroll_into_view_if_needed(); mp.wait_for_timeout(200)
    mov = mp.evaluate('document.documentElement.scrollWidth - window.innerWidth')
    check('모바일 이력 박스 가로 넘침 0', mov <= 0, mov)
    box = mp.locator('#historyBox').bounding_box()
    check('모바일 이력 박스 폭 ≤ 390', box and box['x'] >= 0 and box['x'] + box['width'] <= 390.5, box)
    mp.screenshot(path=str(SHOTS / 'mobile-history.png'))
    mp.locator('#nextTitle').scroll_into_view_if_needed(); mp.wait_for_timeout(250)
    mov2 = mp.evaluate('document.documentElement.scrollWidth - window.innerWidth')
    check('모바일 퍼널 가로 넘침 0', mov2 <= 0, mov2)
    for i in range(mp.locator('.funnel-card').count()):
        b = mp.locator('.funnel-card').nth(i).bounding_box()
        if not (b and b['x'] >= -0.5 and b['x'] + b['width'] <= 390.5):
            check(f'모바일 퍼널 카드 {i} 폭', False, b); break
    else:
        check('모바일 퍼널 카드 4장 모두 뷰포트 안', True)
    mp.screenshot(path=str(SHOTS / 'mobile-funnel.png'))
    mctx.close()
    browser.close()

check('콘솔 에러 0', len(console_errors) == 0, console_errors[:3])
check('페이지 에러 0', len(page_errors) == 0, page_errors[:3])
check('외부 네트워크 요청 0', len(external) == 0, external[:3])

passed = sum(1 for c in checks if c['pass'])
out = {'total': len(checks), 'passed': passed, 'failed': len(checks) - passed, 'checks': checks,
       'console_errors': console_errors, 'page_errors': page_errors, 'external_requests': external}
(ROOT / 'v2-results.json').write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding='utf-8')
print(f"\n=== v2 {passed}/{len(checks)} PASS · FAIL {len(checks)-passed} ===")
