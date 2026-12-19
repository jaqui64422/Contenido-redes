"""Genera las portadas de reel (1080x1920) de la serie «Pruébalo en casa» y de la regla 3-2-1.

Uso: python3 generar.py && node renderizar.js  → escribe los HTML y los PNG en esta carpeta.
"""
from pathlib import Path

AQUI = Path(__file__).parent

BASE_CSS = """
*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;height:1920px;overflow:hidden}
.c{position:relative;width:1080px;height:1920px;overflow:hidden;
 background:radial-gradient(1100px 900px at 85% 8%,#F3E3EC 0%,rgba(243,227,236,0) 60%),
            radial-gradient(900px 800px at 0% 95%,#F6E4DC 0%,rgba(246,228,220,0) 60%),#FBF6F3;
 font-family:Poppins,sans-serif;color:#3E1640}
.serie{position:absolute;top:262px;left:50%;transform:translateX(-50%);display:flex;align-items:center;gap:18px;white-space:nowrap}
.serie .casa{width:44px;height:44px;flex-shrink:0}
.serie .txt{font-family:Cinzel;font-weight:700;font-size:28px;letter-spacing:.28em;color:#6A2A68}
.serie .ep{font-family:Poppins;font-weight:600;font-size:22px;letter-spacing:.08em;color:#fff;
 background:linear-gradient(135deg,#C98A78,#A9645B);padding:7px 18px;border-radius:30px}
.serie .txt2{font-family:Cinzel;font-weight:500;font-size:26px;letter-spacing:.3em;color:#B06F66}
.serie .ln{width:60px;height:2px;background:#C2806F}
h1{position:absolute;top:350px;left:0;right:0;text-align:center;
 font-family:'Cormorant Garamond';font-weight:700;line-height:.92;
 background:linear-gradient(180deg,#6A2A68,#3E1640);-webkit-background-clip:text;color:transparent;padding:0 40px}
h1 em{font-variant-numeric:lining-nums;font-style:italic;font-weight:700;background:linear-gradient(180deg,#C98A78,#A9645B);-webkit-background-clip:text;color:transparent}
.sub{position:absolute;left:0;right:0;text-align:center;font-size:44px;font-weight:500;line-height:1.3;color:#4A2148}
.sub b{font-weight:600;color:#B06F66}
.sticker{position:absolute;transform:rotate(8deg);
 background:linear-gradient(135deg,#6A2A68,#3E1640);color:#fff;font-weight:600;font-size:26px;
 padding:14px 26px;border-radius:40px;box-shadow:0 10px 24px rgba(62,22,64,.28);white-space:nowrap}
.card{position:absolute;top:900px;left:120px;width:510px;height:560px;border-radius:56px;
 background:linear-gradient(160deg,#FFFFFF,#F1E6EC);box-shadow:0 30px 60px rgba(62,22,64,.18),inset 0 0 0 3px #E8D6E0;overflow:hidden}
.tag{position:absolute;font-weight:600;font-size:30px;padding:12px 24px;border-radius:16px;background:#fff;
 box-shadow:0 10px 26px rgba(62,22,64,.14);color:#6A2A68;white-space:nowrap}
.tag span{color:#B06F66}
.t1{top:1015px;left:665px;transform:rotate(-5deg)}
.t2{top:1170px;left:665px;transform:rotate(4deg)}
.foto2{position:absolute;top:1278px;right:60px;width:355px;height:355px;filter:drop-shadow(0 18px 30px rgba(62,22,64,.22))}
.flecha{position:absolute;top:1400px;left:445px}
.badge{position:absolute;top:1505px;left:150px;transform:rotate(-6deg);
 border:3px dashed #C2806F;color:#B06F66;font-family:'Cormorant Garamond';font-style:italic;font-weight:700;font-size:46px;
 padding:8px 30px;border-radius:50px;background:rgba(255,255,255,.75);white-space:nowrap}
.pie{position:absolute;top:1660px;left:0;right:0;text-align:center;font-family:Cinzel;font-weight:500;font-size:24px;letter-spacing:.35em;color:#6A2A68}
.pie i{display:block;font-family:'Cormorant Garamond';font-style:italic;font-weight:600;font-size:32px;letter-spacing:.02em;color:#B06F66;margin-top:8px}
"""

