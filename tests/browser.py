"""Run against the local site only with playwright and chromium installed."""
import os, threading, functools
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(SimpleHTTPRequestHandler,directory='site'))
threading.Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.getenv("TEST_CHROME"))
    for width in [375,1280]:
        p=browser.new_page(viewport={'width':width,'height':920})
        p.goto('http://127.0.0.1:'+str(server.server_port))
        p.get_by_text('91.92%',exact=True).wait_for(timeout=4000)
        assert p.evaluate("document.body.scrollWidth <= innerWidth")
        p.click('#same')
        assert '86.11%' in p.inner_text('#out')
        p.get_by_label('Side A point 1').fill('16')
        assert 'whole counts' in p.inner_text('#out')
        p.click('#chessTab')
        assert p.locator('.num').all_inner_texts()==['Draw','White wins']
        p.click('#six')
        assert p.locator('.num').all_inner_texts()==['White wins','White wins']
        p.get_by_label('White pawn',exact=True).fill('a8')
        assert 'ranks' in p.inner_text('#out')
        p.click('#rook')
        assert p.locator('.num').all_inner_texts()==['Draw','Draw']
        assert p.evaluate("document.body.scrollWidth <= innerWidth")
        print(width,'passed')
    browser.close()
server.shutdown()
