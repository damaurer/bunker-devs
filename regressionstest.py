"""Regressionstest für Bunker-Devs.

Aufruf:  python3 regressionstest.py /pfad/zu/Bunker-Devs.html [--schnell]
Braucht: pip install playwright && playwright install chromium

Spielt im Zeitraffer ohne Rendering (update(1/60) in einer Schleife) und prüft:
  1. keine JavaScript-Fehler
  2. alle Spielmodus-Voreinstellungen auf allen Karten laufen
  3. kein Praktikant bleibt hängen
  4. Hacker, Bunker, Drohne, Laser, Heilung funktionieren
  5. Speichern und Laden
  5b. früher behobene Fehler (Abschnitt 3c)
  6. die KI greift den Menschen an (Zeitpunkt des ersten Treffers)
Exit-Code 0 = alles grün.
"""
import sys
from playwright.sync_api import sync_playwright

PATH = sys.argv[1] if len(sys.argv) > 1 else 'Bunker-Devs.html'
FAST = '--schnell' in sys.argv
if not PATH.startswith('/'):
    import os
    PATH = os.path.abspath(PATH)

SEED_JS = "(()=>{{let s={seed};Math.random=()=>{{s=(s*16807)%2147483647;return s/2147483647;}};}})()"

# Einfacher Bot für den Menschen: baut eine Grundbasis und ein paar Einheiten
BOT_JS = r"""
window.__bot = (step) => {
  if (step % 30 !== 0 || !G.players[P].alive) return;
  const order = ['usv','kueche','buero','usv','lager','bunker','firewall','usv','radar','usv'];
  window.__oi = window.__oi || 0;
  const c = G.cons[P], hq = G.ents.find(b => b.team === P && b.t === 'hq');
  if (c.t && c.ready && hq) {
    for (let r = 2; r < 14; r++) for (let y = hq.ty - r; y <= hq.ty + r; y++) for (let x = hq.tx - r; x <= hq.tx + r; x++)
      if (c.t && canPlace(P, c.t, x, y, 1)) { placeBld(P, c.t, x, y); c.t = null; c.ready = false; c.prog = 0; }
  } else if (!c.t && __oi < order.length && reqOk(P, order[__oi]) && G.credits[P] >= BLD[order[__oi]].cost) { clickBuild(order[__oi]); __oi++; }
  if (G.credits[P] > 700) for (const t of ['senior','admin','chair']) if (unitReqOk(P, t)) queueUnit(P, t);
};
"""

fails = []

def check(cond, text):
    print(('  ✅ ' if cond else '  ❌ ') + text)
    if not cond:
        fails.append(text)

def new_page(browser, seed):
    pg = browser.new_page(viewport={'width': 1400, 'height': 850})
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    pg.add_init_script(SEED_JS.format(seed=seed))
    pg.goto('file://' + PATH)
    pg.wait_for_timeout(300)
    return pg, errs

def start(pg, preset, mapi, agg=1, diff=None):
    pg.select_option('#presetSel', str(preset))
    pg.click(f'.mapc >> nth={mapi}')
    if diff is not None:
        pg.click(f'[data-all="{diff}"]')
    pg.select_option('#aggSel', str(agg))
    pg.evaluate("() => { SLOTS.forEach(s => s.fac = 0); }")  # Standard-Fraktion, damit die Tests vergleichbar bleiben
    pg.click('#btnStart')
    pg.wait_for_timeout(150)
    pg.evaluate(BOT_JS)

