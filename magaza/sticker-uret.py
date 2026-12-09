#!/usr/bin/env python3
"""İndirme QR'lı baskı stickerı üretir (matbaaya hazır PDF + önizleme PNG).

Kullanım:  python3 magaza/sticker-uret.py           → genel
           python3 magaza/sticker-uret.py hamour    → firmaya özel QR
Önce qr-uret.py çalışmış olmalı (QR SVG'yi oradan alır).
Çıktı (magaza/qr/):
  <ad>-sticker-70x90.pdf  dikey, 70×90 mm kesim + her yanda 2 mm taşma payı (matbaa dosyası)
  <ad>-sticker-60x60.pdf  kare, 60×60 mm kesim + 2 mm taşma payı
  <ad>-sticker-*.png      önizleme (kesim çizgisi kesikli gösterilir; çizgi PDF'te yoktur)
"""
import os, re, sys, subprocess

KOK = os.path.dirname(os.path.abspath(__file__))
firma = re.sub(r'[^a-z0-9_]', '', (sys.argv[1] if len(sys.argv) > 1 else '').lower())
ad = 'fincosto-indir' + ('-' + firma if firma else '')
svg = open(os.path.join(KOK, 'qr', ad + '-qr.svg'), encoding='utf-8').read()
TASMA = 2  # mm

SLOGAN = 'İşletmeniz <span>cebinizde.</span>'
ALT = 'Kasa · Personel · Maliyet'
CTA = 'Okut, indir, yönet.'
ADRES = 'app.fincosto.com'

CSS = '''
* { box-sizing: border-box; margin: 0; }
body { font-family: "Open Sans","Segoe UI",system-ui,sans-serif; background: #fff; }
.tasma { background: #13254A; position: relative; }
.kesim { position: absolute; left: %(t)smm; top: %(t)smm; right: %(t)smm; bottom: %(t)smm; border-radius: 4mm;
  display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; color: #F3F5F9; }
.onizleme .kesim { outline: .3mm dashed #C9A24A; outline-offset: 0; }
.marka { font-weight: 700; letter-spacing: -.2mm; } .marka span, .slogan span { color: #C9A24A; }
.slogan { font-weight: 800; letter-spacing: -.15mm; line-height: 1.1; }
.alt { color: #A9B3C6; letter-spacing: .3mm; }
.qr { background: #fff; border-radius: 3mm; } .qr svg { display: block; width: 100%%; height: auto; }
.cta { font-weight: 700; color: #C9A24A; }
.adres { color: #A9B3C6; letter-spacing: .2mm; }
''' % {'t': TASMA}

def sayfa(g, y, ic, onizleme):
    G, Y = g + 2 * TASMA, y + 2 * TASMA
    return f'''<!doctype html><meta charset="utf-8"><style>@page {{ size: {G}mm {Y}mm; margin: 0 }}{CSS}
.tasma {{ width: {G}mm; height: {Y}mm; }}</style>
<div class="tasma{' onizleme' if onizleme else ''}"><div class="kesim">{ic}</div></div>'''

DIKEY = f'''<p class="marka" style="font-size:7mm">fin<span>costo</span></p>
<p class="slogan" style="font-size:5.4mm;margin-top:2.2mm">{SLOGAN}</p>
<p class="alt" style="font-size:2.5mm;margin-top:1.4mm">{ALT}</p>
<div class="qr" style="width:44mm;padding:2.2mm;margin-top:4mm">{svg}</div>
<p class="cta" style="font-size:4mm;margin-top:3.6mm">{CTA}</p>
<p class="adres" style="font-size:2.4mm;margin-top:1.2mm">{ADRES}</p>'''

KARE = f'''<p class="slogan" style="font-size:4.4mm">{SLOGAN}</p>
<div class="qr" style="width:34mm;padding:1.8mm;margin-top:2.6mm">{svg}</div>
<p class="cta" style="font-size:3.4mm;margin-top:2.4mm">{CTA}</p>
<p class="marka" style="font-size:3mm;margin-top:.8mm">fin<span>costo</span></p>'''

isler = []
for etiket, g, y, ic in (('70x90', 70, 90, DIKEY), ('60x60', 60, 60, KARE)):
    q = os.path.join(KOK, 'qr', f'{ad}-sticker-{etiket}')
    open(q + '.html', 'w', encoding='utf-8').write(sayfa(g, y, ic, False))
    open(q + '-on.html', 'w', encoding='utf-8').write(sayfa(g, y, ic, True))
    isler.append((q, g + 2 * TASMA, y + 2 * TASMA))

js = '''const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const a=JSON.parse(process.argv[1]);
for(const [q,G,Y] of a){const px=mm=>Math.round(mm*96/25.4);
let p=await b.newPage({viewport:{width:px(G),height:px(Y)}});await p.goto('file://'+q+'.html');await p.pdf({path:q+'.pdf',width:G+'mm',height:Y+'mm',printBackground:true});
p=await b.newPage({viewport:{width:px(G),height:px(Y)},deviceScaleFactor:6});await p.goto('file://'+q+'-on.html');await p.screenshot({path:q+'.png'});}
await b.close();})();'''
import json
subprocess.run(['node', '-e', js, json.dumps(isler)], check=True,
               env=dict(os.environ, NODE_PATH=subprocess.run(['npm', 'root', '-g'], capture_output=True, text=True).stdout.strip()))
for q, _, _ in isler:
    os.remove(q + '.html'); os.remove(q + '-on.html')
    print(q + '.pdf', '+ .png')
