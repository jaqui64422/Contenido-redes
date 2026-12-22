"""Genera las 8 láminas (1080x1350) del carrusel «Quién soy y cómo te ayudo»."""
import pathlib
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from playwright.sync_api import sync_playwright
D = pathlib.Path(__file__).resolve().parent
src = Image.open(D/'../../portadas/reel-sistolica-diastolica/foto.png').convert('RGBA')
# Medallón: aro + cabeza que sobresale, sin los restos del borde
m = Image.new('L', src.size, 0); d = ImageDraw.Draw(m)
d.ellipse((24, 24, 1224, 1190), fill=255)
d.polygon([(400,60),(425,25),(470,0),(585,0),(640,30),(680,70)], fill=255)
m = m.filter(ImageFilter.GaussianBlur(1.5))
med = src.copy(); med.putalpha(ImageChops.multiply(m, src.getchannel('A'))); med.save(D/'medallon.png')
# Primer plano para láminas interiores
src.crop((190, 30, 990, 830)).save(D/'retrato.png')

def ic(p, s=52): return f'<svg width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
HEART='<path d="M12 20s-7-4.4-9-8.8C1.6 8 3.4 4.8 6.7 4.8c2.2 0 3.7 1.2 5.3 3.2 1.6-2 3.1-3.2 5.3-3.2 3.3 0 5.100 3.200 3.700 6.400C19 15.600 12 20 12 20z"/>'
I=dict(
 gauge='<rect x="4" y="3" width="16" height="18" rx="3"/><path d="M7.500 7h9v6h-9zM9 17h6"/>',
 search='<circle cx="10.500" cy="10.500" r="6.500"/><path d="M15.500 15.500 21 21"/>',
 q='<path d="M4 4h16v12h-9l-5 4v-4H4z"/><path d="M10 8.300a2 2 0 1 1 2.800 1.800c-.6.3-.8.6-.8 1.200M12 13.400v.1"/>',
 heart=HEART, book='<path d="M12 6c-2-1.500-5-2-9-2v14c4 0 7 .5 9 2 2-1.500 5-2 9-2V4c-4 0-7 .5-9 2zM12 6v14"/>',
 doc='<path d="M6 3h9l4 4v14H6z"/><path d="M15 3v4h4M9 12h7M9 16h5"/>',
 bell='<path d="M12 3a6 6 0 0 1 6 6v5l2 3H4l2-3V9a6 6 0 0 1 6-6zM10 20h4"/>',
 food='<path d="M3 12h18a9 9 0 0 1-6 7.500H9A9 9 0 0 1 3 12z"/><path d="M8 9c0-2 1.500-2 1.500-4M13 9c0-2 1.500-2 1.500-4"/>',
 ear='<path d="M4 4h16v12h-9l-5 4v-4H4z"/><path d="M8 8.500h8M8 12h5"/>',
 pulse='<path d="M2 12h5l2-6 4 13 3-7h6"/>',
 pill='<rect x="2.500" y="8" width="19" height="8" rx="4"/><path d="M12 8v8"/>',
 pin='<path d="M12 21s7-6 7-11.500A7 7 0 0 0 5 9.500C5 15 12 21 12 21z"/><circle cx="12" cy="9.500" r="2.500"/>')