CASA = """<svg class="casa" viewBox="0 0 48 48"><defs><linearGradient id="gc" x1="0" y1="0" x2="1" y2="1">
<stop offset="0" stop-color="#C98A78"/><stop offset="1" stop-color="#A9645B"/></linearGradient></defs>
<path d="M6 22 L24 7 L42 22" fill="none" stroke="url(#gc)" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>
<path d="M11 19 V40 H37 V19" fill="none" stroke="#6A2A68" stroke-width="3.5" stroke-linejoin="round"/>
<path d="M24 35 s-7-4.3-7-9 c0-2.4 1.8-4 3.8-4 1.4 0 2.4.8 3.2 1.8 .8-1 1.8-1.8 3.2-1.8 2 0 3.8 1.6 3.8 4 0 4.7-7 9-7 9z" fill="url(#gc)"/></svg>"""

FLECHA = """<svg class="flecha" width="240" height="150" viewBox="0 0 240 150">
 <path d="M10 125 C 80 130, 150 110, 215 60" fill="none" stroke="#C2806F" stroke-width="5" stroke-dasharray="4 14" stroke-linecap="round"/>
 <path d="M188 58 L220 55 L212 86" fill="none" stroke="#C2806F" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></svg>"""

PIE = '<div class="pie">DRA. JAHZEEL VALERO · CARDIÓLOGA<i>Sin miedo y con ciencia</i></div>'


def serie(ep):
    return f'<div class="serie">{CASA}<span class="txt">PRUÉBALO EN CASA</span><span class="ep">EP. {ep}</span></div>'


