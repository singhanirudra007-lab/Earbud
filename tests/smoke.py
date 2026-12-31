"""Run from the repo with Python, Playwright and Chromium. No physical mic is used."""
from contextlib import contextmanager
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import os, shutil, tempfile
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

@contextmanager
def site():
    host = ThreadingHTTPServer(('127.0.0.1', 0),partial(Quiet, directory=str(root)))
    thread = Thread(target=host.serve_forever, daemon=True)
    thread.start()
    try:
        yield 'http://127.0.0.1:%s/' % host.server_port
    finally:
        host.shutdown()
        host.server_close()

with site() as origin, sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv('CHROMIUM') or shutil.which('chromium'),
        args=['--use-fake-device-for-media-stream','--autoplay-policy=no-user-gesture-required'])
    context = browser.new_context(permissions=['microphone','clipboard-read','clipboard-write'])
    page = context.new_page()
    page.set_default_timeout(6500)
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.add_init_script("""window.tracks=[];
      const capture = navigator.mediaDevices?.getUserMedia.bind(navigator.mediaDevices);
      if(capture) navigator.mediaDevices.getUserMedia = async opts => {
        const stream = await capture(opts);
        tracks.push(...stream.getTracks());
        return stream;
      };""")
    page.goto(origin)
    control = page.locator('recording-button button')
    assert page.evaluate('tracks.length') == 0
    def take():
        control.press('Space')
        page.locator('recording-button [data-state=live]').wait_for()
        page.wait_for_function("""() => {
          const root=document.querySelector('recording-button').shadowRoot;
          const c=root.querySelector('canvas');
          return root.querySelector('.time').textContent==='0:01' &&
           c.getContext('2d').getImageData(0,0,c.width,c.height).data.some(v=>v);
        }""")
        control.press('Enter')
        page.locator('recording-button [data-state=done]').wait_for()
        assert page.evaluate("tracks.every(t => t.readyState==='ended')")
        assert page.evaluate("document.querySelector('recording-button').lastRecording.size") > 1000
        assert page.evaluate("""async () => {
          const p=document.querySelector('audio');
          await p.play();p.pause();
          return p.readyState>=2;
        }""")
        return page.locator('audio').get_attribute('src')
    first = take()
    page.emulate_media(reduced_motion='reduce')
    second = take()
    assert first != second
    with page.expect_download() as download:
        page.locator('a[download]').click()
    assert download.value.path().stat().st_size == page.evaluate("document.querySelector('recording-button').lastRecording.size")
    print('Record, canvas, keyboard, repeat, reduced motion, download and playback OK')
    for name in ['agent-prompt.txt','embed.txt']:
        page.locator(f'[data-file="{name}"]').click()
        page.wait_for_function("() => document.querySelector('#notice').textContent.includes('copied')")
        assert page.evaluate('navigator.clipboard.readText()').strip() == (root/name).read_text().strip()
    page.goto(origin+'examples/with-playback.html')
    take()
    page.goto(origin+'examples/minimal.html')
    page.set_content('<!doctype html><html><body>'+(root/'embed.txt').read_text()+'</body></html>')
    page.set_viewport_size({'width':360,'height':700})
    take()
    print('Both copy actions, relative example and self-contained embed OK')
    page.goto(origin+'examples/minimal.html')
    page.evaluate("""() => { navigator.mediaDevices.getUserMedia = async () => {
      throw new DOMException('Denied','NotAllowedError');
    }; }""")
    control.click()
    page.get_by_role('alert').wait_for()
    assert 'Microphone' in page.get_by_role('alert').inner_text()
    page.reload()
    page.evaluate("""() => {
      const original = navigator.mediaDevices.getUserMedia;
      navigator.mediaDevices.getUserMedia = opts => new Promise(resolve => {
        window.grant = () => resolve(original(opts));
      });
    }""")
    control.click()
    page.get_by_role('button',name='Cancel').click()
    page.evaluate('grant()')
    page.wait_for_function("tracks.length===1 && tracks[0].readyState==='ended'")
    page.reload()
    control.click()
    page.locator('recording-button [data-state=live]').wait_for()
    page.evaluate("document.querySelector('recording-button').remove()")
    assert page.evaluate("tracks[0].readyState==='ended'")
    assert not errors,errors
    print('Permission denial, delayed grant after cancel and removal OK')
    browser.close()
