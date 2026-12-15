#!/usr/bin/env python3
"""Scores must be saved, or the judge must be told they aren't. Run: python3 tests/saving.py"""
import sys
from playwright.sync_api import sync_playwright
sys.argv = sys.argv[:1]
import importlib.util, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
import http.server, socketserver, threading
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=str(ROOT), **k)
    def log_message(s, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start(); U = f"http://127.0.0.1:{srv.server_address[1]}/index.html"
bad = []
def check(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: bad.append(m)
START = "()=>{ S.pick={level:'ms',inst:'clarinet',round:'district',variant:null}; setMock(newMock()); S.who='teacher'; S.mock.student.name='Test A'; go('sheet'); }"
with sync_playwright() as p:
    b = p.chromium.launch(channel="chromium"); c = b.new_context(viewport={"width": 1024, "height": 768}, service_workers="block"); pg = c.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(U); pg.evaluate(START); k = pg.evaluate("()=>sectionKeys(FORM.sections[0])[0]")
    pg.evaluate("(k)=>{ S.mock.scores.teacher[k]=1; touch(); }", k); pg.reload(); check(pg.evaluate("(k)=>(store.get(LS.draft,{scores:{teacher:{}}}).scores.teacher[k])", k) == 1, "a score tapped right before the page closes is saved")
    pg.evaluate(START); pg.evaluate("(k)=>{ S.mock.saved=true; saveToHistory(S.mock,true); window.__id=S.mock.id; S.mock.scores.teacher[k]=1; touch(); S.pick.inst='flute'; setMock(newMock()); }", k); pg.wait_for_timeout(400)
    check(pg.evaluate("(k)=>getHistory().find(x=>x.id===window.__id).scores.teacher[k]", k) == 1, "a score tapped right before opening another student is saved")
    pg.evaluate(START); pg.evaluate("(k)=>{ Storage.prototype.setItem=function(){ throw new DOMException('full','QuotaExceededError'); }; S.mock.scores.teacher[k]=1; touch(); }", k); pg.wait_for_timeout(500)
    check("NOT being saved" in pg.inner_text("#toast") and "show" in (pg.get_attribute("#toast", "class") or ""), "the judge is told when scores can't be saved")
    check(not errs, f"no page errors {errs[:2]}"); b.close()
print(f"\n{len(bad)} failure(s)"); sys.exit(1 if bad else 0)
