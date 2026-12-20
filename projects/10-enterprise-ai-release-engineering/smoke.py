import sys
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    errors = []
    for width in [1280,768,375]:
        page = browser.new_page(viewport=dict(width=width,height=850))
        page.on('pageerror',lambda error:errors.append(str(error)))
        page.goto(sys.argv[1])
        page.wait_for_selector('.BLOCK')
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        page.focus('select')
        page.keyboard.press('ArrowDown')
        page.wait_for_selector('text=Expensive upgrade',state='attached')
        pending = []
        page.route('**/case/D',lambda route:pending.append(route))
        page.select_option('select',index=3)
        page.wait_for_timeout(200)
        page.select_option('select',index=2)
        page.wait_for_selector('text=BASELINE 111 → C')
        pending[0].continue_()
        page.wait_for_timeout(250)
        for _ in range(4):
            page.click('#next')
        assert 'ROLLED_BACK' in page.inner_text('#trace')
        print(width,'passed')
    assert not errors,errors
