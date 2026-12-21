# Genera las 10 láminas del carrusel «7 alimentos que tu corazón te agradece».
# Uso: python3 generar.py  → crea html/ y png/ junto a este archivo (requiere Node + Playwright).
import pathlib, subprocess

BASE = pathlib.Path(__file__).resolve().parent
FOTOS = BASE / "fotos"
HTML = BASE / "html"; HTML.mkdir(exist_ok=True)
PNG = BASE / "png"; PNG.mkdir(exist_ok=True)
TEMA = "7 ALIMENTOS · TU CORAZÓN"
TOTAL = 10

def img(n): return (FOTOS / n).as_uri()

ICON = {
 "lupa": '<svg viewBox="0 0 24 24"><circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5 21 21"/><path d="M8 10.5h5M10.5 8v5"/></svg>',
 "plato": '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="4.5"/><path d="M2 4v5a2 2 0 0 0 2 2V20M4 4v4M22 4c-1.7 0-2.5 2-2.5 4.5S21 12 22 12v8"/></svg>',
 "ojo": '<svg viewBox="0 0 24 24"><path d="M12 3 2.5 20h19z"/><path d="M12 10v4.5M12 17.2v.3"/></svg>',
 "cambio": '<svg viewBox="0 0 24 24"><path d="M4 8h14l-3.5-3.5M20 16H6l3.5 3.5"/></svg>',
 "cal": '<svg viewBox="0 0 24 24"><rect x="3.5" y="5" width="17" height="15" rx="2.5"/><path d="M3.5 10h17M8 3v4M16 3v4M8.5 14.5l2 2 4-4"/></svg>',
 "pastilla": '<svg viewBox="0 0 24 24"><rect x="2.8" y="8.2" width="18.4" height="7.6" rx="3.8" transform="rotate(-35 12 12)"/><path d="M9.2 8.1l5.6 7.8"/></svg>',
 "corazon": '<svg viewBox="0 0 24 24"><path d="M12 20s-7.5-4.6-9-9.6C2 6.9 4.4 4.5 7.2 4.5c1.9 0 3.6 1.1 4.8 2.8 1.2-1.7 2.9-2.8 4.8-2.8 2.8 0 5.2 2.4 4.2 5.9-1.5 5-9 9.6-9 9.6z"/><path d="M5 12h3.5l1.5-3 2.5 5.5 1.5-2.5H19"/></svg>',
 "guardar": '<svg viewBox="0 0 24 24"><path d="M6 3.5h12v17l-6-4-6 4z"/></svg>',
 "enviar": '<svg viewBox="0 0 24 24"><path d="M21 3 10 14M21 3l-7 18-4-7-7-4z"/></svg>',
 "chat": '<svg viewBox="0 0 24 24"><path d="M4 5h16v11H9l-5 4z"/><path d="M8 9.5h8M8 12.5h5"/></svg>',
}

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,600;0,700;1,600;1,700&family=Cinzel:wght@500;600;700&family=Poppins:wght@400;500;600;700&display=block');
*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;height:1350px;overflow:hidden;font-family:Poppins,sans-serif;color:#3E1640;
 background:radial-gradient(circle at 92% 96%,rgba(194,128,111,.16),transparent 38%),linear-gradient(180deg,#FFFCFA 0%,#FBF3F1 60%,#F6E9E7 100%)}
.s{position:relative;width:1080px;height:1350px}
.top{position:absolute;top:44px;left:60px;right:60px;display:flex;justify-content:space-between;z-index:5}
.pill{font-family:Cinzel;font-weight:600;font-size:21px;letter-spacing:.14em;color:#6A2A68;background:rgba(255,255,255,.9);
 padding:12px 24px;border-radius:40px;box-shadow:0 6px 20px rgba(62,22,64,.12)}
.num{font-family:Poppins;font-weight:600;letter-spacing:.06em;color:#fff;background:linear-gradient(135deg,#6A2A68,#3E1640)}
.foot{position:absolute;bottom:40px;left:72px;right:72px;display:flex;justify-content:space-between;align-items:center;
 font-family:Cinzel;font-size:20px;letter-spacing:.16em;color:#6A2A68;font-weight:600}
.foot .sw{font-family:Poppins;letter-spacing:.04em;font-size:22px;color:#B06F66;font-weight:600}
.foot .sep{width:44px;height:2px;background:#C2806F;display:inline-block;vertical-align:middle;margin:0 14px}
.label{font-family:Cinzel;font-weight:700;font-size:23px;letter-spacing:.16em;color:#B06F66;display:flex;align-items:center;gap:16px}
.label:before{content:"";width:46px;height:2px;background:#C2806F}
h1,h2,.big{font-variant-numeric:lining-nums;font-feature-settings:'lnum' 1}
h1,h2{font-family:'Cormorant Garamond',serif;font-weight:700;color:#3E1640;line-height:1.02}
em{font-style:italic;color:#B06F66}
.ic{width:62px;height:62px;border-radius:50%;flex-shrink:0;display:flex;align-items:center;justify-content:center;
 background:linear-gradient(135deg,#C2806F,#6A2A68)}
.ic svg{width:32px;height:32px;fill:none;stroke:#fff;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round;flex-shrink:0}
/* Lámina de alimento */
.photo{position:absolute;top:0;left:0;width:1080px;height:400px;overflow:hidden}
.photo img{width:100%;height:100%;object-fit:cover}
.photo:after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(62,22,64,.10) 0%,rgba(62,22,64,0) 28%,rgba(255,252,250,0) 70%,#FFFCFA 100%)}
.big{position:absolute;top:290px;left:60px;width:140px;height:140px;border-radius:50%;z-index:4;
 background:linear-gradient(135deg,#6A2A68,#3E1640);border:6px solid #fff;box-shadow:0 14px 34px rgba(62,22,64,.3);
 display:flex;align-items:center;justify-content:center;font-family:'Cormorant Garamond';font-weight:700;font-size:90px;color:#F3D3C8;padding-bottom:8px}
.tag{position:absolute;top:358px;left:222px;z-index:4;font-family:Cinzel;font-weight:700;font-size:26px;letter-spacing:.12em;color:#3E1640;
 background:#fff;padding:14px 26px;border-radius:40px;box-shadow:0 8px 24px rgba(62,22,64,.14)}
.body{position:absolute;top:456px;left:72px;right:72px}
.body h2{font-size:90px;margin-bottom:24px}
.row{display:flex;gap:24px;align-items:flex-start;background:#fff;border-radius:28px;padding:24px 30px;margin-bottom:16px;
 box-shadow:0 10px 30px rgba(62,22,64,.08)}
.row .k{font-family:Cinzel;font-weight:700;font-size:21px;letter-spacing:.14em;color:#B06F66;margin-bottom:6px}
.row p{font-size:34px;line-height:1.34;color:#4A2E4A}
.row b{color:#6A2A68;font-weight:600}
.row.soft{background:linear-gradient(90deg,#F7E4DF,#F1E0EE)}
.src{font-size:21px;color:#8A6F86;margin-top:4px;letter-spacing:.01em}
.ojo{display:flex;gap:12px;align-items:flex-start;font-size:25px;line-height:1.3;color:#6A2A68;margin-top:12px}
.ojo.fuerte{background:#fff;border:2px solid #C2806F;border-radius:18px;padding:14px 18px;font-weight:500}
.ojo.fuerte b{color:#B06F66}
.ojo svg{width:28px;height:28px;margin-top:2px;fill:none;stroke:#B06F66;stroke-width:2;stroke-linecap:round;flex-shrink:0}
"""

def page(inner, n):
    return f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="s">
<div class="top"><div class="pill">{TEMA}</div><div class="pill num">{n:02d} / {TOTAL}</div></div>
{inner}
<div class="foot"><div>Dra. Jahzeel Valero<span class="sep"></span>Cardiología</div><div class="sw">{'Desliza →' if n<TOTAL else '@drajahzeelvalero'}</div></div>
</div></body></html>"""

ALIMENTOS = [
 dict(f="aceite.jpg", pos="center 60%", tag="ACEITE DE OLIVA EXTRA VIRGEN",
      h='El oro líquido<br>de tu <em>cocina</em>',
      ciencia='En 7.447 personas, la dieta mediterránea con este aceite redujo <b>~30 % los infartos, ACV y muertes cardiovasculares.</b>',
      src='Estudio PREDIMED · NEJM, 2018',
      como='<b>En lugar de</b> mantequilla o margarina: en crudo, sobre ensaladas, la arepa o el pan.', ojo=None),
 dict(f="nueces.jpg", pos="center 45%", tag="NUECES, ALMENDRAS Y MANÍ",
      h='Un puñado al día,<br><em>un gran gesto</em>',
      ciencia='En más de 210.000 personas, comerlos <b>5 veces por semana</b> se asoció a <b>~14 % menos enfermedad cardiovascular.</b>',
      src='Harvard · JACC, 2017',
      como='Un puñado (30 g) <b>natural, sin sal ni azúcar.</b> El maní tostado sin sal también cuenta.', ojo=None),
 dict(f="sardina.jpg", pos="center 50%", tag="PESCADO AZUL",
      h='La sardina también<br><em>es de lujo</em>',
      ciencia='Comer pescado <b>2 veces por semana</b> se asocia a <b>menos muerte de causa cardíaca</b>, gracias a sus omega‑3.',
      src='Recomendación de la American Heart Association · 2018',
      como='Sardina, jurel, atún o salmón: <b>al horno, a la plancha o guisado.</b> Frito no suma igual.',
      ojo='¿Enlatada? Escúrrela y prefiérela en agua: tiene menos sal.'),
 dict(f="caraota.jpg", pos="center 55%", tag="CARAOTAS Y OTROS GRANOS",
      h='Nuestras caraotas:<br><em>fibra que cuida</em>',
      ciencia='Una porción diaria de granos <b>bajó el colesterol LDL («malo») cerca de un 5 %</b> en estudios controlados.',
      src='Metaanálisis de 26 ensayos · CMAJ, 2014',
      como='Caraotas, lentejas, frijoles o garbanzos: <b>¾ de taza cocida</b>, varias veces por semana.',
      ojo='Mejor sin tocino ni chorizo en el guiso.'),
 dict(f="avena.jpg", pos="center 50%", tag="AVENA EN HOJUELAS",
      h='Un desayuno que<br><em>baja tu colesterol</em>',
      ciencia='Su fibra (betaglucano), en <b>3 g al día</b>, baja el <b>colesterol LDL de forma modesta pero real <span style="white-space:nowrap">(~4–5 %)</span>.</b>',
      src='Metaanálisis de 58 ensayos · Br J Nutr, 2016',
      como='<b>¾ de taza de hojuelas al día</b>, repartida: en el desayuno, batidos o la masa de la arepa.',
      ojo='Evita la instantánea con azúcar.'),
 dict(f="aguacate.jpg", pos="center 62%", tag="AGUACATE",
      h='El truco: que<br><em>reemplace</em>',
      ciencia='En 110.000 personas por 30 años, <b>2 porciones a la semana</b> se asociaron a <b>16 % menos enfermedad cardiovascular.</b>',
      src='Harvard · JAHA, 2022',
      como='<b>½ aguacate</b> en lugar de mantequilla, queso amarillo o embutidos.',
      ojo='¿Enfermedad renal? Consúltalo por el potasio.'),
 dict(f="hojas.jpg", pos="center 45%", tag="HOJAS VERDES",
      h='Lo verde también<br><em>cuida tu tensión</em>',
      ciencia='En 53.000 personas por 23 años, <b>1 taza diaria</b> se asoció a <b>~2,5 mmHg menos de tensión</b> y menor riesgo cardiovascular.',
      src='Estudio danés · Eur J Epidemiol, 2021',
      como='Espinaca, acelga, lechuga, berro o rúcula: <b>en ensalada, sopa o revoltillo.</b>',
      ojo='<b>¿Tomas warfarina? Cuidado con ellas:</b> su vitamina K puede hacer que el medicamento pierda su efecto. Habla con tu médico.', fuerte=True),
]

def food(i, a):
    ojo = f'<div class="ojo{" fuerte" if a.get("fuerte") else ""}">{ICON["ojo"]}<span>{a["ojo"]}</span></div>' if a["ojo"] else ""
    inner = f"""
<div class="photo"><img src="{img(a['f'])}" style="object-position:{a['pos']}"></div>
<div class="big">{i}</div><div class="tag">{a['tag']}</div>
<div class="body"><h2>{a['h']}</h2>
 <div class="row"><div class="ic">{ICON['lupa']}</div><div><div class="k">LO QUE DICE LA CIENCIA</div><p>{a['ciencia']}</p><div class="src">{a['src']}</div></div></div>
 <div class="row soft"><div class="ic">{ICON['plato']}</div><div><div class="k">CÓMO SUMARLO</div><p>{a['como']}</p>{ojo}</div></div>
</div>"""
    return page(inner, i + 2)

PORTADA = f"""
<style>
.mosaic{{position:absolute;top:0;left:0;width:1080px;height:640px;display:grid;grid-template-columns:repeat(4,1fr);grid-template-rows:1fr 1fr;gap:8px}}
.mosaic div{{background-size:cover;background-position:center}}
.mosaic .w{{grid-column:span 2}}
.fade{{position:absolute;top:0;left:0;width:1080px;height:660px;background:linear-gradient(180deg,rgba(62,22,64,.12) 0%,rgba(255,252,250,0) 35%,rgba(255,252,250,0) 66%,#FFFCFA 97%)}}
.cv{{position:absolute;top:620px;left:72px;right:72px}}
.cv h1{{font-size:112px;line-height:.95;letter-spacing:-.01em}}
.cv h1 .n{{font-size:170px;color:#6A2A68;vertical-align:-8px;margin-right:6px}}
.cv .sub{{font-size:33px;line-height:1.4;color:#5A3F58;margin-top:30px;max-width:640px}}
.cv .sub b{{color:#6A2A68;font-weight:600}}
.cv .rem{{font-family:'Cormorant Garamond';font-style:italic;font-weight:700;font-size:40px;color:#B06F66;margin-top:18px}}
.sticker{{position:absolute;top:580px;right:66px;transform:rotate(6deg);background:linear-gradient(135deg,#C2806F,#B06F66);color:#fff;
 font-family:Cinzel;font-weight:700;font-size:22px;letter-spacing:.12em;padding:16px 26px;border-radius:14px;box-shadow:0 12px 28px rgba(176,111,102,.4);z-index:6}}
.dra{{position:absolute;right:58px;bottom:110px;width:250px;height:250px;border-radius:50%;border:8px solid #fff;overflow:hidden;
 box-shadow:0 16px 40px rgba(62,22,64,.25);background:#fff}}
.dra img{{width:100%;height:100%;object-fit:cover;transform:scale(1.12)}}
.badge{{position:absolute;right:250px;bottom:118px;transform:rotate(-8deg);background:#fff;color:#6A2A68;font-family:Cinzel;font-weight:700;
 font-size:18px;letter-spacing:.12em;padding:12px 20px;border-radius:30px;box-shadow:0 8px 22px rgba(62,22,64,.16);z-index:6}}
</style>
<div class="mosaic">
 <div class="w" style="background-image:url('{img('aguacate.jpg')}');background-position:center 62%"></div>
 <div style="background-image:url('{img('sardina.jpg')}')"></div>
 <div style="background-image:url('{img('aceite.jpg')}');background-position:center 60%"></div>
 <div style="background-image:url('{img('caraota.jpg')}')"></div>
 <div style="background-image:url('{img('nueces.jpg')}')"></div>
 <div style="background-image:url('{img('avena.jpg')}')"></div>
 <div style="background-image:url('{img('hojas.jpg')}')"></div>
</div><div class="fade"></div>
<div class="sticker">CON EVIDENCIA ✓</div>
<div class="cv">
 <div class="label">CORAZÓN SANO EN TU MESA</div>
 <h1 style="margin-top:22px"><span class="n">7</span>alimentos que<br>tu corazón<br><em>te agradece</em></h1>
 <div class="sub">No son milagros: son <b>aliados</b> que la ciencia ha estudiado.</div>
 <div class="rem">Y casi todos ya están en tu cocina.</div>
</div>
<div class="badge">GUÁRDALO ♡</div>
<div class="dra"><img src="{img('dra.png')}"></div>
"""

INTRO = f"""
<style>
.strip{{position:absolute;top:130px;left:72px;right:72px;display:flex;gap:16px}}
.strip div{{flex:1;height:220px;border-radius:30px;background-size:cover;background-position:center;box-shadow:0 12px 30px rgba(62,22,64,.14)}}
.in{{position:absolute;top:400px;left:72px;right:72px}}
.in h2{{font-size:96px;margin:24px 0 40px}}
.in .row p{{font-size:34px}}
.in .row{{padding:26px 30px;align-items:center}}
</style>
<div class="strip">
 <div style="background-image:url('{img('caraota.jpg')}')"></div>
 <div style="background-image:url('{img('aguacate.jpg')}');background-position:center 62%"></div>
 <div style="background-image:url('{img('sardina.jpg')}')"></div>
</div>
<div class="in">
 <div class="label">ANTES DE EMPEZAR</div>
 <h2>Ningún alimento es <em>mágico</em>…<br>pero sí hay aliados.</h2>
 <div class="row"><div class="ic">{ICON['cambio']}</div><p><b>Cambia, no sumes:</b> que reemplacen frituras, embutidos y mantequilla.</p></div>
 <div class="row"><div class="ic">{ICON['cal']}</div><p><b>Cuenta la constancia:</b> lo que comes casi todos los días.</p></div>
 <div class="row soft"><div class="ic">{ICON['pastilla']}</div><p><b>Acompañan tu tratamiento,</b> nunca lo reemplazan.</p></div>
</div>
"""

CIERRE = f"""
<style>
.ph{{position:absolute;top:0;left:0;width:1080px;height:300px;overflow:hidden}}
.ph img{{width:100%;height:100%;object-fit:cover;object-position:center 40%}}
.ph:after{{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(62,22,64,.12),rgba(255,252,250,0) 40%,#FFFCFA 100%)}}
.cl{{position:absolute;top:290px;left:72px;right:72px}}
.cl h2{{font-size:96px;margin:22px 0 24px}}
.cl .lead{{font-size:35px;line-height:1.42;color:#5A3F58;margin-bottom:30px}}
.cl .lead b{{color:#6A2A68;font-weight:600}}
.ctas{{display:flex;gap:16px;margin-top:10px}}
.cta{{flex:1;background:#fff;border-radius:26px;padding:26px 18px;text-align:center;box-shadow:0 10px 28px rgba(62,22,64,.09)}}
.cta .ic{{margin:0 auto 12px}}
.cta p{{font-size:26px;line-height:1.3;color:#4A2E4A}}
.cta b{{color:#6A2A68;display:block;font-size:29px;margin-bottom:2px}}
.aviso{{margin:20px 0 0;align-items:center;padding:20px 28px}}
.aviso p{{font-size:31px}}
.final{{margin-top:18px;background:linear-gradient(90deg,#6A2A68,#3E1640);border-radius:26px;padding:24px 32px;color:#fff;display:flex;gap:20px;align-items:center}}
.final .t{{font-family:'Cormorant Garamond';font-weight:700;font-size:40px;line-height:1.1}}
.final .t em{{color:#F0C4B6}}
.final .ic{{background:rgba(255,255,255,.14)}}
</style>
<div class="ph"><img src="{img('mesa.jpg')}"></div>
<div class="cl">
 <div class="label">TU RETO DE ESTA SEMANA</div>
 <h2>No son los 7 mañana.<br><em>Empieza con uno.</em></h2>
 <div class="lead"><b>Incorpóralos en tu cocina</b> y verás su efecto en tu corazón. Lo que cuenta es la constancia.</div>
 <div class="ctas">
  <div class="cta"><div class="ic">{ICON['chat']}</div><p><b>Comenta</b>el número que ya comes</p></div>
  <div class="cta"><div class="ic">{ICON['guardar']}</div><p><b>Guárdalo</b>para tu próxima compra</p></div>
  <div class="cta"><div class="ic">{ICON['enviar']}</div><p><b>Envíalo</b>a quien cocina en casa</p></div>
 </div>
 <div class="row soft aviso"><div class="ic">{ICON['pastilla']}</div><p><b>No reemplazan los medicamentos</b> que te indicó tu médico.</p></div>
 <div class="final"><div class="ic">{ICON['corazon']}</div><div class="t">Sígueme para cuidar tu corazón<br><em>sin miedo y con ciencia.</em></div></div>
</div>
"""

SLIDES = [page(PORTADA, 1), page(INTRO, 2)] + [food(i + 1, a) for i, a in enumerate(ALIMENTOS)] + [page(CIERRE, 10)]

for i, h in enumerate(SLIDES, 1):
    (HTML / f"lamina-{i:02d}.html").write_text(h, encoding="utf-8")
# Capturas con Playwright (Node): render.js
subprocess.run(["node", str(BASE / "render.js")], check=True)