def row(icon, html, cls=''): return f'<div class="row {cls}"><div class="ico">{ic(I[icon])}</div><div class="tx">{html}</div></div>'
S=[
('cover','', f'''<div class="serie">Quién soy y cómo te ayudo</div>
<h1 class="big">¿Te asusta<br>tu tensión?</h1><div class="lead"><em>Llegaste al lugar correcto</em></div>
<img class="med" src="medallon.png"><div class="sticker">Empieza aquí {ic(HEART,34)}</div>'''),
('mid','Te entiendo','<h1>Quizás te <em>ha pasado</em></h1>'
 +row('gauge','Te mides la tensión, sale alta y <b>te asustas.</b>')+row('search','Buscas en internet y te asustas <b>todavía más.</b>')
 +row('q','Sales de la consulta con dudas que <b>no te atreviste a preguntar.</b>')+'<p class="fin">Si te suena, este espacio es para ti.</p>'),
('mid','Quién soy','''<div class="two"><img class="ret" src="retrato.png"><div class="yr"><b>18</b><span>años cuidando<br>corazones</span></div></div>
<h1>Soy la Dra.<br><em>Jahzeel Valero</em></h1><p>Soy cardióloga, y en estos años algo me ha quedado claro:</p>
<div class="quote">Cuando entiendes lo que te pasa,<br><em>el miedo baja.</em></div>'''),
('mid','En qué creo','<h1>Sin miedo<br><em>y con ciencia</em></h1>'
 +row('heart','<h2>Sin miedo</h2>Te explico con calma y sin regaños.','tall')+row('book','<h2>Con ciencia</h2>Lo que te cuento tiene estudios detrás.','tall')),
('mid','Qué encuentras aquí','<h1>Aquí vas a <em>aprender a:</em></h1>'
 +row('gauge','Medirte <b>bien la tensión</b>')+row('doc','Entender <b>tus exámenes</b>')+row('bell','Reconocer <b>cuándo ir a la emergencia</b>')
 +row('food','Cuidar tu corazón con <b>comida de verdad, la nuestra</b>')),
('mid','Cómo te ayudo','<h1>Así es <em>mi consulta</em></h1>'
 +row('ear','<b>Escucho</b> tu historia')+row('doc','<b>Reviso</b> tus exámenes')+row('pulse','<b>Evalúo</b> tu corazón')
 +f'<div class="quote">Te vas con un plan claro<br><em>y sin dudas guardadas.</em></div><div class="loc">{ic(I["pin"],40)} San Cristóbal · Caracas</div>'),
('mid','Con cariño, un límite','<h1>Esto te orienta, <em>no reemplaza tu consulta</em></h1>'
 +row('pill','<b>No cambies ni dejes tu tratamiento</b> por algo que viste en redes. Tampoco aquí.','tall')
 +row('bell','Con <b>dolor en el pecho, falta de aire o debilidad de un lado del cuerpo</b>, ve a la emergencia.','tall alert')),
('mid end','','''<img class="ret c" src="retrato.png"><h1>¿Nos <em>acompañamos?</em></h1>
<p>Sígueme y entiende tu corazón, sin miedo.</p>
<div class="quote"><small>Cuéntame en los comentarios:</small>¿Qué es lo que más te preocupa<br><em>de tu tensión?</em></div>
<div class="btns"><span class="btn">Sígueme</span><span class="btn o">Citas: enlace en mi perfil</span></div>''')]
CSS='''*{margin:0;padding:0;box-sizing:border-box}
.c0{position:relative;width:1080px;height:1350px;overflow:hidden;font-family:Poppins;color:#3E1640;
background:radial-gradient(900px 700px at 90% 0,#F1DDE8,transparent 65%),radial-gradient(800px 700px at 0 100%,#F6E1D8,transparent 65%),#FBF6F3}
.num{position:absolute;top:64px;right:80px;background:#fff;color:#6A2A68;font-weight:600;font-size:26px;padding:8px 24px;border-radius:30px}
.eye{position:absolute;top:70px;left:80px;font:600 28px Cinzel;letter-spacing:.14em;color:#9A574F}
.body{position:absolute;inset:150px 80px 145px;display:flex;flex-direction:column;justify-content:center;gap:30px}
h1{font:700 98px/1 'Cormorant Garamond';color:#561F55;margin-bottom:16px}em{font-style:italic;color:#B06F66}
h2{font:700 58px/1.1 'Cormorant Garamond';color:#561F55;margin-bottom:6px}
.quote,.tx,p{text-wrap:balance}
p{font-size:38px;line-height:1.42}b{font-weight:600;color:#6A2A68}
.row{display:flex;align-items:center;gap:32px;background:#fff;border-radius:32px;padding:32px 36px;box-shadow:0 12px 34px #3e164018}
.row.tall{padding:46px 40px}.row.alert{border:3px solid #C2806F}
.ico{flex-shrink:0;width:96px;height:96px;border-radius:50%;display:grid;place-items:center;color:#fff;background:linear-gradient(135deg,#6A2A68,#3E1640)}
.row:nth-of-type(even) .ico{background:linear-gradient(135deg,#C98A78,#A9645B)}
.tx{font-size:37px;line-height:1.35}
.fin{text-align:center;font:italic 700 50px 'Cormorant Garamond';color:#A2605A;margin-top:14px}
.quote{background:linear-gradient(120deg,#F3DFEA,#F8E4DB);border-radius:32px;padding:40px 44px;font:700 58px/1.12 'Cormorant Garamond';color:#561F55}
.quote em{color:#A2605A}.quote small{display:block;font:500 30px Poppins;margin-bottom:12px}
.two{display:flex;align-items:center;gap:56px}.ret{width:430px;height:430px;border-radius:50%;border:10px solid #fff;box-shadow:0 0 0 4px #C2806F,0 20px 44px #3e164030}
.yr b{display:block;font:700 210px/.8 'Cormorant Garamond';font-variant-numeric:lining-nums;color:#B06F66;margin-bottom:26px}.yr span{font-size:40px;line-height:1.3;font-weight:500}
.loc{display:flex;gap:14px;align-items:center;justify-content:center;font-size:36px;font-weight:500;color:#9A574F}
.end .body{align-items:center;text-align:center}.ret.c{width:380px;height:380px}
.btns{display:flex;gap:22px}.btn{background:linear-gradient(135deg,#6A2A68,#3E1640);color:#fff;font-weight:600;font-size:34px;padding:22px 44px;border-radius:50px;border:3px solid #561F55}.btn.o{background:none;color:#561F55}
.serie{position:absolute;top:140px;width:100%;text-align:center;font:600 32px Cinzel;letter-spacing:.12em;color:#9A574F}
.big{position:absolute;top:205px;width:100%;text-align:center;font-size:174px;line-height:.86}
.lead{position:absolute;top:530px;width:100%;text-align:center;font:700 72px 'Cormorant Garamond'}
.med{position:absolute;top:638px;left:235px;width:610px;filter:drop-shadow(0 18px 28px #3e164038)}
.sticker{position:absolute;top:1060px;left:85px;transform:rotate(-7deg);display:flex;gap:12px;align-items:center;background:linear-gradient(135deg,#6A2A68,#3E1640);color:#fff;font-weight:600;font-size:36px;padding:18px 34px;border-radius:50px;box-shadow:0 10px 24px #3e164045}
.pie{position:absolute;bottom:60px;left:80px;right:80px;display:flex;justify-content:space-between;align-items:center;font:600 24px Cinzel;letter-spacing:.1em;color:#6A2A68}.pie i{font:600 28px Poppins;letter-spacing:0;color:#9A574F}'''
F='https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,700;1,700&family=Cinzel:wght@600&family=Poppins:wght@400;500;600&display=block'
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport=dict(width=1080,height=1350))
    for n,(c,e,h) in enumerate(S,1):
        inner=h if c=='cover' else f'<div class="eye">{e}</div><div class="body">{h}</div>'
        t=f'<!DOCTYPE html><meta charset=utf-8><link href="{F}" rel=stylesheet><style>{CSS}</style><div class="c0 {c}">{inner}<div class=num>{n}/8</div><div class=pie><span>Dra. Jahzeel Valero · Cardióloga</span><i>{"Desliza →" if n<8 else ""}</i></div></div>'
        f=D/'_tmp.html'; f.write_text(t); pg.goto(f.as_uri(),wait_until='networkidle'); pg.evaluate('document.fonts.ready')
        print(n,pg.evaluate("[document.fonts.size,[...document.querySelectorAll('.body')].map(x=>[x.scrollHeight,x.clientHeight])]"))
        pg.screenshot(path=D/f'lamina-{n}.png'); f.unlink()
