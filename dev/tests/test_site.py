"""Browser tests for the admin page and the public market list, against a fake schedule API.
Needs: pip install playwright && playwright install chromium.  Run: python dev/tests/test_site.py
"""
import json, subprocess
from pathlib import Path
import datetime as _dt
D=lambda n:(_dt.date.today()+_dt.timedelta(days=n)).isoformat()
ROOT = Path(__file__).resolve().parents[2]
from playwright.sync_api import sync_playwright
store={'list':[],'mode':'ok'}
H={"Access-Control-Allow-Origin":"*","Content-Type":"application/json"}
def api(route):
    r=route.request; u=r.url
    if store['mode']=='down': return route.abort()
    if r.method=="OPTIONS": return route.fulfill(status=204,headers={"Access-Control-Allow-Origin":"*","Access-Control-Allow-Headers":"*","Access-Control-Allow-Methods":"GET,PUT"})
    if r.method=="PUT":
        if store['mode']=='500': return route.fulfill(status=500,body='oops',headers=H)
        if r.headers.get("authorization")!="Bearer secret": return route.fulfill(status=401,body='{"error":"Wrong password"}',headers=H)
        if 'check=1' in u: return route.fulfill(status=200,body='{"ok":true}',headers=H)
        store['list']=sorted(json.loads(r.post_data),key=lambda e:e['date']+e['start']); return route.fulfill(status=200,body=json.dumps({"ok":True,"events":store['list']}),headers=H)
    route.fulfill(status=200,body=json.dumps(store['list']),headers=H)
with sync_playwright() as p:
    b=p.chromium.launch()
    def page(url,w=390):
        pg=b.new_page(viewport={'width':w,'height':844}); pg.route("**/fonts.g*/**",lambda r:r.abort()); pg.route("https://api.thatswhatshebaked.shop/**",api); pg.goto(url); return pg
    A=(ROOT/'admin'/'index.html').as_uri()
    store['mode']='500'; pg=page(A); pg.fill('#pw','wrong'); pg.click('#loginForm button'); pg.wait_for_timeout(300)
    print('500 login ->', pg.inner_text('#msg'), '| app hidden:', 'hidden' in pg.get_attribute('#app','class'))
    store['mode']='down'; pg.click('#loginForm button'); pg.wait_for_timeout(300); print('offline ->',pg.inner_text('#msg'))
    store['mode']='ok'; pg.fill('#pw','secret'); pg.uncheck('#remember'); pg.click('#loginForm button'); pg.wait_for_timeout(300)
    print('session only, localStorage:', pg.evaluate('localStorage.getItem("twsb_pw")'))
    pg.reload(); pg.wait_for_timeout(400); print('after reload localStorage:', pg.evaluate('localStorage.getItem("twsb_pw")'), '| logged in:', 'hidden' not in pg.get_attribute('#app','class'))
    for nm,d in [('A Mkt',D(7)),('B Mkt',D(14)),('C Mkt',D(21))]:
        pg.fill('#name',nm); pg.fill('#date',d); pg.click('#saveBtn'); pg.wait_for_timeout(250)
    # edit C, then delete A, then save edit -> must replace C only
    pg.click('.ev:nth-child(3) button.ghost:not(.danger)'); pg.fill('#name','C Mkt EDITED')
    dl=pg.locator('.ev:nth-child(1) button.danger'); dl.click(); dl.click(); pg.wait_for_timeout(300)
    print('form reset after delete:', pg.input_value('#name')=='' , [e['name'] for e in store['list']])
    # stale-tab: second tab adds; first tab adds -> both kept
    pg2=page(A); pg2.fill('#pw','secret'); pg2.click('#loginForm button'); pg2.wait_for_timeout(400); pg2.fill('#name','From tab 2'); pg2.fill('#date',D(35)); pg2.click('#saveBtn'); pg2.wait_for_timeout(250)
    pg.fill('#name','From tab 1'); pg.fill('#date',D(42)); pg.click('#saveBtn'); pg.wait_for_timeout(250)
    print('both tabs kept:', [e['name'] for e in store['list']])
    
    # public page edge cases
    store['list']=[{'date':D(7),'start':'','end':'','name':'NoTime'*1,'address':'','note':'Pink tent'},{'date':D(8),'start':'09:00','end':'12:00','name':'Supercalifragilisticexpialidociousmarketnamewithoutanyspacesatall','address':'1 Main St, Punta Gorda, FL','note':''}]
    pp=page((ROOT/'index.html').as_uri()+'#markets'); pp.wait_for_timeout(600)
    print('pub scrollWidth', pp.evaluate('document.documentElement.scrollWidth'), '| leading dot?', pp.evaluate('[...document.querySelectorAll("#market-list article p")].map(p=>p.textContent.trim())'))
    print('empty links:', pp.evaluate('[...document.querySelectorAll("a")].filter(a=>!a.textContent.trim()).length'))
    print('nav custom ->', pp.evaluate('[...document.querySelectorAll("a")].filter(a=>/Custom Creations|Find us at the market/.test(a.textContent)).map(a=>a.textContent.trim()+"="+a.getAttribute("href"))'))
    print('small taps:', pp.evaluate('[...document.querySelectorAll("a,button")].filter(e=>{const r=e.getBoundingClientRect();return r.height>0&&r.height<40}).map(e=>e.textContent.trim().slice(0,25)+":"+Math.round(e.getBoundingClientRect().height))'))
    print('h1:', pp.evaluate('document.querySelector("h1")?.textContent'), '| placeholders:', pp.evaluate('(document.body.innerText.match(/\\[[^\\]]+\\]|Instagram|@|mailto/g)||[])'))
    
    b.close()
