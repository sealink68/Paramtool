import base64, json, struct, subprocess, sys, threading, http.server, functools
from playwright.sync_api import sync_playwright
ico=open("/workspace/icons/paramtool.ico","rb").read()
_n=struct.unpack_from("<H", ico, 4)[0]
_sizes=[]
_p=6
for _i in range(_n):
    _w,_h,_,_,_,_,_ln,_off=struct.unpack_from("<BBBBHHII", ico, _p); _p+=16
    _sizes.append((_w or 256, _h or 256, ico[_off:_off+8]==b"\x89PNG\r\n\x1a\n"))
assert _sizes==[(16,16,True),(32,32,True),(48,48,True),(64,64,True),(128,128,True),(256,256,True)], _sizes
_ps=open("/workspace/refresh-shortcut.ps1","rb").read()
assert b"IconLocation" in _ps and b"paramtool.ico" in _ps and b"',0'" in _ps
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
srv=http.server.ThreadingHTTPServer(("127.0.0.1",8765),functools.partial(Q,directory="/workspace/ESC_tool")); threading.Thread(target=srv.serve_forever,daemon=True).start()
URL="http://127.0.0.1:8765/index.html"
GATE="c501cc5bc08c04549037c86cfb1a344305446ff5e5fcd1801f8ae7d14b216b59"
GATE_JS="localStorage.setItem('dk.gate.unlocked','%s')" % GATE
res=[]
def ok(n,c): res.append((n,bool(c))); print(("PASS " if c else "FAIL ")+n)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True)
    def page(cfg, perm="granted", picked=False, state=True, lang="nl"):
        ctx=b.new_context(service_workers="block"); pg=ctx.new_page()
        pg.add_init_script("sessionStorage.setItem('mockcfg',%s);sessionStorage.setItem('perm',%s);%s" % (json.dumps(json.dumps(cfg)), json.dumps(perm), "sessionStorage.setItem('dirPicked','1');" if picked else ""))
        pg.add_init_script(path="/workspace/esctest/mock.js")
        pg.goto(URL)
        if state:
            pg.evaluate("k=>{for (const key of Object.keys(localStorage)) {} }", None)
        return ctx,pg
    def wiz(pg, lang="nl", first="Jan", last="P", role="ESC", until="app"):
        for _ in range(12):
            pg.wait_for_selector("#wiz, #unsup, #latest, #iosHint", timeout=10000)
            w = pg.query_selector("#wiz")
            step = w.get_attribute("data-step") if w else ""
            if until == step:
                return
            if not w:
                return
            if step == "first":
                pg.fill("#fn", first); pg.click("#wizNext")
            elif step == "last":
                pg.fill("#lnm", last); pg.click("#wizNext")
            elif step == "role":
                pg.click("#roleEsa" if role == "ESA" else "#roleEsc")
            elif step == "lang":
                pg.click("#card button[data-l=%s]" % lang)
                pg.wait_for_selector("#wiz[data-step=share], #unsup, #iosHint, #latest")
            elif step == "share":
                if pg.query_selector("#wizNext"): pg.click("#wizNext")
                elif pg.query_selector("#renew"): pg.click("#renew")
                else: pg.click("#pick")
                pg.wait_for_selector("#wiz[data-step=docs], #latest, #iosHint, #unsup")
            elif step == "docs":
                pg.click("#wizDone")
                pg.wait_for_selector("#latest, #iosHint, #unsup")
            else:
                return
    # access gate: no real code, only the published hash and a test-only override
    ctx=b.new_context(service_workers="block"); pg=ctx.new_page()
    pg.add_init_script("window.__picks=0; var _pick=window.showDirectoryPicker; if(_pick) window.showDirectoryPicker=function(){ window.__picks++; return _pick.apply(this, arguments); };")
    pg.goto(URL); pg.wait_for_selector("#gateTitle:has-text('Toegangscode')")
    ok("gate blocks the app until a code is accepted", pg.evaluate("document.body.classList.contains('locked')") and pg.is_hidden(".app") and pg.inner_text("#gateOpen")=="Openen" and pg.evaluate("window.__picks")==0)
    pg.fill("#gateCode", "nope"); pg.click("#gateOpen"); pg.wait_for_selector("#gateErr:not([hidden])")
    ok("wrong code is rejected and stores nothing", pg.inner_text("#gateErr")=="Code niet juist." and pg.evaluate("localStorage.getItem('dk.gate.unlocked')") is None and pg.evaluate("document.body.classList.contains('locked')"))
    pg.click("#gateSeg button[data-l=fr]"); pg.wait_for_selector("#gateOpen:has-text('Ouvrir')")
    ok("gate follows the language switch", pg.inner_text("#gateTitle")=="Code d'accès" and pg.inner_text("#gateP").startswith("Saisissez"))
    pg.fill("#gateCode", "nope"); pg.click("#gateOpen"); pg.wait_for_selector("#gateErr:has-text('Code incorrect')")
    ok("wrong code message follows the language", pg.inner_text("#gateErr")=="Code incorrect.")
    pg.click("#gateSeg button[data-l=nl]"); pg.wait_for_selector("#gateOpen:has-text('Openen')")
    pg.evaluate("localStorage.setItem('dk.gate.unlocked','0000000000000000000000000000000000000000000000000000000000000000')")
    pg.reload(); pg.wait_for_selector("#gate")
    ok("a stored hash that is not the config hash still locks", pg.evaluate("document.body.classList.contains('locked')") and pg.is_hidden(".app"))
    pg.evaluate("localStorage.setItem('dk.gate.unlocked', OE.CFG.accessHash)")
    pg.reload(); pg.wait_for_selector("#wiz[data-step=first]")
    ok("storing the config hash skips the gate", pg.is_hidden("#gate") and pg.get_attribute("#lock","title")=="Vergrendelen" and pg.evaluate("localStorage.getItem('dk.gate.unlocked')")==GATE)
    pg.click("#lock"); pg.wait_for_selector("#gateTitle:has-text('Toegangscode')")
    ok("lock button clears the key and shows the gate", pg.evaluate("localStorage.getItem('dk.gate.unlocked')") is None and pg.is_hidden(".app") and pg.is_hidden("#lock"))
    fake=pg.evaluate("""async () => {
      var buf = await crypto.subtle.digest('SHA-256', new TextEncoder().encode('dk-apps-gate:test-only'));
      var hex = Array.from(new Uint8Array(buf)).map(function (b) { return ('0'+b.toString(16)).slice(-2); }).join('');
      OE.CFG.accessHash = hex; return hex;
    }""")
    pg.fill("#gateCode", "test-only"); pg.click("#gateOpen"); pg.wait_for_selector("#wiz[data-step=first]")
    ok("typing a code whose hash matches the config opens the app", pg.is_hidden("#gate") and pg.evaluate("localStorage.getItem('dk.gate.unlocked')")==fake and fake != GATE)
    ctx.close()
    # 1 first use
    ctx,pg=page({})
    pg.wait_for_selector("#wiz[data-step=first]")
    ok("wizard has no setup banner", pg.query_selector("#setupBat") is None and pg.query_selector("#setupBanner") is None and "Paramtool_setup.bat" not in pg.inner_text("#wiz") and "Al gedaan, verder" in pg.inner_text("#wizNext"))
    wiz(pg, first="Jan", last="Peeters", until="share")
    pg.wait_for_selector("#pick"); ok("first use: wizard share step", "TechTip - Documenten" in pg.inner_text("#pick") and pg.get_attribute("#wiz","data-step")=="share")
    ok("share step has no setup banner", pg.query_selector("#setupBat") is None and "Paramtool_setup.bat" not in pg.inner_text("#wiz"))
    ok("share hint says to pick the library, not param", "TechTip - Documenten" in pg.inner_text("#shareHint") and "General\\Upload\\projecten\\param" in pg.inner_text("#shareHint") and "niet de map param" in pg.inner_text("#shareHint"))
    pg.click("#pick"); pg.wait_for_selector("#wiz[data-step=docs]")
    ok("TechTip picker remembers an id and starts in documents", "picker:techtip" in pg.evaluate("__log") and "start:documents" in pg.evaluate("__log"))
    ok("documents hint says Openbare documenten", "Openbare documenten" in pg.inner_text("#wiz") and "C:\\Users\\Public\\Documents" in pg.inner_text("#wiz"))
    pg.click("#wizDone"); pg.wait_for_selector("#latest")
    pg.set_viewport_size({"width":1280,"height":720})
    def box(sel):
        return pg.evaluate("""sel => { var e=document.querySelector(sel); if(!e) return null; var r=e.getBoundingClientRect(); return {top:r.top,bottom:r.bottom,left:r.left,right:r.right}; }""", sel)
    sp, ss, sf = box("#prod"), box("#save"), box("#fam")
    ok("desktop: Opslaan sits in the photo column", ss and sp and sf and ss["left"] > sf["right"] - 8 and abs(((ss["left"]+ss["right"])/2) - ((sp["left"]+sp["right"])/2)) < 80)
    ok("desktop: Opslaan is directly under the photo", ss["top"] >= sp["bottom"] - 1 and ss["top"] < sp["bottom"] + 48)
    pg.set_viewport_size({"width":390,"height":844})
    sp, ss, sf = box("#prod"), box("#save"), box("#fam")
    ok("mobile: Opslaan under the photo and above the fields", ss["top"] >= sp["bottom"] - 1 and ss["bottom"] <= sf["top"] + 1)
    pg.set_viewport_size({"width":1280,"height":720})
    tree=pg.evaluate("Object.keys(__root.c.General.c.Upload.c.projecten.c)")
    ok("first use: projecten + param created", "param" in tree)
    ok("first use: handle stored", pg.evaluate("sessionStorage.getItem('dirPicked')")=="1")
    pg.click("#latest"); pg.wait_for_selector("#latestNone")
    ok("sources collapsed by default", pg.is_hidden("#srcBody"))
    pg.click("#srcTog")
    box=pg.inner_text("#srcBox")
    ok("none: one Documents pick, no EEPS or OSI-param row", "Public Documents" in box and "C:\\Users\\Public\\Documents" in box and "Toestaan" in box and "EEPS" not in box and "OSI-param" not in box and "filepicker" not in pg.evaluate("__log"))
    # 2 remembered handle, granted: reload goes directly to form, no picker
    pg.reload(); pg.wait_for_selector("#latest")
    ok("remembered handle: form after reload without picker", pg.evaluate("__log").count("picker")==0)
    ctx.close()
    # 3 prompt path
    ctx,pg=page({"params":[["a.xml",1]]}, perm="prompt", picked=True)
    wiz(pg, until="share")
    pg.wait_for_selector("#renew")
    ok("prompt: one 'Toestaan' button", pg.inner_text("#renew").strip()=="Toestaan")
    ok("prompt: share can be changed", "wijzigen" in pg.inner_text("#pick") and "TechTip - Documenten" in pg.inner_text("#pick"))
    pg.click("#renew"); pg.wait_for_selector("#wiz[data-step=docs]"); pg.click("#wizDone"); pg.wait_for_selector("#latest")
    ok("prompt: one click requests permission -> form", "request" in pg.evaluate("__log") and "picker" not in pg.evaluate("__log"))
    # one match
    pg.click("#latest"); pg.wait_for_selector("#latestUse")
    ok("one: proposal shows name/time/size", "a.xml" in pg.inner_text("#latestList") and "B" in pg.inner_text("#latestList"))
    pg.click("#latestOther")
    ok("other-file picker without a device starts in param", "fileId:file-esc" in pg.evaluate("__log") and "fileStart:param" in pg.evaluate("__log"))
    pg.click("#latest"); pg.wait_for_selector("#latestUse")
    pg.click("#latestUse"); ok("one: f.file filled", "a.xml" in pg.inner_text("#fileT"))
    ctx.close()
    # newest across source trees: recursive, extension case, .mhx and other ext ignored
    ctx,pg=page({"sources":{"pavis3":[["sub/new.mot",0,30],["B.XML",2,2048],["old.xml",10],["skip.mhx",0,99],["e.txt",0]],"downloads":[["c.eep",4]]},"docsPaths":[["Pavis3/side/ignore.xml",0,80],["Loose/file.xml",0,80]]}, picked=True)
    wiz(pg, lang="fr"); pg.wait_for_selector("#latest")
    ok("fr: button translated", "Récupérer" in pg.inner_text("#latest"))
    pg.click("#latest"); pg.wait_for_selector("#latestUse")
    shown=pg.inner_text("#latestList")
    ok("newest recursive, mhx/txt/outside projects ignored: %s"%shown.replace("\n"," "), "new.mot" in shown and "skip.mhx" not in shown and "e.txt" not in shown and "old.xml" not in shown and "ignore.xml" not in shown and "file.xml" not in shown)
    pg.click("#latestUse"); ok("newest fills file", "new.mot" in pg.inner_text("#fileT"))
    ctx.close()
    # full save using fetched file
    ctx,pg=page({"params":[["z.xml",0]]}, picked=True)
    wiz(pg); pg.wait_for_selector("#latest")
    pg.select_option("#fam", label="Kentaur"); pg.select_option("#sub", index=1); pg.fill("#dos","D1"); pg.fill("#ser","S"); pg.fill("#ord","O")
    pg.click("#latest"); pg.click("#latestUse"); pg.click("#save"); pg.wait_for_selector("#rFile")
    fn=pg.inner_text("#rFile"); ok("save with fetched file: name %s"%fn, fn.endswith(".xml") and "D1" in fn)
    copied=pg.evaluate("Object.keys(__root.c.General.c.Upload.c.projecten.c.param.c)")
    ok("renamed copy in projecten/param", any(k.endswith(".xml") and "D1" in k for k in copied))
    ok("original is never deleted", "z.xml" in pg.evaluate("Object.keys(__sources.docs.c.Pavis3.c.projects.c)") and pg.query_selector("#delSrc") is None)
    flat=pg.evaluate("() => { var p=__root.c.General.c.Upload.c.projecten.c.param.c; return Object.keys(p).every(function(k){return p[k].kind!=='directory';}) && !__root.c.General.c.Upload.c.projecten.c.Kerberos; }")
    ok("files are flat in param", flat)
    # lang + name remembered across reload, change via form link
    pg.reload(); pg.wait_for_selector("#whoName")
    ok("reload keeps name", pg.inner_text("#whoName")=="Jan P")
    ok("reload keeps lang (nl)", "Laatste parameterfile" in pg.inner_text("#latest") and "Wijzigen" in pg.inner_text("#whoEdit"))
    pg.click("#whoEdit"); pg.fill("#fn","Marie"); pg.fill("#lnm","Dubois"); pg.click("#go"); pg.wait_for_selector("#whoName")
    ok("change name via 'Wijzigen' returns to form", pg.inner_text("#whoName")=="Marie Dubois")
    pg.click("#seg button[data-l=fr]") if pg.is_visible("#seg button[data-l=fr]") else pg.evaluate("document.querySelector('#seg button[data-l=fr]').click()")
    pg.wait_for_selector("#whoEdit:has-text('Modifier')")
    pg.reload(); pg.wait_for_selector("#whoName")
    ok("changed name+lang (fr) survive reload", pg.inner_text("#whoName")=="Marie Dubois" and "Récupérer" in pg.inner_text("#latest"))
    ok("stored in localStorage", '"lang":"fr"' in pg.evaluate("localStorage.getItem('esc_state')"))
    ok("chrome: no browser banner", pg.is_hidden("#brw"))
    ctx.close()
    # Edge UA
    EUA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36 Edg/130.0.0.0"
    ctx=b.new_context(service_workers="block", user_agent=EUA, permissions=["clipboard-read","clipboard-write"]); pg=ctx.new_page()
    pg.add_init_script("sessionStorage.setItem('mockcfg','{}')"); pg.add_init_script(path="/workspace/esctest/mock.js"); pg.goto(URL)
    pg.wait_for_selector("#brw:not([hidden])")
    ok("edge: banner (NL+FR before lang)", "Google Chrome" in pg.inner_text("#brw") and "Edge" in pg.inner_text("#brw") and "Copier" in pg.inner_text("#brw"))
    pg.fill("#fn","A"); pg.click("#wizNext"); pg.fill("#lnm","B"); pg.click("#wizNext"); pg.click("#roleEsc")
    pg.wait_for_selector("#wiz[data-step=lang]"); pg.click("#card button[data-l=nl]")
    ok("edge: NL only after lang", "Link kopiëren" in pg.inner_text("#brwCopy") and "Copier" not in pg.inner_text("#brw"))
    pg.click("#brwCopy"); pg.wait_for_selector("#brwMsg:has-text('gekopieerd')")
    ok("edge: copy puts URL on clipboard", pg.evaluate("navigator.clipboard.readText()")=="https://sealink68.github.io/Paramtool/")
    pg.click("#brwGo"); ok("edge: 'Toch doorgaan' hides banner", pg.is_hidden("#brw"))
    pg.wait_for_selector("#pick")
    ok("edge: stays dismissed in session, flow usable", pg.is_hidden("#brw"))
    pg.reload(); pg.wait_for_selector("#pick"); ok("edge: dismissed survives reload in same session", pg.is_hidden("#brw"))
    ctx.close()
    ctx=b.new_context(service_workers="block", user_agent=EUA); pg=ctx.new_page(); pg.add_init_script(GATE_JS); pg.goto(URL); pg.wait_for_selector("#brw:not([hidden])")
    ok("edge: new session shows banner again", pg.is_visible("#brwGo"))
    ctx.close()
    # Firefox-like: no showDirectoryPicker
    ctx=b.new_context(service_workers="block", user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:131.0) Gecko/20100101 Firefox/131.0"); pg=ctx.new_page()
    pg.add_init_script(GATE_JS); pg.add_init_script("delete window.showDirectoryPicker; Object.defineProperty(window,'showDirectoryPicker',{value:undefined})"); pg.goto(URL)
    wiz(pg, lang="fr", first="A", last="B"); pg.wait_for_selector("#unsup")
    ok("nofs: banner FR, no continue button", "Firefox" in pg.inner_text("#brw") and pg.query_selector("#brwGo") is None)
    ok("nofs: save flow blocked (unsupported screen, no form)", pg.query_selector("#save") is None and "Chrome" in pg.inner_text("#unsup"))
    ctx.close()
    # ESA / ESC switch
    ctx,pg=page({}, picked=True)
    wiz(pg); pg.wait_for_selector("#fam")
    esc_opts=pg.eval_on_selector_all("#fam option","e=>e.map(x=>x.textContent)")
    ok("ESC shows existing families", "Kerberos" in esc_opts and "ES250 Proline Easy" not in esc_opts)
    ok("ESC targets TechTip param", "TechTip - Documenten" in pg.inner_text("#shareNow") and "projecten\\param" in pg.inner_text("#shareNow"))
    ok("ESC shows submodel", pg.is_visible("#subRow"))
    picks=pg.evaluate("__log").count("picker:techtip")
    pg.click("#line button[data-line=ESA]"); pg.wait_for_selector("#fam")
    ok("switching to ESA keeps the same TechTip folder", "TechTip - Documenten" in pg.inner_text("#shareNow") and "projecten\\param" in pg.inner_text("#shareNow") and pg.evaluate("__log").count("picker:techtip")==picks)
    ok("ESA hides serial and order", pg.query_selector("#ser") is None and pg.query_selector("#ord") is None and pg.query_selector("#numRow") is None)
    esa_opts=pg.eval_on_selector_all("#fam option","e=>e.map(x=>x.value)")
    ok("ESA lists the 6 Proline systems and Tané", esa_opts==["","ES250 Proline Easy","ES250/130 Proline","ES250/180 Proline","ES250/FST Proline","ES400 Proline","ES500 Proline","Tané TH400 Hermetic"])
    pg.select_option("#fam", label="ES250 Proline Easy"); pg.wait_for_selector("#prodImg")
    src1=pg.get_attribute("#prodImg", "src")
    pg.select_option("#fam", label="ES500 Proline")
    ok("same Proline photo on every ESA system", "proline.webp" in src1 and pg.get_attribute("#prodImg", "src")==src1)
    ok("ESA hides ESC submodel", pg.is_hidden("#subRow"))
    ok("ESA still targets TechTip param", "TechTip - Documenten" in pg.inner_text("#shareNow") and "projecten\\param" in pg.inner_text("#shareNow"))
    ok("param folder holds ESA and ESC", "param" in pg.evaluate("Object.keys(__root.c.General.c.Upload.c.projecten.c)"))
    ok("line stored", '"line":"ESA"' in pg.evaluate("localStorage.getItem('esc_state')"))
    pg.select_option("#fam", label="ES250 Proline Easy")
    pg.fill("#dos","D9")
    pg.set_input_files("#file", {"name":"p.dat","mimeType":"application/octet-stream","buffer":b"abc"})
    ok("ESA rejects a non-xml file", ".xml" in pg.inner_text("#err") and pg.inner_text("#fileT").find(".dat") < 0)
    pg.set_input_files("#file", {"name":"p.xml","mimeType":"text/xml","buffer":b"<a/>"})
    pg.click("#save"); pg.wait_for_selector("#rFile")
    saved=pg.inner_text("#rFile")
    ok("ESA saves without serial or order: %s"%saved, "D9" in saved and saved.endswith(".xml") and "Serienummer" not in saved)
    meta=pg.evaluate("""async () => {
      var dir=__root.c.General.c.Upload.c.projecten.c.param.c;
      var k=Object.keys(dir).filter(function(x){return /_esc_info\\.json$/.test(x);})[0];
      var d=dir[k]&&dir[k].data; return d&&d.text?await d.text():String(d||'');
    }""")
    ok("ESA info file omits serial and order", '"serial"' not in meta and '"order"' not in meta and "D9" in meta)
    pg.click("#newD"); pg.wait_for_selector("#fam")
    pg.select_option("#fam", label="Tané TH400 Hermetic"); pg.wait_for_selector("#ser")
    ok("Tané photo", "Tane_TH400.webp" in (pg.get_attribute("#prodImg", "src") or ""))
    ok("Tané serial visible and labelled", pg.is_visible("#ser") and "Serienummer" in pg.inner_text("label[for=ser]"))
    ok("Tané hides order and the file step", pg.query_selector("#ord") is None and pg.query_selector("#file") is None and pg.query_selector("#drop") is None and pg.query_selector("#latest") is None and pg.query_selector("#srcBox") is None)
    pg.fill("#dos", "WO-TEST-TANE"); pg.click("#save")
    ok("Tané save without serial fails", "Serienummer" in pg.inner_text("#err") and pg.query_selector("#rPdf") is None)
    pg.fill("#ser", "SN-TEST-400"); pg.click("#save"); pg.wait_for_selector("#rPdf")
    pdfname = pg.inner_text("#rPdf")
    ok("Tané save without a file shows PDF and meta, no param name", pg.query_selector("#rFile") is None and pdfname.endswith("_info.pdf") and "SN-TEST-400" not in pdfname and pg.query_selector("#iosFileDl") is None)
    tane = pg.evaluate("""async () => {
      var dir=__root.c.General.c.Upload.c.projecten.c.param.c;
      var keys=Object.keys(dir);
      var metaKey=keys.filter(function(k){return k.indexOf("WO-TEST-TANE")>=0 && /_esc_info\\.json$/.test(k);})[0];
      var pdfKey=keys.filter(function(k){return k.indexOf("WO-TEST-TANE")>=0 && /_info\\.pdf$/.test(k);})[0];
      var xml=keys.filter(function(k){return k.indexOf("WO-TEST-TANE")>=0 && /\\.xml$/i.test(k);});
      var meta=metaKey&&dir[metaKey].data&&dir[metaKey].data.text?await dir[metaKey].data.text():"";
      var buf=pdfKey&&dir[pdfKey].data&&dir[pdfKey].data.arrayBuffer?await dir[pdfKey].data.arrayBuffer():new ArrayBuffer(0);
      var bytes=new Uint8Array(buf), bin="";
      for (var i=0;i<bytes.length;i++) bin+=String.fromCharCode(bytes[i]);
      return {meta:meta, b64:btoa(bin), pdfKey:pdfKey||"", xml:xml.length};
    }""")
    import base64
    pdf_txt = ""
    try:
        from pypdf import PdfReader
        from io import BytesIO
        pdf_txt = PdfReader(BytesIO(base64.b64decode(tane["b64"]))).pages[0].extract_text() or ""
    except Exception as ex:
        pdf_txt = "PDFERR " + str(ex)
    tane_ok = '"serial": "SN-TEST-400"' in tane["meta"] and '"order"' not in tane["meta"] and "SN-TEST-400" in pdf_txt and tane["xml"]==0 and "SN-TEST-400" not in tane["pdfKey"] and tane["pdfKey"].endswith("_info.pdf")
    if not tane_ok:
        print("TANE meta", tane["meta"][:600], "pdf", pdf_txt[:400], "key", tane["pdfKey"], "xml", tane["xml"])
    ok("Tané meta and PDF contain the serial, no param file written", tane_ok)
    pg.click("#newD"); pg.wait_for_selector("#fam")
    pg.click("#srchT"); pg.wait_for_selector("#dq")
    pg.fill("#dq", "SN-TEST-400"); pg.wait_for_selector("#dlist button")
    ok("dossier search finds Tané via the info file", "WO-TEST-TANE" in pg.inner_text("#dlist") and "Tané TH400 Hermetic" in pg.inner_text("#dlist"))
    pg.click("#dqx"); pg.select_option("#fam", label="ES400 Proline"); pg.wait_for_selector("#drop")
    ok("Proline still hides serial and requires xml", pg.query_selector("#ser") is None and pg.query_selector("#ord") is None and ".xml" in (pg.get_attribute("#file", "accept") or ""))
    pg.reload(); pg.wait_for_selector("#fam")
    ok("ESA remembered after reload", pg.inner_text("#line button.on")=="ESA" and "TechTip - Documenten" in pg.inner_text("#shareNow") and "projecten\\param" in pg.inner_text("#shareNow"))
    pg.click("#line button[data-line=ESC]"); pg.wait_for_selector("#fam")
    ok("back to ESC families", "Kerberos" in pg.eval_on_selector_all("#fam option","e=>e.map(x=>x.textContent)") and pg.is_visible("#subRow"))
    ok("ESC shows serial and order again", pg.is_visible("#ser") and pg.is_visible("#ord"))
    pg.select_option("#fam", index=1); pg.select_option("#sub", index=1); pg.fill("#dos","D3")
    pg.set_input_files("#file", {"name":"a.xml","mimeType":"text/xml","buffer":b"<a/>"})
    pg.click("#save")
    ok("ESC still requires serial and order", "Serienummer" in pg.inner_text("#err") and "Ordernummer" in pg.inner_text("#err") and pg.query_selector("#rFile") is None)
    ctx.close()
    # Toestaan remembers a source folder (browser still needs one user pick)
    ctx,pg=page({}, picked=True)
    wiz(pg); pg.click("#srcTog"); pg.wait_for_selector("[data-allow=docs]")
    pg.click("[data-allow=docs]")
    ok("Documents pick is a single picker", "picker:src-docs" in pg.evaluate("__log") and "start:documents" in pg.evaluate("__log"))
    ok("empty Documents warns about Pavis", "Pavis" in pg.inner_text("#pickWarn"))
    ok("source shows as allowed", "✓" in pg.inner_text("[data-allow=docs]"))
    ok("no EEPS or OSI-param source button", pg.query_selector("[data-allow=eeps]") is None and pg.query_selector("[data-allow=downloads]") is None)
    kept=pg.evaluate("""async () => {
      await OE.idbSet('sources', [{key:'eeps', handle:{name:'EEPS Files'}, label:'EEPS'}, {key:'downloads', handle:{name:'OSI-param'}, label:'OSI-param'}, {key:'docs', handle:OE.fs.sources.filter(function(s){return s.key==='docs';})[0].handle, label:'Public Documents'}]);
      await OE.fs.loadSources();
      return OE.fs.sources.map(function(s){return s.key;}).join(',');
    }""")
    ok("old EEPS and OSI-param handles are dropped", kept=="docs")
    pg.click("#srcAdd")
    ok("extra folder picker", "picker:src-c" in "".join(pg.evaluate("__log")))
    pg.evaluate("""() => { window.showDirectoryPicker = function(){ var e = new Error('The user selected a folder that contains system files'); e.name = 'SecurityError'; return Promise.reject(e); }; }""")
    pg.click("#srcAdd")
    pg.wait_for_selector("#err")
    ok("blocked system folder asks for a normal subfolder", "Downloads" in pg.inner_text("#err") and "systeem" in pg.inner_text("#err").lower() and "OSI-param" not in pg.inner_text("#err"))
    pg.evaluate("""() => { window.showDirectoryPicker = function(){ var e = new Error('The user aborted a request.'); e.name = 'AbortError'; return Promise.reject(e); }; }""")
    pg.evaluate("() => { document.getElementById('err').innerHTML = ''; }")
    pg.click("#srcAdd")
    ok("plain cancel stays quiet", pg.inner_text("#err").strip()=="")
    ctx.close()
    # iPhone: no Chrome wall, file fallback, hint about Downloads and offline upload
    IOS="Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1"
    ctx=b.new_context(service_workers="block", user_agent=IOS, viewport={"width":390,"height":844}); pg=ctx.new_page(); pg.add_init_script(GATE_JS); pg.goto(URL)
    pg.wait_for_selector("#wiz[data-step=first]")
    ok("ios hides the setup script", pg.query_selector("#setupBat") is None)
    wiz(pg); pg.wait_for_selector("#iosHint")
    ok("ios: wizard skips folders", pg.query_selector("#wiz") is None)
    pg.click("#help"); pg.wait_for_selector("#hlp")
    ok("ios help has no setup banner", pg.query_selector("#setupBat") is None)
    pg.click("#hlpx")
    ok("ios: chrome banner does not block", pg.is_hidden("#brw") and pg.is_visible("#save") and pg.query_selector("#unsup") is None)
    ok("iPhone starts on ESA and ESC stays available", pg.inner_text("#line button.on")=="ESA" and pg.query_selector("#ser") is None and pg.query_selector("#line button[data-line=ESC]"))
    pg.click("#line button[data-line=ESC]"); pg.wait_for_selector("#ser")
    pg.select_option("#fam", label="Kentaur"); pg.select_option("#sub", label="FTS-E01"); pg.fill("#dos", "1|2:3 "); pg.fill("#ser", "S/N:9"); pg.fill("#ord", "O:7")
    pg.set_input_files("#file", {"name":"phone.xml","mimeType":"text/xml","buffer":b"<a/>"})
    ok("iPhone form keeps typed dossier, serial and order", pg.input_value("#dos")=="1|2:3 " and pg.input_value("#ser")=="S/N:9" and pg.input_value("#ord")=="O:7" and "1_2_3" in pg.inner_text("#dosN"))
    pg.click("#save"); pg.wait_for_selector("#iosFileDl")
    ios_name=pg.get_attribute("#iosFileDl", "download")
    ok("iPhone download name is windows-safe", "Kentaur_FTS-E01_1_2_3" in ios_name and ios_name.endswith(".xml") and ":" not in ios_name and "|" not in ios_name and not ios_name.endswith(" "))
    pg.click("#newD"); pg.wait_for_selector("#dos")
    ok("iPhone Nieuw toestel returns to ESA", pg.inner_text("#line button.on")=="ESA" and pg.query_selector("#ser") is None and pg.query_selector("#line button[data-line=ESC]"))
    ok("ios: Bestand kiezen", "Bestand kiezen" in pg.inner_text("#latest"))
    hint=pg.inner_text("#iosHint")
    ok("ios hint: manual Downloads + offline upload", "Downloads" in hint and "192.168.10.4" in hint and "TechTip" in hint and "projecten\\param" in hint)
    ok("ios: no desktop source list", pg.query_selector("#srcBox") is None)
    pg.click("#line button[data-line=ESA]")
    ok("ios hint stays on TechTip after ESA", "TechTip" in pg.inner_text("#iosHint") and "projecten\\param" in pg.inner_text("#iosHint"))
    ok("ios ESA hides serial and order", pg.query_selector("#ser") is None and pg.query_selector("#ord") is None)
    pg.select_option("#fam", label="ES400 Proline"); pg.fill("#dos","D2")
    ok("ios ESA file input accepts only xml", pg.get_attribute("#file", "accept")==".xml")
    pg.set_input_files("#file", {"name":"from-phone.eep","mimeType":"application/octet-stream","buffer":b"abc"})
    ok("ios ESA rejects eep", ".xml" in pg.inner_text("#err"))
    pg.set_input_files("#file", {"name":"from-phone.xml","mimeType":"text/xml","buffer":b"<a/>"})
    pg.click("#save"); pg.wait_for_selector("#iosFileDl")
    ok("ios save offers renamed download", pg.get_attribute("#iosFileDl","download").endswith(".xml") and "D2" in pg.get_attribute("#iosFileDl","download"))
    pg.click("#newD"); pg.wait_for_selector("#fam")
    pg.select_option("#fam", label="Tané TH400 Hermetic"); pg.wait_for_selector("#ser")
    ok("ios Tané hides order and the file step", pg.query_selector("#ord") is None and pg.query_selector("#file") is None and pg.query_selector("#latest") is None and pg.query_selector("#srcBox") is None)
    pg.fill("#dos", "WO-TEST-TANE-IOS"); pg.fill("#ser", "SN-TEST-IOS"); pg.click("#save"); pg.wait_for_selector("#iosPdfDl")
    ios_pdf = pg.get_attribute("#iosPdfDl", "download") or ""
    ok("ios Tané downloads the PDF only", pg.query_selector("#iosFileDl") is None and pg.query_selector("#rFile") is None and ios_pdf.endswith("_info.pdf") and "SN-TEST-IOS" not in ios_pdf)
    ctx.close()
    # saved name+language from before the wizard exists: skip it
    ctx=b.new_context(service_workers="block"); pg=ctx.new_page()
    pg.add_init_script("localStorage.setItem('esc_state', JSON.stringify({lang:'nl',tech:{first:'Jan',last:'P'},line:'ESC',screen:'form'}));")
    pg.add_init_script("sessionStorage.setItem('mockcfg','{}');sessionStorage.setItem('perm','granted');")
    pg.add_init_script(path="/workspace/esctest/mock.js")
    pg.goto(URL); pg.wait_for_selector("#pick")
    ok("existing user skips the wizard", pg.query_selector("#wiz") is None and "TechTip - Documenten" in pg.inner_text("#pick"))
    ctx.close()
    ctx,pg=page({})
    wiz(pg, until="share")
    pg.evaluate("sessionStorage.setItem('badShare','1')")
    pg.click("#pick"); pg.wait_for_selector("#pickWarn")
    ok("wrong share name warns and stays", "NotAShare" in pg.inner_text("#pickWarn") and "TechTip - Documenten" in pg.inner_text("#pickWarn") and "TechTip - Documents" in pg.inner_text("#pickWarn") and pg.get_attribute("#wiz","data-step")=="share")
    pg.click("#pick"); pg.wait_for_selector("#wiz[data-step=docs]")
    ok("picking the real TechTip library continues", pg.query_selector("#pickWarn") is None)
    ctx.close()
    # Each accepted folder level resolves to the same param directory. A random name creates nothing.
    ctx,pg=page({})
    wiz(pg, until="share")
    pg.evaluate("sessionStorage.setItem('pickAs','random')")
    pg.click("#pick"); pg.wait_for_selector("#pickWarn")
    ok("random folder creates nothing and is not stored", "Willekeurig" in pg.inner_text("#pickWarn") and pg.get_attribute("#wiz","data-step")=="share" and pg.evaluate("Object.keys(__root.c).length")==0 and pg.evaluate("Object.keys(__lastPick.c).length")==0 and pg.evaluate("__log.filter(x=>String(x).indexOf('mkdir ')===0).length")==0 and pg.evaluate("sessionStorage.getItem('dirPicked')") is None)
    pg.click("#pick"); pg.wait_for_selector("#wiz[data-step=docs]")
    made=pg.evaluate("""() => {
      var g=__root.c.General, u=g&&g.c.Upload, pr=u&&u.c.projecten, p=pr&&pr.c.param;
      return { ok: !!(p && OE.fs.root===p && !p.c.General && !p.c.param), mk: __log.filter(x=>String(x).indexOf('mkdir ')===0).join("|") };
    }""")
    ok("library pick creates General Upload projecten param once", made["ok"] and made["mk"]=="mkdir General|mkdir Upload|mkdir projecten|mkdir param")
    def pick_level(name):
        pg.click("#wizBack"); pg.wait_for_selector("#wiz[data-step=share]")
        pg.evaluate("sessionStorage.setItem('pickAs', %s)" % json.dumps(name))
        before=pg.evaluate("__log.filter(x=>String(x).indexOf('mkdir ')===0).length")
        pg.click("#pick"); pg.wait_for_selector("#wiz[data-step=docs]")
        info=pg.evaluate("""() => {
          var p=__root.c.General.c.Upload.c.projecten.c.param;
          return { same: OE.fs.root===p, nested: !!(p.c.General||p.c.Upload||p.c.projecten||p.c.param), mk: __log.filter(x=>String(x).indexOf('mkdir ')===0).length };
        }""")
        return before, info
    for level in ("General", "Upload", "projecten", "param"):
        before, info = pick_level(level)
        ok("pick %s reuses param and creates nothing"%level, info["same"] and not info["nested"] and info["mk"]==before)
    kept=pg.evaluate("""async () => {
      var p=__root.c.General.c.Upload.c.projecten.c.param;
      var before=__log.filter(x=>String(x).indexOf('mkdir ')===0).length;
      await OE.idbSet('dirs', { TechTip: p });
      var st=await OE.fs.bindLine();
      return { st: st, same: OE.fs.root===p, quiet: __log.filter(x=>String(x).indexOf('mkdir ')===0).length===before };
    }""")
    ok("reload accepts a stored param handle", kept["st"]=="granted" and kept["same"] and kept["quiet"])
    doubled=pg.evaluate("""() => {
      OE.S.winBase='C:\\\\Users\\\\testuser\\\\dormakaba Group\\\\TechTip - Documenten\\\\General\\\\Upload\\\\projecten\\\\param';
      var once=OE.fs.winFolder();
      OE.S.winBase='C:\\\\Users\\\\testuser\\\\dormakaba Group\\\\TechTip - Documenten';
      return { once: once, full: OE.fs.winFolder() };
    }""")
    ok("winFolder does not append the param path twice", doubled["once"]==doubled["full"]=="C:\\Users\\testuser\\dormakaba Group\\TechTip - Documenten\\General\\Upload\\projecten\\param")
    ctx.close()
    ctx,pg=page({})
    wiz(pg, until="share")
    pg.evaluate("sessionStorage.setItem('pickAs','PARAM')")
    pg.click("#pick"); pg.wait_for_selector("#wiz[data-step=docs]")
    ok("PARAM is used as the param folder and nothing is created inside it", pg.evaluate("""() => {
      var leaf=__root.c.General.c.Upload.c.projecten.c.PARAM;
      return !!(leaf && OE.fs.root===leaf && leaf.name==='PARAM' && Object.keys(leaf.c).length===0 && __log.filter(x=>String(x).indexOf('mkdir ')===0).length===0);
    }"""))
    ctx.close()
    # Naar TechTip: share the dossier files, or download them and open Outlook
    ctx,pg=page({}, picked=True)
    ctx.grant_permissions(["clipboard-read","clipboard-write"])
    wiz(pg); pg.wait_for_selector("#fam")
    pg.select_option("#fam", label="Kentaur"); pg.select_option("#sub", index=1)
    pg.fill("#dos","WO-TEST-MAIL"); pg.fill("#ser","SN-TEST"); pg.fill("#ord","ORD-TEST")
    pg.set_input_files("#file", {"name":"p.xml","mimeType":"text/xml","buffer":b"<p/>"})
    pg.click("#save"); pg.wait_for_selector("#toTechTip")
    ok("Naar TechTip is on the result screen", pg.is_visible("#toTechTip") and pg.inner_text("#toTechTip")=="Naar TechTip")
    pg.evaluate("""() => {
      window.__shared = null; window.__opened = []; window.__dl = [];
      var orig = HTMLAnchorElement.prototype.click;
      HTMLAnchorElement.prototype.click = function () { if (this.download) window.__dl.push(this.download); return orig.apply(this, arguments); };
      navigator.canShare = function (d) { return !!(d && d.files && d.files.length); };
      navigator.share = function (d) { window.__shared = { title: d.title, text: d.text || "", names: (d.files||[]).map(function (f) { return f.name; }) }; return Promise.resolve(); };
      window.open = function (u) { window.__opened.push(String(u)); return {}; };
    }""")
    pg.click("#toTechTip"); pg.wait_for_selector("#techTipHint")
    mail=pg.evaluate("window.__shared")
    up=pg.evaluate("() => OE.CFG.TECHTIP_UPLOAD")
    ok("share sends every dossier file with subject PARAM-UPLOAD", mail["title"]=="PARAM-UPLOAD" and "PARAM-UPLOAD" in mail["text"] and any(n.endswith(".xml") and "WO-TEST-MAIL" in n for n in mail["names"]) and any(n.endswith("_info.pdf") and "WO-TEST-MAIL" in n for n in mail["names"]) and any(n.endswith("_esc_info.json") and "WO-TEST-MAIL" in n for n in mail["names"]) and len(mail["names"])==3)
    ok("share copies the Outlook address and shows the hint", pg.evaluate("navigator.clipboard.readText()")==up["to"] and up["to"] in pg.inner_text("#techTipHint") and "PARAM-UPLOAD" in pg.inner_text("#techTipHint") and "Outlook" in pg.inner_text("#techTipHint") and pg.evaluate("window.__opened.length")==0)
    pg.evaluate("""() => {
      window.__opened = []; window.__dl = [];
      navigator.canShare = function () { return false; };
    }""")
    pg.click("#toTechTip")
    opened=pg.evaluate("window.__opened")
    dl=pg.evaluate("window.__dl")
    ok("PC without share downloads the files and opens Outlook on the web", len(opened)==1 and opened[0].startswith("https://outlook.office.com/mail/deeplink/compose?") and "subject=PARAM-UPLOAD" in opened[0] and "mailto:" not in opened[0] and any(n.endswith("_esc_info.json") for n in dl) and any(n.endswith("_info.pdf") for n in dl) and any(n.endswith(".xml") for n in dl) and "gedownload" in pg.inner_text("#techTipHint"))
    pg.evaluate("""() => {
      window.__opened = []; window.__dl = [];
      navigator.canShare = function () { return true; };
      navigator.share = function () { return Promise.reject(Object.assign(new Error("no"), { name: "NotAllowedError" })); };
    }""")
    pg.click("#toTechTip"); pg.wait_for_function("() => window.__opened.length>0")
    ok("a failed share falls back to Outlook", pg.evaluate("window.__opened")[0].startswith("https://outlook.office.com/mail/deeplink/compose?"))
    pg.evaluate("""() => {
      window.__opened = []; window.__dl = [];
      navigator.share = function () { return Promise.reject(Object.assign(new Error("abort"), { name: "AbortError" })); };
    }""")
    pg.click("#toTechTip"); pg.wait_for_timeout(300)
    ok("cancelling the share sheet does not download or open Outlook", pg.evaluate("window.__opened.length")==0 and pg.evaluate("window.__dl.length")==0)
    ctx.close()
    IOS="Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1"
    ctx=b.new_context(service_workers="block", user_agent=IOS, viewport={"width":390,"height":844}); pg=ctx.new_page()
    pg.add_init_script("sessionStorage.setItem('mockcfg','{}');sessionStorage.setItem('perm','granted');sessionStorage.setItem('dirPicked','1');")
    pg.add_init_script(path="/workspace/esctest/mock.js"); pg.goto(URL)
    ctx.grant_permissions(["clipboard-read","clipboard-write"])
    wiz(pg); pg.click("#line button[data-line=ESC]"); pg.wait_for_selector("#ser")
    pg.select_option("#fam", label="Kentaur"); pg.select_option("#sub", index=1)
    pg.fill("#dos","WO-TEST-MAIL"); pg.fill("#ser","SN-TEST"); pg.fill("#ord","ORD-TEST")
    pg.set_input_files("#file", {"name":"p.xml","mimeType":"text/xml","buffer":b"<p/>"})
    pg.click("#save"); pg.wait_for_selector("#toTechTip")
    ios_mail=pg.evaluate("""async () => {
      var files=OE.mem.mailFiles||[];
      var json=files.filter(function (f) { return /_esc_info\\.json$/.test(f.name); })[0];
      var meta=json?JSON.parse(await json.text()):null;
      return { names: files.map(function (f) { return f.name; }), meta: meta };
    }""")
    ok("iOS Naar TechTip includes the info json like the PC save", any(n.endswith("_esc_info.json") and "WO-TEST-MAIL" in n for n in ios_mail["names"]) and any(n.endswith("_info.pdf") for n in ios_mail["names"]) and any(n.endswith(".xml") for n in ios_mail["names"]) and ios_mail["meta"]["app"]=="Paramtool" and ios_mail["meta"]["dossier"]=="WO-TEST-MAIL" and ios_mail["meta"]["serial"]=="SN-TEST" and ios_mail["meta"]["pdf"].endswith("_info.pdf"))
    pg.evaluate("""() => {
      window.__opened = []; window.__dl = [];
      var orig = HTMLAnchorElement.prototype.click;
      HTMLAnchorElement.prototype.click = function () { if (this.download) window.__dl.push(this.download); return orig.apply(this, arguments); };
      navigator.canShare = function () { return false; };
      window.open = function (u) { window.__opened.push(String(u)); return {}; };
    }""")
    pg.click("#toTechTip")
    ios_url=pg.evaluate("window.__opened")
    ok("iOS without share opens the Outlook app", len(ios_url)==1 and ios_url[0].startswith("ms-outlook://compose?") and "subject=PARAM-UPLOAD" in ios_url[0] and "joachim.lust%40dormakaba.com" in ios_url[0] and pg.evaluate("window.__dl.length")==3)
    ctx.close()
    # manual file picker: start folder and Chrome id follow the selected device group
    ctx,pg=page({"escShare":[["dev.eep",1]],"sources":{"pavis96":[["old.xml",50]]}}, picked=True)
    wiz(pg); pg.wait_for_selector("#latest")
    pg.click("#latest"); pg.wait_for_selector("#latestOther")
    pg.click("#latestOther")
    ok("no device yet: picker id file-esc in param", "fileId:file-esc" in pg.evaluate("__log") and "fileStart:param" in pg.evaluate("__log") and "fileAccept:.prd,.xml,.dat,.mot" in pg.evaluate("__log"))
    pg.select_option("#fam", label="Kerberos"); pg.select_option("#sub", index=1)
    ok("Kerberos file input accepts kmc and eep", pg.get_attribute("#file", "accept")==".kmc,.eep")
    chain=pg.evaluate("""() => OE.fs.fileTarget(OE.mem.form).starts.map(s => typeof s==='string' ? s : (s.name||''))""")
    ok("Kerberos start order is ESC_Share then Pavis", chain[0]=="ESC_Share" and "Projects" in chain)
    pg.click("#latest"); pg.wait_for_selector("#latestOther"); pg.click("#latestOther")
    ok("Kerberos picker id is file-kerberos and starts in ESC_Share", "fileId:file-kerberos" in pg.evaluate("__log") and "fileStart:ESC_Share" in pg.evaluate("__log") and "fileAccept:.kmc,.eep" in pg.evaluate("__log"))
    pg.click("#latest"); pg.wait_for_selector("#latestUse"); pg.click("#latestUse")
    pg.select_option("#fam", label="PGB"); pg.select_option("#sub", index=1)
    pg.click("#latest"); pg.wait_for_selector("#latestOther"); pg.click("#latestOther")
    starts=[x for x in pg.evaluate("__log") if str(x).startswith("fileStart:")]
    ok("other ESC family uses the last ESC source", "fileId:file-esc" in pg.evaluate("__log") and starts[-1]=="fileStart:ESC_Share")
    pg.click("#line button[data-line=ESA]"); pg.wait_for_selector("#fam")
    pg.select_option("#fam", label="ES400 Proline")
    pg.click("#latest"); pg.wait_for_selector("#latestOther"); pg.click("#latestOther")
    ok("Proline picker starts in downloads", "fileId:file-proline" in pg.evaluate("__log") and "fileStart:downloads" in pg.evaluate("__log"))
    ctx.close()
    ctx,pg=page({}, picked=True)
    wiz(pg); pg.click("#line button[data-line=ESA]"); pg.wait_for_selector("#fam")
    pg.select_option("#fam", label="ES500 Proline")
    pg.click("#latest"); pg.wait_for_selector("#latestNone")
    ok("Proline file picker starts in Downloads even without OSI-param", pg.evaluate("OE.fs.fileTarget(OE.mem.form).starts[0]")=="downloads")
    ctx.close()
    ctx,pg=page({"sources":{"pavis3":[["a.xml",2]],"pavis96":[["b.xml",1]]}}, picked=True)
    wiz(pg); pg.wait_for_selector("#fam")
    pg.select_option("#fam", label="Orthos"); pg.select_option("#sub", label="PIL-S01")
    pg.click("#latest"); pg.wait_for_selector("#latestOther"); pg.click("#latestOther")
    ok("PIL prefers Pavis3 projects over Pavis96NG", "fileId:file-pavis" in pg.evaluate("__log") and "fileStart:Pavis3/projects" in pg.evaluate("__log"))
    ctx.close()
    ctx,pg=page({"escShare":[["sub/New.KMC",1],["skip.mot",0],["node_modules/secret.kmc",0]],"sources":{"pavis3":[["old.eep",10],["no.xml",0]]}}, picked=True)
    wiz(pg); pg.wait_for_selector("#fam")
    pg.select_option("#fam", label="Kerberos"); pg.select_option("#sub", label="TPB-E01")
    pg.click("#latest"); pg.wait_for_selector("#latestList")
    shown=pg.inner_text("#latestList")
    ok("Kerberos newest is KMC from ESC_Share: %s"%shown.replace("\n"," "), "New.KMC" in shown and "ESC_Share" in shown and "skip.mot" not in shown and "no.xml" not in shown and "secret.kmc" not in shown and "old.eep" not in shown)
    pg.fill("#dos","K1"); pg.fill("#ser","S"); pg.fill("#ord","O")
    pg.set_input_files("#file", {"name":"bad.xml","mimeType":"text/xml","buffer":b"<a/>"})
    ok("Kerberos rejects xml", ".kmc" in pg.inner_text("#err") and ".eep" in pg.inner_text("#err"))
    pg.set_input_files("#file", {"name":"ok.kmc","mimeType":"application/octet-stream","buffer":b"abc"})
    pg.click("#save"); pg.wait_for_selector("#rFile")
    ok("Kerberos saves a kmc file", pg.inner_text("#rFile").endswith(".kmc") and "K1" in pg.inner_text("#rFile"))
    ctx.close()
    ctx,pg=page({"escShare":[["c.xml",8]],"sources":{"pavis96":[["a.KMC",0],["b.eep",1]],"pavis3":[["d.mot",2]]}}, picked=True)
    wiz(pg); pg.wait_for_selector("#fam")
    pg.select_option("#fam", label="Orthos"); pg.select_option("#sub", label="PIL-S01")
    pg.click("#latest"); pg.wait_for_selector("#latestList")
    shown=pg.inner_text("#latestList")
    ok("other ESC uses mot/xml and skips kmc/eep: %s"%shown.replace("\n"," "), "d.mot" in shown and "a.KMC" not in shown and "b.eep" not in shown)
    pg.fill("#dos","O1"); pg.fill("#ser","S"); pg.fill("#ord","O")
    pg.set_input_files("#file", {"name":"no.eep","mimeType":"application/octet-stream","buffer":b"abc"})
    ok("other ESC rejects eep", ".prd" in pg.inner_text("#err") and ".eep" not in pg.inner_text("#err").split("alleen")[-1])
    ctx.close()
    ctx,pg=page({"escShare":[["x.eep",0]],"sources":{"pavis3":[["new.dat",0],["old.xml",4]]}}, picked=True)
    wiz(pg); pg.wait_for_selector("#fam")
    ok("desktop stays on ESC after the wizard", pg.inner_text("#line button.on")=="ESC" and pg.is_visible("#ser"))
    pg.click("#line button[data-line=ESA]"); pg.wait_for_selector("#fam")
    pg.select_option("#fam", label="ES250 Proline Easy")
    pg.click("#latest"); pg.wait_for_selector("#latestList")
    shown=pg.inner_text("#latestList")
    ok("Proline newest is xml only: %s"%shown.replace("\n"," "), "old.xml" in shown and "new.dat" not in shown and "x.eep" not in shown)
    ok("Proline picker accept is xml", pg.get_attribute("#file","accept")==".xml")
    ok("desktop hides the ServiceMax screenshot button", pg.query_selector("#smxBtn") is None)
    ok("desktop hides photo and open dossiers", pg.query_selector("#plateBtn") is None and pg.query_selector("#openBox") is None and pg.query_selector("#openSave") is None and "Open dossiers" not in pg.inner_text("#card"))
    ok("footer shows the version", pg.inner_text("#ver")=="v2026.12.04-3")
    ctx.close()
    ctx,pg=page({}, picked=True)
    wiz(pg); pg.wait_for_selector("#dos")
    pg.fill("#dos", "IP-00767007|KENTAUR FTS-E02")
    ok("typed dossier stays visible and the filename is safe", pg.input_value("#dos")=="IP-00767007|KENTAUR FTS-E02" and "IP-00767007_KENTAUR_FTS-E02" in pg.inner_text("#dosN") and "|" not in pg.inner_text("#dosN"))
    ctx.close()
    # manual fields that enter a file name: form keeps the typed text, the name uses underscores
    ctx,pg=page({}, picked=True)
    wiz(pg); pg.wait_for_selector("#dos")
    raw_dos='1|2\\3:4*5?6"7<8>9.'
    pg.select_option("#fam", value="__other__"); pg.fill("#famO", "A/B:C")
    pg.select_option("#sub", value="__other__"); pg.fill("#subO", "X*Y?Z")
    pg.fill("#dos", raw_dos); pg.fill("#ser", "S/N:9"); pg.fill("#ord", "O:7")
    pg.set_input_files("#file", {"name":"ok.xml","mimeType":"text/xml","buffer":b"<a/>"})
    hint=pg.inner_text("#dosN"); path=pg.inner_text("#pathP")
    ok("manual name fields stay typed in the form", pg.input_value("#famO")=="A/B:C" and pg.input_value("#subO")=="X*Y?Z" and pg.input_value("#dos")==raw_dos and pg.input_value("#ser")=="S/N:9" and pg.input_value("#ord")=="O:7")
    ok("dossier hint and path use underscores", "1_2_3_4_5_6_7_8_9" in hint and "|" not in hint and "A_B_C" in path and "X_Y_Z" in path and "S/N" not in path and ".xml" in path)
    pg.click("#save"); pg.wait_for_selector("#rFile")
    saved=pg.inner_text("#rFile"); pdf=pg.inner_text("#rPdf")
    def clean_name(n):
        return not any(c in n for c in '\\/:*?"<>|') and not n.endswith(".") and not n.endswith(" ")
    ok("saved parameter name is windows-safe: %s"%saved, clean_name(saved) and "A_B_C_X_Y_Z_1_2_3_4_5_6_7_8_9" in saved and saved.endswith(".xml") and "S/N" not in saved and "O:7" not in saved)
    ok("pdf name is windows-safe", clean_name(pdf) and pdf.endswith("_info.pdf") and "A_B_C" in pdf)
    ctx.close()
    ctx,pg=page({}, picked=True)
    wiz(pg); pg.wait_for_selector("#fam")
    pg.click("#line button[data-line=ESA]"); pg.wait_for_selector("#fam")
    pg.select_option("#fam", label="ES250/130 Proline"); pg.fill("#dos", "D4.")
    pg.set_input_files("#file", {"name":"p.xml","mimeType":"text/xml","buffer":b"<a/>"})
    ok("typed trailing dot stays in the dossier field", pg.input_value("#dos")=="D4.")
    pg.click("#save"); pg.wait_for_selector("#rFile")
    saved=pg.inner_text("#rFile")
    ok("ESA slash in the system name becomes an underscore: %s"%saved, "ES250_130_Proline" in saved and "/" not in saved and saved.endswith(".xml") and "D4." not in saved)
    ctx.close()
    # clickable Windows paths: folder and each saved file, toast, then the user-name setting
    ctx,pg=page({}, picked=True)
    ctx.grant_permissions(["clipboard-read","clipboard-write"])
    wiz(pg); pg.wait_for_selector("#fam")
    pg.select_option("#fam", label="Kentaur"); pg.select_option("#sub", index=1)
    pg.fill("#dos","WO-TEST-PATH"); pg.fill("#ser","SN-TEST"); pg.fill("#ord","ORD-TEST")
    pg.set_input_files("#file", {"name":"p.xml","mimeType":"text/xml","buffer":b"<a/>"})
    pg.wait_for_selector("#pathFile")
    folder0=pg.get_attribute("#pathFolder","data-copy")
    file0=pg.get_attribute("#pathFile","data-copy")
    ok("form folder path uses %USERPROFILE% until the setting is filled", folder0=="%USERPROFILE%\\dormakaba Group\\TechTip - Documenten\\General\\Upload\\projecten\\param")
    ok("form file path is that folder plus the filename", file0.startswith(folder0+"\\") and file0.endswith(".xml") and "WO-TEST-PATH" in file0)
    ok("hint asks to set the Windows folder or run the setup script", "TechTip-setupscript" in pg.inner_text("#winHint"))
    pg.click("#pathFolder"); pg.wait_for_selector("#toast")
    ok("folder click copies the folder and shows the toast", pg.inner_text("#toast")=="Gekopieerd ✓" and pg.evaluate("navigator.clipboard.readText()")==folder0)
    pg.click("#pathFile")
    ok("file click copies the full file path", pg.evaluate("navigator.clipboard.readText()")==file0)
    pg.click("#save"); pg.wait_for_selector("#rFile")
    fname=pg.inner_text("#rFile"); pdf=pg.inner_text("#rPdf"); meta=pg.inner_text("#rMeta")
    res_folder=pg.get_attribute("#rFolder","data-copy")
    pg.click("#rFolder")
    ok("result folder copies the param folder", pg.evaluate("navigator.clipboard.readText()")==res_folder and res_folder==folder0)
    pg.click("#rFile")
    ok("result param file copies folder plus name", pg.evaluate("navigator.clipboard.readText()")==res_folder+"\\"+fname and "\\" not in fname)
    pg.click("#rPdf")
    ok("result pdf copies folder plus name", pg.evaluate("navigator.clipboard.readText()")==res_folder+"\\"+pdf and pdf.endswith("_info.pdf"))
    pg.click("#rMeta")
    ok("result info file copies folder plus name", pg.evaluate("navigator.clipboard.readText()")==res_folder+"\\"+meta and meta.endswith("_esc_info.json") and "WO-TEST-PATH" in meta)
    pg.click("#set"); pg.wait_for_selector("#winBase")
    pg.fill("#winBase","testuser")
    ok("setting previews the absolute base", pg.inner_text("#winPrev")=="C:\\Users\\testuser\\dormakaba Group\\TechTip - Documenten\\General\\Upload\\projecten\\param")
    pg.click("#bk"); pg.wait_for_selector("#save")
    pg.click("#save"); pg.wait_for_selector("#rFolder")
    folder1=pg.get_attribute("#rFolder","data-copy")
    ok("saved user name builds C:\\Users\\testuser\\…", folder1=="C:\\Users\\testuser\\dormakaba Group\\TechTip - Documenten\\General\\Upload\\projecten\\param" and pg.query_selector("#winHint") is None)
    pg.click("#rFolder")
    ok("copy uses the setting", pg.evaluate("navigator.clipboard.readText()")==folder1)
    pg.click("#seg button[data-l=fr]"); pg.wait_for_selector("#rPdf")
    pg.click("#rPdf")
    pg.wait_for_function("() => { var t=document.querySelector('#toast'); return t && t.textContent.indexOf('Copié')>=0; }")
    ok("French toast", pg.inner_text("#toast")=="Copié ✓" and pg.evaluate("navigator.clipboard.readText()")==folder1+"\\"+pg.inner_text("#rPdf"))
    ctx.close()
    # TechTip setup: ?setup= base64url JSON, shared localStorage, path + preselect
    SETUP="eyJ2IjoxLCJ3aW5Vc2VyIjoidGVzdHVzZXIiLCJwcm9maWxlIjoiQzpcXFVzZXJzXFx0ZXN0dXNlciIsInRlY2h0aXBQYXRoIjoiQzpcXFVzZXJzXFx0ZXN0dXNlclxcZG9ybWFrYWJhIEdyb3VwXFxUZWNoVGlwIC0gRG9jdW1lbnRlbiIsInBjIjoiQkVMLUxULVRFU1QiLCJ3aW5MYW5nIjoibmwtQkUiLCJsYW5nIjoibmwiLCJ0ZWNoVHlwZSI6IkVTQSIsIm5hbWUiOiJUZXN0IFVzZXIiLCJlbWFpbCI6InRlc3QudXNlckBleGFtcGxlLmNvbSIsInNldHVwRGF0ZSI6IjIwMjYtMTEtMjkiLCJzY3JpcHRWZXJzaW9uIjoiMS4wIn0"
    SETUP_FR="eyJ2IjoxLCJ3aW5Vc2VyIjoidGVzdHVzZXIiLCJwcm9maWxlIjoiQzpcXFVzZXJzXFx0ZXN0dXNlciIsInRlY2h0aXBQYXRoIjoiQzpcXFVzZXJzXFx0ZXN0dXNlclxcZG9ybWFrYWJhIEdyb3VwXFxUZWNoVGlwIC0gRG9jdW1lbnRlbiIsInBjIjoiQkVMLUxULVRFU1QiLCJ3aW5MYW5nIjoibmwtQkUiLCJsYW5nIjoiZnIiLCJ0ZWNoVHlwZSI6IkVTQSIsIm5hbWUiOiJUZXN0IFVzZXIiLCJlbWFpbCI6InRlc3QudXNlckBleGFtcGxlLmNvbSIsInNldHVwRGF0ZSI6IjIwMjYtMTEtMjkiLCJzY3JpcHRWZXJzaW9uIjoiMS4wIn0"
    ctx,pg=page({})
    pg.goto(URL+"?setup=aaaa")
    pg.wait_for_selector("#wiz")
    ok("invalid setup is ignored", pg.evaluate("localStorage.getItem('sealink68.techSetup')") is None and "setup" in pg.evaluate("location.search"))
    pg.goto(URL+"?setup="+base64.urlsafe_b64encode(b'{"v":2,"name":"Nope"}').decode().rstrip("="))
    pg.wait_for_selector("#wiz")
    ok("setup with the wrong version is ignored", pg.evaluate("localStorage.getItem('sealink68.techSetup')") is None)
    ctx.close()
    ctx,pg=page({}, picked=True)
    ctx.grant_permissions(["clipboard-read","clipboard-write"])
    pg.goto(URL+"?setup="+SETUP)
    pg.wait_for_selector("#roleEsa")
    stored=json.loads(pg.evaluate("localStorage.getItem('sealink68.techSetup')"))
    ok("valid setup is stored and the URL is cleaned", stored["v"]==1 and stored["techtipPath"]=="C:\\Users\\testuser\\dormakaba Group\\TechTip - Documenten" and stored["email"]=="test.user@example.com" and stored.get("updated") and "setup" not in pg.evaluate("location.search"))
    ok("techType preselects ESA and the user can change it", pg.get_attribute("#wiz","data-step")=="role" and pg.get_attribute("#roleEsa","aria-pressed")=="true" and pg.evaluate("OE.S.line")=="ESA")
    pg.click("#roleEsc"); pg.wait_for_selector("#wiz[data-step=lang]")
    ok("choosing ESC overrides the preselect", pg.evaluate("OE.S.line")=="ESC")
    pg.click("#card button[data-l=nl]"); pg.wait_for_selector("#wiz[data-step=share]")
    if pg.query_selector("#wizNext"): pg.click("#wizNext")
    else: pg.click("#pick")
    pg.wait_for_selector("#wiz[data-step=docs]"); pg.click("#wizDone"); pg.wait_for_selector("#fam")
    pg.select_option("#fam", label="Kentaur"); pg.select_option("#sub", index=1)
    pg.fill("#dos","WO-TEST-SETUP"); pg.fill("#ser","SN-TEST"); pg.fill("#ord","ORD-TEST")
    pg.set_input_files("#file", {"name":"p.xml","mimeType":"text/xml","buffer":b"<a/>"})
    pg.wait_for_selector("#pathFolder")
    tech_base="C:\\Users\\testuser\\dormakaba Group\\TechTip - Documenten\\General\\Upload\\projecten\\param"
    ok("copy uses techtipPath from the setup", pg.get_attribute("#pathFolder","data-copy")==tech_base)
    pg.click("#pathFolder"); pg.wait_for_selector("#toast")
    ok("click copies the setup path", pg.evaluate("navigator.clipboard.readText()")==tech_base)
    pg.click("#set"); pg.wait_for_selector("#techEmail")
    ok("settings show the stored tech data", pg.inner_text("#techName")=="Test User" and pg.inner_text("#techEmail")=="test.user@example.com" and pg.inner_text("#techPc")=="BEL-LT-TEST" and pg.inner_text("#techType")=="ESA" and pg.inner_text("#techDate")=="2026-11-29" and "TechTip - Documenten" in pg.inner_text("#techPath"))
    pg.fill("#winBase", "C:\\Override\\TechTip - Documenten")
    ok("manual Windows path overrides the setup", pg.inner_text("#winPrev").startswith("C:\\Override\\TechTip - Documenten\\"))
    pg.click("#bk"); pg.wait_for_selector("#pathFolder")
    ok("the form copies the manual override", pg.get_attribute("#pathFolder","data-copy").startswith("C:\\Override\\TechTip - Documenten\\General\\Upload\\projecten\\param"))
    pg.click("#set"); pg.click("#techClear"); pg.wait_for_selector("#techData")
    ok("Wissen removes only the tech setup", pg.evaluate("localStorage.getItem('sealink68.techSetup')") is None and "Geen TechTip-setup" in pg.inner_text("#techData") and pg.input_value("#winBase")=="C:\\Override\\TechTip - Documenten")
    ctx.close()
    ctx=b.new_context(service_workers="block"); pg=ctx.new_page()
    pg.add_init_script(GATE_JS)
    pg.goto("http://127.0.0.1:8765/light/index.html?setup="+SETUP_FR)
    pg.wait_for_selector("#light")
    light=json.loads(pg.evaluate("localStorage.getItem('sealink68.techSetup')"))
    ok("param_light stores the setup, cleans the URL and uses lang", light["techtipPath"].endswith("TechTip - Documenten") and "setup" not in pg.evaluate("location.search") and "Bureau" in pg.inner_text("#office") and pg.inner_text("#ver")=="v2026.12.04-3")
    ctx.close()
    IOS="Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1"
    ctx=b.new_context(service_workers="block", user_agent=IOS, viewport={"width":390,"height":844}); pg=ctx.new_page()
    pg.add_init_script("sessionStorage.setItem('mockcfg','{}');sessionStorage.setItem('perm','granted');sessionStorage.setItem('dirPicked','1');")
    pg.add_init_script(path="/workspace/esctest/mock.js"); pg.goto(URL)
    wiz(pg); pg.wait_for_selector("#smxBtn")
    ok("iPhone shows Screenshot ServiceMax on ESA", "Screenshot ServiceMax inlezen" in pg.inner_text("#smxBtn") and pg.get_attribute("#smxFile","accept")=="image/*" and pg.inner_text("#line button.on")=="ESA")
    pg.click("#line button[data-line=ESC]"); pg.wait_for_selector("#ser")
    ok("iPhone has no photo or open-dossier button", pg.query_selector("#plateBtn") is None and pg.query_selector("#openSave") is None and pg.query_selector("#openBox") is None)
    pg.evaluate("""() => {
      var t = ["Werkordernummer","WO-TEST145839","Account","TEST ACCOUNT NV","Geïnstalleerd product","1P-00767007|KENTAUR FTS-E02","Test Persoon","+32000000007"].join("\\n");
      OE.smxShowReview(ServiceMax.parse(t));
    }""")
    pg.wait_for_selector("#smxReview")
    ok("review card keeps the product and the test work order", pg.input_value("#f-product")=="IP-00767007|KENTAUR FTS-E02" and pg.input_value("#f-wo")=="WO-TEST145839")
    pg.click("#ocrtake"); pg.wait_for_selector("#dos")
    ok("Overnemen fills dossier with the product", pg.input_value("#dos")=="IP-00767007|KENTAUR FTS-E02")
    ok("ESC still shows serial and order", pg.is_visible("#ser") and pg.is_visible("#ord"))
    pg.click("#line button[data-line=ESA]"); pg.wait_for_selector("#fam")
    ok("ESA still hides serial and order after the screenshot", pg.query_selector("#ser") is None and pg.query_selector("#ord") is None and pg.query_selector("#smxBtn"))
    ok("iPhone ESA has no photo or open-dossier button", pg.query_selector("#plateBtn") is None and pg.query_selector("#openSave") is None)
    ctx.close()
    MAC="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Safari/605.1.15"
    ctx=b.new_context(service_workers="block", user_agent=MAC, viewport={"width":1024,"height":768}); pg=ctx.new_page()
    pg.add_init_script("Object.defineProperty(navigator,'maxTouchPoints',{get:function(){return 5}})")
    pg.add_init_script("sessionStorage.setItem('mockcfg','{}');sessionStorage.setItem('perm','granted');sessionStorage.setItem('dirPicked','1');")
    pg.add_init_script(path="/workspace/esctest/mock.js"); pg.goto(URL)
    wiz(pg); pg.wait_for_selector("#smxBtn")
    ok("iPadOS desktop UA shows the screenshot button", "Screenshot ServiceMax inlezen" in pg.inner_text("#smxBtn"))
    ok("iPadOS starts on ESA with ESC still available", pg.inner_text("#line button.on")=="ESA" and pg.query_selector("#ser") is None and pg.query_selector("#line button[data-line=ESC]"))
    ok("iPadOS has no photo or open-dossier button", pg.query_selector("#plateBtn") is None and pg.query_selector("#openSave") is None and pg.query_selector("#openBox") is None)
    ctx.close()
    # param_light access gate: same hash and the same localStorage key as Paramtool
    LIGHT="http://127.0.0.1:8765/light/index.html"
    ctx=b.new_context(service_workers="block"); pg=ctx.new_page()
    pg.goto(LIGHT+"?setup="+SETUP_FR)
    pg.wait_for_selector("#gateTitle:has-text('Toegangscode')")
    ok("light gate hides the office and holds the setup", pg.is_hidden(".app") and pg.evaluate("localStorage.getItem('sealink68.techSetup')") is None and "setup" in pg.evaluate("location.search") and pg.is_hidden("#lock"))
    pg.fill("#gateCode", "nope"); pg.click("#gateOpen"); pg.wait_for_selector("#gateErr:not([hidden])")
    ok("light rejects a wrong code and still holds the setup", pg.inner_text("#gateErr")=="Code niet juist." and pg.evaluate("localStorage.getItem('dk.gate.unlocked')") is None and "setup" in pg.evaluate("location.search"))
    pg.click("#gateSeg button[data-l=fr]"); pg.wait_for_selector("#gateOpen:has-text('Ouvrir')")
    ok("light gate follows the language switch", pg.inner_text("#gateTitle")=="Code d'accès" and pg.inner_text("#gateP").startswith("Saisissez"))
    pg.fill("#gateCode", "nope"); pg.click("#gateOpen"); pg.wait_for_selector("#gateErr:has-text('Code incorrect')")
    ok("light wrong-code message follows the language", pg.inner_text("#gateErr")=="Code incorrect.")
    pg.evaluate("localStorage.removeItem('param_light_lang')")
    pg.evaluate("localStorage.setItem('dk.gate.unlocked','0000000000000000000000000000000000000000000000000000000000000000')")
    pg.reload(); pg.wait_for_selector("#gate")
    ok("light stays locked when the stored hash differs", pg.evaluate("document.body.classList.contains('locked')") and pg.evaluate("localStorage.getItem('sealink68.techSetup')") is None)
    pg.evaluate("localStorage.setItem('dk.gate.unlocked', OE.CFG.accessHash)")
    pg.reload(); pg.wait_for_selector("#light")
    light=json.loads(pg.evaluate("localStorage.getItem('sealink68.techSetup')"))
    ok("Paramtool's hash unlocks light and then stores the setup", light["lang"]=="fr" and "setup" not in pg.evaluate("location.search") and "Bureau" in pg.inner_text("#office") and pg.get_attribute("#lock","title")=="Verrouiller" and pg.inner_text("#ver")=="v2026.12.04-3")
    pg.click("#lock"); pg.wait_for_selector("#gateTitle:has-text(\"Code d'accès\")")
    ok("light lock clears the shared key and hides the office", pg.evaluate("localStorage.getItem('dk.gate.unlocked')") is None and pg.is_hidden(".app"))
    fake=pg.evaluate("""async () => {
      var buf = await crypto.subtle.digest('SHA-256', new TextEncoder().encode('dk-apps-gate:test-only'));
      var hex = Array.from(new Uint8Array(buf)).map(function (b) { return ('0'+b.toString(16)).slice(-2); }).join('');
      OE.CFG.accessHash = hex; return hex;
    }""")
    pg.fill("#gateCode", "test-only"); pg.click("#gateOpen"); pg.wait_for_selector("#light")
    ok("light opens when the typed code matches the config hash", pg.is_hidden("#gate") and pg.evaluate("localStorage.getItem('dk.gate.unlocked')")==fake and fake != GATE)
    pg.goto(URL); pg.wait_for_selector("#gateTitle")
    ok("a hash from the light test does not unlock Paramtool", pg.evaluate("document.body.classList.contains('locked')") and pg.is_hidden(".app"))
    pg.evaluate("localStorage.setItem('dk.gate.unlocked', OE.CFG.accessHash)")
    pg.goto(LIGHT); pg.wait_for_selector("#light")
    ok("the key stored for Paramtool unlocks light without typing", pg.is_hidden("#gate") and pg.is_visible("#lock"))
    pg.goto(URL); pg.wait_for_selector("#wiz, #unsup, #latest")
    ok("the same key unlocks Paramtool", pg.is_hidden("#gate"))
    pg.click("#lock"); pg.wait_for_selector("#gateTitle")
    pg.goto(LIGHT); pg.wait_for_selector("#gateTitle")
    ok("locking Paramtool locks light as well", pg.is_hidden(".app") and pg.evaluate("localStorage.getItem('dk.gate.unlocked')") is None)
    ctx.close()
    # param_light: office page, picture only
    pg=b.new_page(); pg.set_viewport_size({"width":1280,"height":800})
    pg.add_init_script(GATE_JS)
    pg.goto("http://127.0.0.1:8765/light/index.html")
    pg.wait_for_selector("#light")
    ok("param_light has no field-tech tools", pg.title()=="param_light" and pg.inner_text("#ver")=="v2026.12.04-3" and pg.query_selector("#dos") is None and pg.query_selector("#ser") is None and pg.query_selector("#ord") is None and pg.query_selector("#file") is None and pg.query_selector("#wiz") is None and pg.query_selector("#smxBtn") is None and pg.query_selector("#setupBat") is None)
    ok("param_light shows ESC and ESA with no role question", pg.query_selector("#line button[data-line=ESC]") and pg.query_selector("#line button[data-line=ESA]") and pg.query_selector("#roleEsc") is None)
    pg.click("#line button[data-line=ESC]")
    ok("ESC offers Ander", pg.query_selector("#fam option[value=__other__]") is not None and pg.query_selector("#fam option[value=Kentaur]") is not None)
    pg.select_option("#fam", label="Kentaur"); pg.select_option("#sub", label="FTS-E02")
    pg.wait_for_selector("#prodImg")
    ok("ESC submodel shows its picture", "FTS-E02" in (pg.get_attribute("#prodImg","src") or "") and "FTS-E02" in pg.inner_text("#prod"))
    pg.click("#seg button[data-l=fr]")
    ok("param_light switches to French", "Sous-modèle" in pg.inner_text("#subLbl") and "Bureau" in pg.inner_text("#office") and "Tourniquet" in pg.inner_text("#prodDesc"))
    pg.click("#line button[data-line=ESA]")
    fams=pg.eval_on_selector_all("#fam option","els=>els.map(e=>e.value)")
    ok("ESA keeps the six Proline systems, KTV KTC MAGNEO BST, and Tané", fams==["","ES250 Proline Easy","ES250/130 Proline","ES250/180 Proline","ES250/FST Proline","ES400 Proline","ES500 Proline","KTV","KTC","CS","BST","Tané TH400 Hermetic"])
    pg.select_option("#fam", label="ES250 Proline Easy")
    pg.wait_for_selector("#prodImg")
    ok("ESA system shows the Proline picture", "proline.webp" in (pg.get_attribute("#prodImg","src") or "") and pg.input_value("#sub")=="ES250 Proline Easy")
    for fam, sub, img in [("KTV","KTV 3","ktv-3-4.jpg"),("KTV","KTV ATRIUM FLEX","ktv-atrium-flex.jpg"),("KTC","KTC 2","ktc-2.jpg"),("CS","CS 80 MAGNEO","cs-80-magneo.jpg"),("BST","BST","bst-fbst.jpg"),("BST","FBST","bst-fbst.jpg")]:
        pg.select_option("#fam", value=fam)
        if pg.query_selector("#sub option[value='%s']"%sub): pg.select_option("#sub", label=sub)
        pg.wait_for_selector("#prodImg")
        ok("param_light ESA %s / %s"%(fam, sub), img in (pg.get_attribute("#prodImg","src") or ""))
    pg.select_option("#fam", label="Tané TH400 Hermetic")
    pg.wait_for_selector("#prodImg")
    ok("param_light Tané shows its photo with nothing to fill in", "Tane_TH400.webp" in (pg.get_attribute("#prodImg","src") or "") and pg.input_value("#sub")=="Tané TH400 Hermetic" and pg.input_value("#famO")=="" and pg.input_value("#subO")=="" and pg.query_selector("#ser") is None and pg.query_selector("#ord") is None and pg.query_selector("#file") is None and pg.query_selector("#dos") is None and pg.query_selector("#save") is None and pg.query_selector("#err") is None)
    pg.click("#seg button[data-l=nl]")
    ok("param_light switches back to Dutch", "Submodel" in pg.inner_text("#subLbl") and "Kantoor" in pg.inner_text("#office"))
    # iPhone header: logo and buttons must not overlap. WebKit when it launches.
    import os
    os.makedirs("/opt/cursor/artifacts", exist_ok=True)
    LIGHT_URL="http://127.0.0.1:8765/light/index.html"
    IOS_UA="Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1"
    FORM="localStorage.setItem('esc_state', JSON.stringify({lang:'nl',tech:{first:'Jan',last:'P'},line:'ESC',screen:'form'}));"
    def header_info(pg):
        return pg.evaluate("""() => {
          function vis(e){
            if(!e) return false;
            var s=getComputedStyle(e);
            if(s.display==='none'||s.visibility==='hidden') return false;
            var r=e.getBoundingClientRect();
            return r.width>1 && r.height>1;
          }
          var headers=[].filter.call(document.querySelectorAll('header'), vis);
          var h=headers[0];
          if(!h) return null;
          var logo=h.querySelector('.brand');
          if(!vis(logo)) return null;
          function box(e){ var r=e.getBoundingClientRect(); return {left:r.left,right:r.right,top:r.top,bottom:r.bottom}; }
          function overlaps(a,b){ return !(a.right<=b.left+0.5||b.right<=a.left+0.5||a.bottom<=b.top+0.5||b.bottom<=a.top+0.5); }
          function sameRow(a,b){ return a.top<b.bottom-0.5 && b.top<a.bottom-0.5; }
          var lr=box(logo);
          var title=h.querySelector('#title'), help=h.querySelector('.help');
          var titleBox=title && vis(title) ? box(title) : null;
          var helpBox=help && vis(help) ? box(help) : null;
          var buttons=[].filter.call(h.querySelectorAll('button'), vis);
          var others=buttons.filter(function(b){ return !b.classList.contains('help'); });
          var rowBottom=lr.bottom;
          if(titleBox) rowBottom=Math.max(rowBottom, titleBox.bottom);
          if(helpBox) rowBottom=Math.max(rowBottom, helpBox.bottom);
          var nodes=[{name:'logo', box:lr}];
          if(titleBox) nodes.push({name:'title', box:titleBox});
          buttons.forEach(function(b){ nodes.push({name:b.id||(b.textContent||'').trim(), box:box(b)}); });
          var hits=[];
          for(var i=0;i<nodes.length;i++) for(var j=i+1;j<nodes.length;j++) if(overlaps(nodes[i].box, nodes[j].box)) hits.push(nodes[i].name+'/'+nodes[j].name);
          var row=true;
          if(titleBox) row=row && sameRow(lr, titleBox) && titleBox.left+0.5>=lr.right;
          if(helpBox){
            var after=titleBox?titleBox.right:lr.right;
            row=row && sameRow(lr, helpBox) && helpBox.left+0.5>=after && helpBox.left-after<=24;
          }
          var othersBelow=others.every(function(b){ return b.getBoundingClientRect().top+0.5>=rowBottom; });
          var bf=logo.querySelector('.bf'), bm=logo.querySelector('.bm');
          var meta=document.querySelector('meta[name=viewport]');
          return {
            n:buttons.length, hits:hits, row:row, othersBelow:othersBelow,
            hasTitle:!!titleBox, hasHelp:!!helpBox,
            logoLeft:lr.left,
            headerLeft:h.getBoundingClientRect().left,
            headerBottom:h.getBoundingClientRect().bottom,
            full:!!(bf && getComputedStyle(bf).display!=='none'),
            mark:!!(bm && getComputedStyle(bm).display!=='none'),
            padTop:getComputedStyle(document.body).paddingTop,
            fit:!!(meta && meta.content.indexOf('viewport-fit=cover')>=0)
          };
        }""")
    def shoot(pg, name):
        d=header_info(pg)
        if not d: return
        vp=pg.viewport_size
        pg.screenshot(path="/opt/cursor/artifacts/"+name, clip={"x":0,"y":0,"width":vp["width"],"height":min(vp["height"], int(d["headerBottom"]+16))})
    def open_header(browser, kind, viewport, engine):
        ctx=browser.new_context(service_workers="block", viewport=viewport, user_agent=IOS_UA, device_scale_factor=2)
        pg=ctx.new_page()
        if kind in ("app","light"):
            pg.add_init_script(GATE_JS)
        if kind=="app":
            pg.add_init_script(FORM)
            pg.add_init_script("sessionStorage.setItem('mockcfg','{}');sessionStorage.setItem('perm','granted');sessionStorage.setItem('dirPicked','1');")
            pg.add_init_script(path="/workspace/esctest/mock.js")
            pg.goto(URL); pg.wait_for_selector("#set:not([hidden])"); pg.wait_for_selector("#lock:not([hidden])")
        elif kind=="light":
            pg.goto(LIGHT_URL); pg.wait_for_selector("#lock:not([hidden])")
        elif kind=="gate":
            pg.goto(URL); pg.wait_for_selector("#gateOpen")
        else:
            pg.goto(LIGHT_URL); pg.wait_for_selector("#gateOpen")
        return ctx, pg
    def check_header(browser, engine, kind, viewport, phone=True, shot=None):
        ctx, pg = open_header(browser, kind, viewport, engine)
        d=header_info(pg)
        w,h=viewport["width"], viewport["height"]
        label="%s %s %dx%d %s"%(engine, kind, w, h, "phone" if phone else "desktop")
        good=bool(d) and d["hits"]==[] and d["n"]>=1 and (d["othersBelow"] if phone else not d["othersBelow"])
        if phone:
            good=good and d["row"] and d["full"] and not d["mark"] and d["logoLeft"]<=d["headerLeft"]+12
            if kind=="app": good=good and d["hasTitle"] and d["hasHelp"]
            if kind=="light": good=good and d["hasTitle"]
        detail="" if good or not d else " hits=%s n=%s row=%s below=%s full=%s mark=%s title=%s help=%s"%(d["hits"], d["n"], d["row"], d["othersBelow"], d["full"], d["mark"], d["hasTitle"], d["hasHelp"])
        ok(label+" header"+detail, good)
        if shot: shoot(pg, shot)
        ctx.close()
    phones=[(375,667),(390,844),(430,932)]
    engines=[("chromium", b)]
    try:
        wb=p.webkit.launch(headless=True)
        engines.append(("webkit", wb))
    except Exception as ex:
        ok("webkit available", False)
        print("webkit skipped:", ex)
        wb=None
    for engine, browser in engines:
        for w,h in phones:
            for kind in ("gate","app","lightgate","light"):
                shot=None
                if engine=="webkit" and (w,h)==(390,844) and kind in ("app","light"):
                    shot={"app":"paramtool_iphone_header_row.png","light":"light_iphone_header_row.png"}[kind]
                check_header(browser, engine, kind, {"width":w,"height":h}, True, shot)
        check_header(browser, engine, "app", {"width":1280,"height":800}, False)
    if wb: wb.close()
    ctx, pg = open_header(b, "app", {"width":390,"height":844}, "chromium")
    d=header_info(pg)
    ok("phone page uses the safe-area viewport", d and d["fit"] and str(d["padTop"]).startswith("14"))
    ctx.close()
    ctx.close(); b.close()
srv.shutdown()
print("%d/%d passed"%(sum(c for _,c in res),len(res))); sys.exit(0 if all(c for _,c in res) else 1)
