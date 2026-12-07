"""Isolated Chromium DOM smoke, with simulated browser storage/queue (not Live Server)."""
from pathlib import Path
import json
from playwright.sync_api import sync_playwright
base=Path(__file__).resolve().parents[2]; fixture=Path(__file__).resolve().parent
html=(base/'templates/daily-english/view.html').read_text(); start=html.index('<section class="video-panel" id="lifecyclePanel">'); end=html.index('<section id="resultPanel"',start)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage']);page=b.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content(html[start:end]);page.evaluate('''()=>{const map=new Map();Object.defineProperty(window,'localStorage',{value:{get length(){return map.size},key:i=>[...map.keys()][i],getItem:k=>map.get(k)||null,setItem:(k,v)=>map.set(k,v)}});window.UVTBatch={open:async()=>({close(){}}),all:async()=>window.testQueue||[]};window.confirm=()=>true;}''')
    for name in ('lifecycle.js','lifecycle-ui.js'):page.add_script_tag(content=(base/'engine'/name).read_text())
    page.evaluate("()=>window.testUI=UVTLifecycleUI.mount({download:(name,blob)=>{window.lastDownload={name,size:blob.size}},isBusy:()=>false})")
    page.wait_for_function("!document.getElementById('lifecycleImport').disabled")
    page.locator('#lifecycleFiles').set_input_files([str(fixture/'audit.json'),str(fixture/'status.json')]);page.wait_for_function("document.getElementById('lifecycleCount').textContent.includes('技術通過 3')")
    assert '內容通過 0' in page.locator('#lifecycleCount').inner_text();assert '已登錄發布 0' in page.locator('#lifecycleCount').inner_text()
    row=page.locator('.lifecycle-row').filter(has_text='apart from').first;row.locator('summary').first.click();row.get_by_role('button',name='確認六項內容驗收').click();assert '須逐項' in page.locator('#lifecycleStatus').inner_text()
    for c in row.locator('input[type=checkbox]').all():c.check()
    row.get_by_role('button',name='確認六項內容驗收').click();page.wait_for_function("document.getElementById('lifecycleCount').textContent.includes('內容通過 1')")
    row=page.locator('.lifecycle-row').filter(has_text='apart from').first;row.get_by_role('textbox',name='YouTube 標題').fill('Example title');row.get_by_role('textbox',name='YouTube 說明').fill('Example description');row.locator('input[type=url]').fill('https://youtu.be/abcdef12345');row.locator('input[type=date]').fill('2020-12-07');row.get_by_role('button',name='登錄已發布').click();page.wait_for_function("document.getElementById('lifecycleCount').textContent.includes('已登錄發布 1')")
    page.locator('#lifecycleReload').click();page.wait_for_function("!document.getElementById('lifecycleReload').disabled");assert '已登錄發布 1' in page.locator('#lifecycleCount').inner_text()
    page.locator('#lifecycleBackup').click();assert page.evaluate('window.lastDownload.size')>100;assert not errors,errors
    print('PASS isolated Chromium: report import 3/3, explicit six-check gate, manual publication record, refresh, backup action; storage and queue simulated, no network or actual publish.')
    b.close()