def pagina(css, cuerpo):
    return f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,700;1,600;1,700&family=Cinzel:wght@500;700&family=Poppins:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>{BASE_CSS}{css}</style></head><body><div class="c">{cuerpo}</div></body></html>"""


# ---------- EP. 01 · Piernas ----------
piernas = pagina("""
h1{font-size:168px}
.sub{top:775px}
.sticker{top:680px;left:50%;transform:translateX(-50%) rotate(-3deg)}
.ring{position:absolute;top:70px;left:50%;transform:translateX(-50%);width:330px;height:330px}
.cifra{position:absolute;top:120px;left:0;right:0;text-align:center;font-weight:700;font-size:150px;color:#3E1640;letter-spacing:-4px}
.seg{position:absolute;top:300px;left:0;right:0;text-align:center;font-family:Cinzel;font-size:24px;letter-spacing:.3em;color:#9C7A93}
.dedo{position:absolute;bottom:38px;left:0;right:0;text-align:center;font-weight:600;font-size:30px;color:#6A2A68}
.dedo span{color:#B06F66}
""", f"""
{serie('01')}
<div class="sticker">Hazlo ahora 👇</div>
<h1>¿Te queda<br>el <em>hoyito?</em></h1>
<div class="sub">Aprieta tu tobillo<br><b>5 segundos y suelta</b></div>
<div class="card">
 <svg class="ring" viewBox="0 0 330 330">
  <defs><linearGradient id="gr" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#C98A78"/><stop offset="1" stop-color="#6A2A68"/></linearGradient></defs>
  <circle cx="165" cy="165" r="145" fill="none" stroke="#EADBE3" stroke-width="22"/>
  <circle cx="165" cy="165" r="145" fill="none" stroke="url(#gr)" stroke-width="22" stroke-linecap="round"
   stroke-dasharray="911" stroke-dashoffset="182" transform="rotate(-90 165 165)"/>
 </svg>
 <div class="cifra">5</div>
 <div class="seg">SEGUNDOS</div>
 <div class="dedo">👍 Pulgar en el tobillo <span>· suelta</span></div>
</div>
<div class="tag t1">👆 Aprieta…</div>
<div class="tag t2">…<span>¿quedó la marca?</span></div>
{FLECHA}
<img class="foto2" src="foto.png">
<div class="badge">Te lo explico</div>
{PIE}
""")

# ---------- EP. 02 · Pulso ----------
pulso = pagina("""
h1{font-size:160px}
.sub{top:775px}
.sticker{top:680px;left:50%;transform:translateX(-50%) rotate(-3deg)}
.reloj{position:absolute;top:58px;left:50%;transform:translateX(-50%);width:300px;height:330px}
.tiempo{position:absolute;top:150px;left:0;right:0;text-align:center;font-weight:700;font-size:96px;color:#3E1640;letter-spacing:-2px}
.x2{position:absolute;top:268px;left:0;right:0;text-align:center;font-family:Poppins;font-weight:700;font-size:36px;letter-spacing:.05em;color:#B06F66}
.ecg{position:absolute;bottom:40px;left:30px;width:450px;height:90px}
""", f"""
{serie('02')}
<div class="sticker">Cuenta conmigo ⏱️</div>
<h1>Tómate el<br><em>pulso</em> conmigo</h1>
<div class="sub">Lo que tu reloj<br><b>no te dice</b></div>
<div class="card">
 <svg class="reloj" viewBox="0 0 300 330">
  <defs><linearGradient id="gp" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#C98A78"/><stop offset="1" stop-color="#6A2A68"/></linearGradient></defs>
  <rect x="125" y="6" width="50" height="26" rx="8" fill="url(#gp)"/>
  <rect x="140" y="28" width="20" height="18" fill="#6A2A68"/>
  <circle cx="150" cy="190" r="132" fill="#fff" stroke="#EADBE3" stroke-width="18"/>
  <circle cx="150" cy="190" r="132" fill="none" stroke="url(#gp)" stroke-width="18" stroke-linecap="round"
   stroke-dasharray="829" stroke-dashoffset="414" transform="rotate(-90 150 190)"/>
 </svg>
 <div class="tiempo">0:30</div>
 <div class="x2">× 2</div>
 <svg class="ecg" viewBox="0 0 450 90"><path d="M0 50 H120 L140 50 L155 15 L172 82 L188 30 L200 50 H300 L318 50 L332 15 L348 82 L362 30 L375 50 H450"
  fill="none" stroke="#C2806F" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/></svg>
</div>
<div class="tag t1">✌️ Dos dedos…</div>
<div class="tag t2">…<span>¿parejo o no?</span></div>
{FLECHA}
<img class="foto2" src="foto.png">
<div class="badge">Hazlo conmigo</div>
{PIE}
""")

# ---------- EP. 03 · Escaleras ----------
escaleras = pagina("""
h1{font-size:172px}
.sub{top:775px}
.sticker{top:680px;left:50%;transform:translateX(-50%) rotate(-3deg)}
.esc{position:absolute;top:40px;left:20px;width:470px;height:480px}
.crono{position:absolute;top:44px;left:44px;background:linear-gradient(135deg,#6A2A68,#3E1640);color:#fff;
 font-weight:700;font-size:54px;padding:12px 28px;border-radius:26px;box-shadow:0 12px 26px rgba(62,22,64,.25)}
""", f"""
{serie('03')}
<div class="sticker">Test de las escaleras 🏃‍♀️</div>
<h1>¿4 pisos<br>en <em>1 minuto?</em></h1>
<div class="sub">Lo que tus escaleras<br><b>dicen de tu corazón</b></div>
<div class="card">
 <svg class="esc" viewBox="0 0 470 480">
  <defs><linearGradient id="ge" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6A2A68"/><stop offset="1" stop-color="#3E1640"/></linearGradient></defs>
  <path d="M40 470 V400 H120 V330 H200 V260 H280 V190 H360 V120 H440 V470 Z" fill="url(#ge)"/>
  <path d="M40 400 H120 M120 330 H200 M200 260 H280 M280 190 H360 M360 120 H440" stroke="#C2806F" stroke-width="6" stroke-linecap="round"/>
  <path d="M70 370 C 150 330, 230 260, 300 180 S 390 90, 405 60" fill="none" stroke="#C2806F" stroke-width="5" stroke-dasharray="3 13" stroke-linecap="round"/>
  <line x1="405" y1="120" x2="405" y2="30" stroke="#B06F66" stroke-width="5" stroke-linecap="round"/>
  <path d="M405 30 L450 45 L405 60 Z" fill="#C2806F"/>
 </svg>
 <div class="crono">⏱️ 1:00</div>
</div>
<div class="tag t1">👟 60 escalones…</div>
<div class="tag t2">…<span>¿cuánto tardas?</span></div>
{FLECHA}
<img class="foto2" src="foto.png">
<div class="badge">Te lo explico</div>
{PIE}
""")

# ---------- Regla 3-2-1 · Navidad ----------
def bola(x, largo, r, color):
    return (f'<line x1="{x}" y1="0" x2="{x}" y2="{largo}" stroke="#C2806F" stroke-width="2"/>'
            f'<rect x="{x-7}" y="{largo-4}" width="14" height="10" rx="2" fill="#C2806F"/>'
            f'<circle cx="{x}" cy="{largo+6+r}" r="{r}" fill="{color}"/>'
            f'<ellipse cx="{x-r*0.35}" cy="{largo+6+r*0.6}" rx="{r*0.22}" ry="{r*0.14}" fill="#fff" opacity=".55"/>')


def copo(x, y, s):
    return (f'<g transform="translate({x} {y}) scale({s})" stroke="#C9A6BF" stroke-width="3" stroke-linecap="round">'
            '<line x1="0" y1="-14" x2="0" y2="14"/><line x1="-12" y1="-7" x2="12" y2="7"/><line x1="-12" y1="7" x2="12" y2="-7"/></g>')


ADORNOS = ('<svg style="position:absolute;top:0;left:0" width="1080" height="420" viewBox="0 0 1080 420">'
           '<defs><linearGradient id="b1" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#8A3C86"/><stop offset="1" stop-color="#3E1640"/></linearGradient>'
           '<linearGradient id="b2" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#E0A796"/><stop offset="1" stop-color="#A9645B"/></linearGradient></defs>'
           + bola(70, 110, 34, "url(#b1)") + bola(150, 60, 24, "url(#b2)") + bola(1000, 95, 30, "url(#b2)")
           + copo(260, 90, 1.2) + copo(850, 60, 1) + copo(930, 210, .8) + copo(40, 250, .8)
           + '</svg>'
           '<svg style="position:absolute;top:150px;right:40px" width="120" height="100" viewBox="0 0 120 100">'
           '<path d="M60 50 C 40 20, 10 30, 5 10 C 25 25, 45 5, 60 50Z" fill="#6A2A68"/>'
           '<path d="M60 50 C 80 20, 110 30, 115 10 C 95 25, 75 5, 60 50Z" fill="#8A3C86"/>'
           '<circle cx="52" cy="58" r="10" fill="#C2806F"/><circle cx="68" cy="60" r="10" fill="#B06F66"/><circle cx="60" cy="72" r="10" fill="#C98A78"/></svg>')

regla = pagina("""
h1{font-size:190px;top:345px}
.sub{top:560px}
.sticker{top:690px;left:50%;transform:translateX(-50%) rotate(-3deg)}
.fila{position:absolute;left:90px;width:580px;height:150px;border-radius:36px;background:#fff;
 box-shadow:0 18px 40px rgba(62,22,64,.14),inset 0 0 0 3px #EEDFE7;display:flex;align-items:center;gap:26px;padding:0 30px}
.fila .n{flex-shrink:0;width:104px;height:104px;border-radius:50%;display:flex;align-items:center;justify-content:center;
 font-family:Poppins;font-weight:700;font-size:64px;color:#fff;background:linear-gradient(135deg,#6A2A68,#3E1640)}
.fila.r2 .n{background:linear-gradient(135deg,#C98A78,#A9645B)}
.fila .tx{font-size:30px;font-weight:600;line-height:1.25;color:#3E1640}
.fila .tx small{display:block;font-size:26px;font-weight:500;color:#9C7A93;margin-top:4px}
.f1{top:840px;transform:rotate(-1.5deg)}.f2{top:1020px;left:120px;transform:rotate(1.2deg)}.f3{top:1200px;transform:rotate(-1deg)}
.foto2{top:1260px}
.flecha{top:1390px}
.badge{top:1440px;left:90px;font-size:42px}
.pie{top:1680px}
""", f"""
{ADORNOS}
<div class="serie"><span class="ln"></span><span class="txt2">Tu tensión en diciembre</span><span class="ln"></span></div>
<h1>La regla <em>3-2-1</em></h1>
<div class="sub">Para disfrutar la Navidad<br><b>con calma y con corazón</b></div>
<div class="sticker">Si eres hipertenso 🎄</div>
<div class="fila f1"><div class="n">3</div><div class="tx">cosas que no se van<br>de vacaciones <span style="font-size:34px">💊👟😴</span></div></div>
<div class="fila f2 r2"><div class="n">2</div><div class="tx">vasos de agua 💧<small>por cada brindis 🥂</small></div></div>
<div class="fila f3"><div class="n">1</div><div class="tx">porción de lo salado<small>hallaca o pan de jamón 😉</small></div></div>
{FLECHA}
<img class="foto2" src="foto.png">
<div class="badge">Mándaselo a tu familia</div>
{PIE}
""")

PORTADAS = {
    "ep01-piernas": piernas,
    "ep02-pulso": pulso,
    "ep03-escaleras": escaleras,
    "regla-3-2-1-diciembre": regla,
}

if __name__ == "__main__":
    for nombre, html in PORTADAS.items():
        (AQUI / f"{nombre}.html").write_text(html, encoding="utf-8")
        print("html", nombre)
    # Renderiza después con: node renderizar.js
