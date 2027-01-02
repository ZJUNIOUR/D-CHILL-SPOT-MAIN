import os
import subprocess
from contextlib import contextmanager
from urllib.request import Request, urlopen
from urllib.error import HTTPError


@contextmanager
def local_server():
    env = dict(os.environ, PORT='0', BIND_ADDRESS='127.0.0.1')
    with subprocess.Popen(['node','server.mjs'], env=env, stdout=subprocess.PIPE, text=True) as proc:
        try:
            port = int(proc.stdout.readline().split()[-1])
            yield f'http://127.0.0.1:{port}/'
        finally:
            proc.terminate()


def check_headers(base):
    for path, method, code in [('', 'GET', 200), ('menu.json','HEAD',200),
                               ('missing-test-page','GET',404), ('','POST',405)]:
        try:
            response = urlopen(Request(base+path, method=method), timeout=5)
        except HTTPError as error:
            response = error
        with response:
            assert response.status == code
            h = response.headers
            assert h['X-Frame-Options'] == 'DENY'
            assert h['X-Content-Type-Options'] == 'nosniff'
            assert h['Referrer-Policy'] == 'no-referrer'
            assert h['Permissions-Policy'] == 'camera=(), microphone=(), geolocation=()'
            policy = h['Content-Security-Policy'].split('; ')
            for directive in ["default-src 'none'", "script-src 'self'", "frame-ancestors 'none'", "base-uri 'none'", "form-action 'none'"]:
                assert directive in policy
            assert 'Set-Cookie' not in h and 'Access-Control-Allow-Origin' not in h
            if method == 'HEAD':
                assert response.read() == b'' and h.get_content_type() == 'application/json'
    print('Response checks passed')


import json
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

data = json.loads(Path('site/menu.json').read_text(encoding='utf8'))
errors = []
with local_server() as base, sync_playwright() as pw:
    check_headers(base)
    browser = pw.chromium.launch(channel='chrome')
    for width in (390, 1440, 768, 320):
        p = browser.new_page(viewport=dict(width=width,height=850),color_scheme='light')
        p.set_default_timeout(3500)
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
        p.goto(base)
        p.wait_for_selector('.picks a')
        assert p.evaluate('Array.from(document.images).every(i=>i.naturalWidth>0)')
        if os.getenv('SAVE_PREVIEWS'):
            p.screenshot(path=f'preview{width}.jpg')
        def fits():
            assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'), width
        fits()
        p.click('#theme')
        p.reload()
        assert p.locator('html').get_attribute('data-theme')=='dark'
        p.click('.cta')
        p.wait_for_selector('article')
        photos = p.locator('article img')
        assert p.evaluate('''() => {
            const matched = new Set()
            for (const card of document.querySelectorAll('article')) {
                const name = card.querySelector('h3').textContent
                if (!menuPhotos[name]) continue
                if (card.querySelector('img')?.getAttribute('src') !== 'images/menu/'+menuPhotos[name]) return false
                matched.add(name)
            }
            return matched.size > 0 && matched.size === Object.keys(menuPhotos).length
        }''')
        assert photos.evaluate_all("""async images => {
            await Promise.all(images.map(image => {
                image.loading = 'eager'
                return image.decode()
            }))
            return images.every(image => image.naturalWidth && image.width > 0)
        }""")
        fits()
        assert '$0.00' not in p.inner_text('main#catalog')
        p.click('summary')
        assert p.is_visible('details[open] p')
        p.click('#theme')
        for cat in data['categories']:
            p.select_option('select',value=cat)
            items = [i for i in data['items'] if cat in i['categories']]
            assert p.locator('h3').all_text_contents()==[i['name'] for i in items]
            prices = [f'${v:.2f}' for i in items for v in (list(i['sizes'].values()) if 'sizes' in i else [i['price']])]
            assert p.locator('article strong').all_text_contents()==prices
            fits()
        p.select_option('select',value='')
        p.fill('input','jerk chicken meal')
        assert p.locator('h3').all_text_contents()==['Jerk Chicken Meal']
        p.fill('input','xxxx')
        assert not p.locator('article').count()
        for link in p.locator('#photos a').all():
            p.click('nav a:first-child')
            link.click()
            expect(p.locator('select')).to_have_value(link.get_attribute('href').split('/')[1])
        p.click('.brand')
        p.click('.preview .row a')
        p.wait_for_selector('article')
        p.close()
        print(width,'passed')
    browser.close()
assert not errors, errors