with sync_playwright() as p:
    b = p.chromium.launch()

    print('1) Spielmodi auf allen Karten')
    n_presets = 16
    minutes = 3 if FAST else 7
    for pi in range(n_presets):
        mi = pi % 6
        pg, errs = new_page(b, pi * 7919 + 3)
        start(pg, pi, mi)
        r = pg.evaluate("""(mins) => {
          const last = {}; let stuck = 0, maxStep = 0;
          for (let step = 0; step < 60*60*mins; step++) {
            __bot(step);
            const t0 = performance.now(); update(1/60); maxStep = Math.max(maxStep, performance.now() - t0);
            if (G.over) break;
            // hängt = Zustand, Ladung und Position 30 s lang unverändert (geprüft jede Sekunde)
            if (step % 60 === 0) for (const h of G.ents.filter(e => e.t === 'intern')) {
              const k = (h.x|0) + ',' + (h.y|0) + h.h + (h.carry|0);
              const L = last[h.id] || (last[h.id] = {k: '', n: 0, flagged: false});
              if (L.k === k && h.h) L.n++; else { L.k = k; L.n = 0; }
              if (L.n >= 30 && !L.flagged) { L.flagged = true; stuck++; }
            }
          }
          return {map: G.map, size: MW + 'x' + MH, teams: G.players.map(p => p.team).join(''), stuck, maxStep: Math.round(maxStep),
                  alive: G.players.map(p => p.alive ? 1 : 0).join(''), t: Math.round(G.time)};
        }""", minutes)
        check(not errs and r['stuck'] == 0,
              f"Preset {pi:2d} · {r['map']} {r['size']} · Teams {r['teams']} · {r['t']}s · aktiv {r['alive']} · "
              f"hängende Praktikanten {r['stuck']} · max. Schritt {r['maxStep']} ms {errs[:2] if errs else ''}")
        pg.close()

    print('2) Einzelfunktionen')
    pg, errs = new_page(b, 4242)
    start(pg, 0, 3)
    r = pg.evaluate("""() => {
      const out = {}; const E = 1;
      const ehq = G.ents.find(b => b.team === E && b.t === 'hq'), phq = G.ents.find(b => b.team === P && b.t === 'hq');
      G.ents.filter(e => e.team === E && e.k === 'u').forEach(e => e.hp = 0); update(1/60);
      const sp = aiSpot('usv', ehq, E); const eu = placeBld(E, 'usv', sp.x, sp.y); for (let s = 0; s < 90; s++) update(1/60);
      const h = spawnNear(P, 'hacker', idx(eu.tx - 2, eu.ty + 1)); h.ord = {type: 'capture', id: eu.id};
      for (let s = 0; s < 60*8; s++) update(1/60);
      out.hacker = eu.team === P;
      const d = spawnNear(P, 'drone', idx(phq.tx + 5, phq.ty)); const wallX = Math.floor(MW/2) - 1;
      cmdMove([d], (wallX + 6) * TILE, (MH/2 - 8) * TILE, false); let crossed = false;
      for (let s = 0; s < 60*20; s++) { update(1/60); if (d.x > (wallX + 2) * TILE) crossed = true; }
      out.drone = crossed;
      G.credits[P] = 20000;
      const place = t => { for (let r = 2; r < 14; r++) for (let y = phq.ty - r; y <= phq.ty + r; y++) for (let x = phq.tx - r; x <= phq.tx + r; x++) if (canPlace(P, t, x, y, 1)) return placeBld(P, t, x, y); };
      ['usv','usv','kueche','buero','usv','radar','usv','support'].forEach(place);
      const las = place('laser'); for (let s = 0; s < 120; s++) update(1/60);
      const ec = spawnUnit(E, 'chair', bcx(las) + 150, bcy(las)); const hp0 = ec.hp; for (let s = 0; s < 180; s++) update(1/60);
      out.laser = ec.hp < hp0;
      const sc = spawnNear(P, 'scrum', idx(phq.tx + 4, phq.ty + 4)); const jd = spawnNear(P, 'junior', idx(phq.tx + 4, phq.ty + 5)); jd.hp = 10;
      for (let s = 0; s < 180; s++) update(1/60);
      out.heal = jd.hp > 20;
      const bk = place('bunker'); for (let s = 0; s < 120; s++) update(1/60);
      const s1 = spawnNear(P, 'senior', idx(bk.tx - 1, bk.ty)); s1.ord = {type: 'enter', id: bk.id}; for (let s = 0; s < 180; s++) update(1/60);
      out.bunkerIn = bk.gar.length === 1;
      // Besatzung schießt aus dem Bunker – auf Einheiten und auf Gebäude
      { let crewShots = 0; const of = fire; window.fire = (src, tgt, W, ox, oy) => { if (src === bk && W === UNIT.senior) crewShots++; of(src, tgt, W, ox, oy); };
        const en = spawnUnit(E, 'junior', bcx(bk) + 140, bcy(bk)); en.hp = 9999;
        for (let s = 0; s < 60*3; s++) { update(1/60); en.x = bcx(bk) + 140; en.y = bcy(bk); }
        out.bunkerShootsUnits = crewShots > 0; en.hp = 0; update(1/60);
        crewShots = 0; const eb = addBld(E, 'usv', bk.tx + 4, bk.ty, 9); rebuildBlk(); const h0 = eb.hp;
        for (let s = 0; s < 60*4; s++) update(1/60);
        out.bunkerShootsBuildings = crewShots > 0 && eb.hp < h0; window.fire = of; eb.hp = 0; update(1/60); }
      // vier Einheiten per Rechtsklick hinein, auch wenn der nächste Anlaufpunkt belegt ist
      { const us = ['junior','junior','admin'].map(t => spawnNear(P, t, idx(bk.tx - 3, bk.ty + 3)));
        SEL = new Set(us.map(u => u.id)); rightCmd(bcx(bk), bcy(bk) - 5);
        for (let s = 0; s < 60*8; s++) update(1/60);
        out.bunkerFull = bk.gar.length === 4; }
      SEL = new Set([bk.id]); unloadSel(); update(1/60);
      out.bunkerOut = bk.gar.length === 0 && EM.has(s1.id);
      // Reparieren: Kaffee wird nur durch die Reparatur verbraucht (Praktikanten entfernt, keine Warteschlangen)
      G.ents.filter(e => e.team === P && e.t === 'intern').forEach(e => e.gone = true); update(1/60);
      const usv = G.ents.find(b => b.team === P && b.t === 'usv'); usv.hp = 100; usv.lastHit = G.time;
      G.credits[P] = 1000; SEL = new Set([usv.id]); repairSelected();
      out.repairStarted = usv.repairing === true;
      for (let s = 0; s < 60*4; s++) update(1/60);
      out.repair = usv.hp > 160 && G.credits[P] < 1000 && G.credits[P] > 900; out.repairDbg = [usv.hp, G.credits[P], usv.lv||1, facOf(P)];
      usv.repairing = false;
      // Abreißen: Gebäude weg, Kaffee zurück, Fläche frei, Belegschaft kommt raus
      const ku = G.ents.find(b => b.team === P && b.t === 'kueche'); const val = sellValue(ku); const cr = G.credits[P];
      const nJ = G.ents.filter(u => u.team === P && u.t === 'junior').length;
      SEL = new Set([ku.id]); sellSelectedOrAsk(); sellSelectedOrAsk();
      for (let s = 0; s < 90; s++) update(1/60);
      out.sell = !EM.has(ku.id) && Math.round(G.credits[P] - cr) === val && !BLK[idx(ku.tx, ku.ty)];
      out.sellCrew = G.ents.filter(u => u.team === P && u.t === 'junior').length === nJ + 2;
      const hq = G.ents.find(b => b.team === P && b.t === 'hq'); out.hqNotSellable = startSell(hq) === false && EM.has(hq.id);
      // KI repariert selbst
      const eb = G.ents.find(b => b.team === E && b.t === 'hq'); eb.hp = 600; eb.lastHit = -99; G.credits[E] = 5000;
      for (let s = 0; s < 60*12; s++) update(1/60);
      out.aiRepair = eb.hp > 700;
      return out;
    }""")
    for k, v in r.items():
        if k=='repairDbg': print('    Reparatur-Werte', v); continue
        check(v, f'Funktion {k}')
    check(not errs, f'keine JS-Fehler {errs[:2]}')
    pg.close()

    print('3) Speichern und Laden (4 gegen 4)')
    ctx = b.new_context(viewport={'width': 1400, 'height': 850})
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script(SEED_JS.format(seed=99))
    pg.goto('file://' + PATH); pg.wait_for_timeout(300)
    start(pg, 3, 3)
    pg.evaluate("() => { for (let s = 0; s < 60*120; s++) { __bot(s); update(1/60); } saveGame(true); }")
    before = pg.evaluate("() => [Math.round(G.time), G.ents.length, MW, MH]")
    pg.reload(); pg.wait_for_timeout(400)
    pg.click('#btnCont'); pg.wait_for_timeout(300)
    after = pg.evaluate("() => [Math.round(G.time), G.ents.length, MW, MH]")
    pg.evaluate("() => { for (let s = 0; s < 600; s++) update(1/60); }")
    check(before[2:] == after[2:] and abs(before[1]-after[1]) <= 2 and abs(before[0]-after[0]) <= 2 and not errs, f'Spielstand geladen: Zeit/Objekte/Karte {before} → {after} {errs[:2]}')
    ctx.close()

    print('3b) Fraktionen')
    ctx = b.new_context(viewport={'width': 1400, 'height': 850})
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script(SEED_JS.format(seed=7))
    pg.goto('file://' + PATH); pg.wait_for_timeout(300)
    pg.evaluate("() => { SLOTS=[{team:0,diff:1,fac:2},{team:1,diff:2,fac:1},{team:2,diff:2,fac:3},{team:3,diff:2,fac:0}]; renderLobby(); }")
    pg.click('#btnStart'); pg.wait_for_timeout(200)
    r = pg.evaluate("""() => { const o={}; updUI();
      o.btn = BBTN.compliance.style.display==='' && BBTN.garage.style.display==='none' && UBTN.scooter.style.display==='none';
      o.req = !reqOk(P,'garage') && queueUnit(P,'scooter')==='req';
      const u0=spawnNear(0,'junior',idx(30,30)), u1=spawnNear(1,'junior',idx(32,30)); const a=u0.hp, c=u1.hp; hurt(u0,10,{inf:1},3,0); hurt(u1,10,{inf:1},3,0); o.dmg=[a-u0.hp,c-u1.hp];
      const ch=spawnNear(0,'change',idx(40,40)), en=spawnNear(3,'junior',idx(41,40)); SLOWERS=[ch]; o.slow=slowF(en);
      const rh=G.ents.find(e=>e.t==='hq'&&e.team===2); const hk=spawnNear(3,'hacker',idx(rh.tx,rh.ty+4)); hk.ord={type:'capture',id:rh.id}; for(let s=0;s<60*6;s++) update(1/60); o.immune=rh.team===2;
      for(let s=0;s<60*60*8;s++) update(1/60); o.aiFacBld=[1,2].map(t=>!G.players[t].alive||G.ents.some(e=>e.team===t&&e.t===FACBLD[facOf(t)]&&e.hp>0));
      return o; }""")
    check(r['btn'] and r['req'], f"Fraktions-Buttons und Voraussetzungen {r['btn']}/{r['req']}")
    check(abs(r['dmg'][0]-9) < 0.01 and abs(r['dmg'][1]-11.5) < 0.01, f"Schadensmodifikatoren Konzern/Startup {r['dmg']}")
    check(abs(r['slow']-0.55) < 0.01, f"Change-Panzer bremst Gegner ({r['slow']})")
    check(r['immune'], 'Retro-Admins immun gegen Hacker')
    check(all(r['aiFacBld']) and not errs, f"KI baut Fraktionsgebäude {r['aiFacBld']} {errs[:2]}")
    ctx.close()

    print('3c) Behobene Fehler (dürfen nicht wiederkommen)')
    pg, errs = new_page(b, 4242)
    start(pg, 0, 0)
    r = pg.evaluate("""() => { const o={};
      // Ziel, das es nicht mehr gibt (tot oder im Bunker), wird vergessen
      const hq=G.ents.find(e=>e.t==='hq'&&e.team===P);
      const u=spawnNear(P,'junior',idx(hq.tx+1,hq.ty-3)); u.tgtId=987654; update(1/60); o.stale=u.tgtId===0;
      // Bunker im Abriss verschluckt keine Einheiten
      const bk=addBld(P,'bunker',hq.tx+5,hq.ty-4,9); rebuildBlk();
      const g=spawnNear(P,'junior',idx(hq.tx+5,hq.ty-2)); g.ord={type:'enter',id:bk.id}; startSell(bk);
      for(let s=0;s<60*4;s++) update(1/60); o.sellKeeps=G.ents.includes(g)&&!g.gone;
      // KI findet auch in enger Basis einen Bauplatz (notfalls ohne Abstand)
      const eh=G.ents.find(e=>e.t==='hq'&&e.team===1), oc=canPlace;
      window.canPlace=(a,t,x,y,m)=>m?false:oc(a,t,x,y,m); o.aiSpot=!!aiSpot('lager',eh,1); window.canPlace=oc;
      // Spielernamen sind eindeutig
      o.names=true; for(let k=0;k<60;k++){ const ns=makePlayers([0,1,2,3,4,5,6,7].map(t=>({team:t,diff:1,fac:t?-1:0}))).map(q=>q.name); if(new Set(ns).size<ns.length) o.names=false; }
      // Abriss-Modus wird nicht ins nächste Spiel mitgenommen
      BMODE='sell'; saveGame(true); o.modeReset=loadGame()&&BMODE===null;
      // Monitoring-Zentrale zeigt Gegner auf der Minikarte auch im Nebel
      const en=spawnNear(1,'chair',idx(MW>>1,MH>>1)); computeVis(); computePower();
      const px=()=>{ drawMiniBuf(); const d=miniBuf.getContext('2d').getImageData(Math.floor(en.x/TILE*2),Math.floor(en.y/TILE*2),1,1).data; return d[0]+d[1]+d[2]; };
      o.hidden=!VIS[tileOf(en)]&&!EXPL[tileOf(en)]&&px()===0;
      addBld(P,'usv',1,1,9); addBld(P,'usv',3,1,9); addBld(P,'radar',5,1,9); computePower();
      o.radar=!LOWP[P]&&px()>0;
      return o; }""")
    check(r['stale'], 'Einheit vergisst ein Ziel, das es nicht mehr gibt')
    check(r['sellKeeps'], 'Bunker im Abriss verschluckt keine Einheiten')
    check(r['aiSpot'], 'KI findet Bauplatz auch ohne freien Rand')
    check(r['names'], 'Spielernamen sind eindeutig')
    check(r['modeReset'], 'Abriss-Modus wird beim Laden zurückgesetzt')
    check(r['hidden'] and r['radar'] and not errs, f"Monitoring-Zentrale zeigt Gegner im Nebel auf der Minikarte {r['hidden']}/{r['radar']} {errs[:2]}")
    pg.close()

    print('4) KI greift an (1 gegen 1, mittel)')
    for agg, limit in [(1, 5.0), (2, 3.5), (3, 2.5)]:
        pg, errs = new_page(b, 31 + agg * 7)
        start(pg, 0, 0, agg=agg, diff=1)
        t = pg.evaluate("""() => {
          let first = null; const oh = hurt;
          window.hurt = (e, raw, mult, team, src) => { if (e.team === P && first === null && foe(team, P)) first = G.time; oh(e, raw, mult, team, src); };
          for (let step = 0; step < 60*60*8 && first === null; step++) { __bot(step); update(1/60); if (G.over) break; }
          return first === null ? 999 : first / 60;
        }""")
        check(t <= limit and not errs, f"KI-Verhalten {['Ruhig','Normal','Aggressiv','Ansturm'][agg]}: erster Treffer nach {t:.1f} min (Grenze {limit})")
        pg.close()

    print('5) Handy (Pixel 7 quer, Touch)')
    ctx = b.new_context(**p.devices['Pixel 7 landscape']); pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('file://' + PATH); pg.wait_for_timeout(400)
    pg.tap('#btnStart'); pg.wait_for_timeout(400)
    cdp = ctx.new_cdp_session(pg)
    def touch(typ, pts): cdp.send('Input.dispatchTouchEvent', {'type': typ, 'touchPoints': [{'x': x, 'y': y, 'id': i} for i, (x, y) in enumerate(pts)]})
    st = pg.evaluate("() => ({touch: TOUCH, bar: getComputedStyle(document.getElementById('actbar')).display, side: document.getElementById('side').offsetWidth})")
    check(st['touch'] and st['bar'] == 'flex' and st['side'] < 200, f"Touch erkannt, Aktionsleiste sichtbar, kompakte Seitenleiste {st}")
    pg.tap('#pan-base .bb >> nth=0'); pg.evaluate("() => { for (let s = 0; s < 60*7; s++) update(1/60); }")
    pg.tap('#pan-base .bb >> nth=0'); pg.wait_for_timeout(100)
    pl = pg.evaluate("() => { const hq = G.ents.find(b => b.team === P && b.t === 'hq'); const r = cv.getBoundingClientRect(); for (let rr = 2; rr < 10; rr++) for (let y = hq.ty - rr; y <= hq.ty + rr; y++) for (let x = hq.tx - rr; x <= hq.tx + rr; x++) if (canPlace(P, 'usv', x, y, 0)) { const q=w2c((x+1)*TILE,(y+1)*TILE); return [q.x + r.left, q.y + r.top]; } }")
    touch('touchStart', [tuple(pl)]); touch('touchEnd', []); pg.wait_for_timeout(100)
    check(pg.evaluate("() => G.ents.some(e => e.team === P && e.t === 'usv')"), 'Gebäude per Antippen gebaut und platziert')
    u = pg.evaluate("() => { const r = cv.getBoundingClientRect(); const u = G.ents.find(e => e.team === P && e.t === 'junior'); const q=w2c(u.x,u.y,9); return [u.id, q.x + r.left, q.y + r.top]; }")
    touch('touchStart', [(u[1], u[2])]); touch('touchEnd', []); pg.wait_for_timeout(450)
    touch('touchStart', [(u[1] + 120, u[2] - 50)]); touch('touchEnd', []); pg.wait_for_timeout(100)
    check(pg.evaluate(f"() => SEL.has({u[0]}) && !!EM.get({u[0]}).ord"), 'Einheit antippen und per Antippen bewegen')
    c0 = pg.evaluate("() => cam.x")
    touch('touchStart', [(400, 200)])
    for k in range(1, 8): touch('touchMove', [(400 - k*25, 200)])
    touch('touchEnd', [])
    check(pg.evaluate("() => cam.x") != c0, 'Karte mit einem Finger verschieben')
    z0 = pg.evaluate("() => ZOOM")
    touch('touchStart', [(350, 200), (450, 200)])
    for k in range(1, 8): touch('touchMove', [(350 - k*10, 200), (450 + k*10, 200)])
    touch('touchEnd', [])
    check(pg.evaluate("() => ZOOM") > z0, 'Zwei-Finger-Zoom')
    pg.set_viewport_size({'width': 412, 'height': 915}); pg.wait_for_timeout(200)
    check(pg.evaluate("() => getComputedStyle(document.getElementById('rotate')).display") == 'flex' and not errs, f'Hochformat-Hinweis, keine JS-Fehler {errs[:2]}')
    ctx.close()

    b.close()

print()
if fails:
    print(f'❌ {len(fails)} Prüfung(en) fehlgeschlagen')
    sys.exit(1)
print('✅ Alles grün')
