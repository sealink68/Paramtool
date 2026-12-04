(function(){
  try { if (sessionStorage.getItem("gate") !== "ask") localStorage.setItem("dk.gate.unlocked", "c501cc5bc08c04549037c86cfb1a344305446ff5e5fcd1801f8ae7d14b216b59"); } catch (e) {}
  var cfg = JSON.parse(sessionStorage.getItem("mockcfg") || "{}");
  var perm = sessionStorage.getItem("perm") || "granted";
  window.__log = [];
  function Dir(name){ this.kind="directory"; this.name=name; this.c={}; }
  function Fil(name, data, mt){ this.kind="file"; this.name=name; this.data=data; this.mt=mt; }
  Dir.prototype.getDirectoryHandle=function(n,o){ var e=this.c[n]; if(!e){ if(!(o&&o.create)) return Promise.reject(Object.assign(new Error("nf"),{name:"NotFoundError"})); e=this.c[n]=new Dir(n); window.__log.push("mkdir "+n);} return Promise.resolve(e); };
  Dir.prototype.getFileHandle=function(n,o){ var e=this.c[n]; if(!e){ if(!(o&&o.create)) return Promise.reject(Object.assign(new Error("nf"),{name:"NotFoundError"})); e=this.c[n]=new Fil(n,"",Date.now());} return Promise.resolve(e); };
  Dir.prototype.removeEntry=function(n){ delete this.c[n]; window.__log.push("rm "+n); return Promise.resolve(); };
  Dir.prototype.values=async function*(){ for (var k in this.c) yield this.c[k]; };
  Dir.prototype.queryPermission=function(){ return Promise.resolve(perm); };
  Dir.prototype.requestPermission=function(){ window.__log.push("request"); perm="granted"; sessionStorage.setItem("perm","granted"); return Promise.resolve("granted"); };
  Fil.prototype.getFile=function(){ return Promise.resolve(new File([this.data], this.name, {lastModified:this.mt})); };
  Fil.prototype.createWritable=function(){ var s=this; return Promise.resolve({ write:function(d){ s.data=d; s.mt=Date.now(); return Promise.resolve(); }, close:function(){ return Promise.resolve(); } }); };
  function addFile(dir, path, ageMin, size) {
    var parts = String(path).split("/"); var d = dir;
    for (var i = 0; i < parts.length - 1; i++) { if (!d.c[parts[i]]) d.c[parts[i]] = new Dir(parts[i]); d = d.c[parts[i]]; }
    var name = parts[parts.length - 1];
    d.c[name] = new Fil(name, "x".repeat(size || 10), Date.now() - (ageMin || 0) * 60000);
  }
  var root = new Dir("TechTip - Documenten");
  if (cfg.params) {
    var g=root.c.General=new Dir("General"); var u=g.c.Upload=new Dir("Upload");
    var p=u.c.projecten=new Dir("projecten"); var e=p.c.param=new Dir("param");
    cfg.params.forEach(function(f){ e.c[f[0]]=new Fil(f[0], "x".repeat(f[2]||10), Date.now()-f[1]*60000); });
  }
  if (cfg.escShare) cfg.escShare.forEach(function(f){ addFile(root, "ESC_Share/"+f[0], f[1], f[2]); });
  var srcDirs = {};
  var docs = new Dir("Documents");
  function dirName(key) { return key === "downloads" ? "OSI-param" : key === "eeps" ? "EEPS Files" : key === "docs" ? "Documents" : key; }
  function seed(key, files) { var d = srcDirs[key] || new Dir(dirName(key)); srcDirs[key] = d; (files||[]).forEach(function(f){ addFile(d, f[0], f[1], f[2]); }); return d; }
  function placeProgram(program, folderName, files) {
    if (!docs.c[program]) docs.c[program] = new Dir(program);
    if (!docs.c[program].c[folderName]) docs.c[program].c[folderName] = new Dir(folderName);
    (files||[]).forEach(function(f){ addFile(docs.c[program].c[folderName], f[0], f[1], f[2]); });
  }
  if (cfg.params) placeProgram("Pavis3", "projects", cfg.params);
  if (cfg.sources) {
    if (cfg.sources.pavis3) placeProgram("Pavis3", "projects", cfg.sources.pavis3);
    if (cfg.sources.pavis96) placeProgram("Pavis96NG", "Projects", cfg.sources.pavis96);
    if (cfg.sources.downloads) seed("downloads", cfg.sources.downloads);
    if (cfg.sources.eeps) seed("eeps", cfg.sources.eeps);
  }
  if (cfg.docsPaths) cfg.docsPaths.forEach(function(f){ addFile(docs, f[0], f[1], f[2]); });
  if (cfg.params || (cfg.sources && (cfg.sources.pavis3 || cfg.sources.pavis96)) || cfg.docsPaths) srcDirs.docs = docs;
  window.__root = root; window.__roots = { TechTip: root }; window.__sources = srcDirs;
  window.showDirectoryPicker = function(opts){
    var id = (opts && opts.id) || "";
    window.__log.push("start:" + (opts && opts.startIn ? (typeof opts.startIn === "string" ? opts.startIn : "handle") : ""));
    if (id.indexOf("src-") === 0) {
      window.__log.push("picker:" + id);
      var key = id.slice(4);
      if (!srcDirs[key]) srcDirs[key] = new Dir(dirName(key));
      return Promise.resolve(srcDirs[key]);
    }
    if (id === "techtip" && sessionStorage.getItem("badShare") === "1") { sessionStorage.removeItem("badShare"); window.__log.push("picker"); window.__log.push("picker:" + id); return Promise.resolve(new Dir("NotAShare")); }
    var pickAs = sessionStorage.getItem("pickAs");
    if (id === "techtip" && pickAs) {
      sessionStorage.removeItem("pickAs");
      window.__log.push("picker"); window.__log.push("picker:" + id); window.__log.push("pickAs:" + pickAs);
      if (pickAs === "random") { var stray = new Dir("Willekeurig"); window.__lastPick = stray; return Promise.resolve(stray); }
      var steps = ["General", "Upload", "projecten", "param"], idx = -1, i;
      for (i = 0; i < steps.length; i++) if (steps[i].toLowerCase() === pickAs.toLowerCase()) idx = i;
      if (idx >= 0) {
        var d = root;
        for (i = 0; i < idx; i++) { if (!d.c[steps[i]]) d.c[steps[i]] = new Dir(steps[i]); d = d.c[steps[i]]; }
        var leaf = null; Object.keys(d.c).forEach(function (k) { if (k.toLowerCase() === pickAs.toLowerCase()) leaf = d.c[k]; });
        if (!leaf) { leaf = new Dir(pickAs); d.c[pickAs] = leaf; }
        window.__lastPick = leaf;
        return Promise.resolve(leaf);
      }
    }
    window.__log.push("picker");
    window.__log.push("picker:" + id);
    return Promise.resolve(root);
  };
  var store = {}; if (sessionStorage.getItem("dirPicked")) store.dir = root;
  var saved = [];
  Object.keys(srcDirs).forEach(function(k){ saved.push({ key: k, label: k === "downloads" ? "" : (k === "docs" ? "Public Documents" : k), hint: "", handle: srcDirs[k] }); });
  if (saved.length) store.sources = saved;
  var OE = {}; Object.defineProperty(window, "OE", { value: OE, writable: true });
  Object.defineProperty(OE, "idbGet", { get:function(){ return function(k){ return Promise.resolve(store[k]); }; }, set:function(){} });
  Object.defineProperty(OE, "idbSet", { get:function(){ return function(k,v){ store[k]=v; if(k==="dir"||k==="dirs") sessionStorage.setItem("dirPicked","1"); return Promise.resolve(); }; }, set:function(){} });
  HTMLInputElement.prototype.click = function(){ window.__log.push("filepicker"); };
  function startLabel(st) {
    if (!st) return "";
    if (typeof st === "string") return st;
    if (docs.c.Pavis3 && docs.c.Pavis3.c.projects === st) return "Pavis3/projects";
    if (docs.c.Pavis96NG && docs.c.Pavis96NG.c.Projects === st) return "Pavis96NG/Projects";
    return st.name || "handle";
  }
  window.showOpenFilePicker = function(opts){
    window.__log.push("filepicker");
    window.__log.push("fileId:" + ((opts && opts.id) || ""));
    var st = opts && opts.startIn;
    window.__log.push("fileStart:" + startLabel(st));
    var acc = [];
    ((opts && opts.types) || []).forEach(function (t) {
      var map = (t && t.accept) || {};
      Object.keys(map).forEach(function (k) { (map[k] || []).forEach(function (ext) { acc.push(ext); }); });
    });
    window.__log.push("fileAccept:" + acc.join(","));
    var e = new Error("The user aborted a request."); e.name = "AbortError";
    return Promise.reject(e);
  };
})();
