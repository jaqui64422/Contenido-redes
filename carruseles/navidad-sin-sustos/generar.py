"""Genera carrusel.html. Uso: python3 generar.py && node render.js"""
import pathlib
AQUI = pathlib.Path(__file__).resolve().parent
N = 10

def fuente(fam, arch, peso, est="normal"):
    return f"@font-face{{font-family:'{fam}';src:url(fuentes/{arch}.woff2);font-weight:{peso};font-style:{est}}}"

CSS = "\n".join([
 fuente("Cormorant","cormorant-garamond-latin-700-normal",700),
 fuente("Cormorant","cormorant-garamond-latin-700-italic",700,"italic"),
 fuente("Cinzel","cinzel-latin-600-normal",600),
 fuente("Poppins","poppins-latin-500-normal",500),
 fuente("Poppins","poppins-latin-600-normal",600),
 fuente("Poppins","poppins-latin-700-normal",700)]) + """
*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;background:#fff}
.s{position:relative;width:1080px;height:1350px;overflow:hidden;font-family:Poppins;font-weight:500;color:#3E1640;
 background:radial-gradient(1000px 800px at 90% 5%,#F3E3EC,rgba(243,227,236,0) 65%),radial-gradient(900px 700px at 0 100%,#F6E4DC,rgba(246,228,220,0) 65%),#FBF6F3}
.luces{position:absolute;top:0;left:0}
.num{position:absolute;top:160px;right:80px;font-weight:600;font-size:28px;color:#6A2A68;background:#fff;border-radius:30px;padding:9px 24px;box-shadow:0 6px 18px #3e164018}
.hora{position:absolute;top:154px;left:80px;font-weight:600;font-size:32px;color:#fff;background:linear-gradient(135deg,#6A2A68,#3E1640);border-radius:40px;padding:10px 30px}
.cont{position:absolute;top:252px;left:80px;right:80px;bottom:126px;display:flex;flex-direction:column}
h2{font-family:Cormorant;font-weight:700;font-size:100px;line-height:.95;color:#4B1B4C;letter-spacing:-1px}
em{font-style:italic;color:#B0604F}
.p{font-size:37px;line-height:1.4;margin-top:24px;color:#4A2148}
b{font-weight:700;color:#A0523F}
.caja{flex:1;display:flex;flex-direction:column;justify-content:center;gap:18px;margin:20px 0}
.f{display:flex;align-items:center;gap:28px;background:#fff;border-radius:30px;padding:19px 32px;box-shadow:0 10px 28px #3e164014;font-size:36px;line-height:1.27}
.f .i{flex:none;width:80px;height:80px;border-radius:50%;background:#F6E8EA;display:flex;align-items:center;justify-content:center;font-size:42px}
.f .n{font-family:Cormorant;font-weight:700;font-size:54px;color:#6A2A68}
.f strong{font-weight:700;display:block;color:#4B1B4C}.f strong.l{display:inline}
.fr{background:linear-gradient(135deg,#6A2A68,#3E1640);color:#fff;border-radius:30px;padding:22px 38px;font-size:36px;line-height:1.35}
.fr b{color:#F3BDAE}
.pie{position:absolute;bottom:48px;left:80px;right:80px;display:flex;justify-content:space-between;align-items:center;font-family:Cinzel;font-weight:600;font-size:23px;letter-spacing:.14em;color:#6A2A68}
.pie span{font-family:Poppins;font-weight:600;font-size:28px;letter-spacing:0;color:#A0523F}
.sw{display:grid;grid-template-columns:1fr 60px 1fr;align-items:center;background:#fff;border-radius:30px;padding:22px 34px;box-shadow:0 10px 28px #3e164014;font-size:36px;line-height:1.25}
.sw .a{color:#806B80}.sw .m{font-size:44px;color:#C2806F}.sw .z{font-weight:700;color:#3F6B45}
.foto{position:absolute;border-radius:50%;border:10px solid #fff;box-shadow:0 0 0 4px #C2806F,0 18px 40px #3e164038}
"""

COL = ["#D98C7A","#8E4A8C","#E0B15A","#6E9B6B"]
def luces(k):
    """Guirnalda: se enciende un bombillo por lámina (barra de progreso)."""
    pts=[]; o=""
    for i in range(N):
        x=72+i*104; y=52+(20 if i%2 else 0); on=i<k; c=COL[i%4] if on else "#E6D9E0"
        if on: o+=f'<circle cx="{x}" cy="{y+34}" r="40" fill="{c}" opacity=".20"/>'
        o+=f'<rect x="{x-8}" y="{y-6}" width="16" height="16" rx="3" fill="#4B1B4C"/><path d="M{x-11} {y+10} C{x-28} {y+34},{x-14} {y+60},{x} {y+66} C{x+14} {y+60},{x+28} {y+34},{x+11} {y+10}Z" fill="{c}"/>'
        if on: o+=f'<ellipse cx="{x-7}" cy="{y+30}" rx="4" ry="10" fill="#fff" opacity=".6"/>'
        pts.append((x,y-6))
    d="M-20 20 "+" ".join(f"Q{x-52} {y+18},{x} {y}" for x,y in pts)+" Q1060 70,1100 20"
    return f'<svg class="luces" width="1080" height="150"><path d="{d}" fill="none" stroke="#4B1B4C" stroke-width="4"/>{o}</svg>'

def hallaca(w):
    v="".join(f'<path d="M{x} 14 Q{x+22} 105,{x} 196" stroke="#2F5A38" stroke-width="3" fill="none" opacity=".45"/>' for x in range(40,330,26))
    return f'''<svg width="{w}" viewBox="0 0 370 230"><defs><linearGradient id="h" x2="0" y2="1"><stop stop-color="#7FA873"/><stop offset="1" stop-color="#43704A"/></linearGradient></defs>
<ellipse cx="185" cy="212" rx="165" ry="14" fill="#3E1640" opacity=".14"/><rect x="12" y="12" width="346" height="188" rx="36" fill="url(#h)"/>{v}
<g stroke="#FBF1DF" stroke-width="8" fill="none" stroke-linecap="round"><path d="M12 72H358M12 140H358M105 12V200M185 12V200M265 12V200"/><path d="M185 106C150 62,130 96,185 106C220 62,240 96,185 106M185 106L160 140M185 106L212 140"/></g></svg>'''

PLATO='''<svg width="490" height="490" viewBox="0 0 490 490" style="flex:none"><circle cx="245" cy="252" r="232" fill="#3E1640" opacity=".10"/><circle cx="245" cy="242" r="232" fill="#fff"/><circle cx="245" cy="242" r="196" fill="#F6EDF0"/>
<path d="M241 50A192 192 0 0 0 241 434Z" fill="#8DB583"/><path d="M249 50A192 192 0 0 1 441 238H249Z" fill="#D9A15F"/><path d="M249 246H441A192 192 0 0 1 249 434Z" fill="#C98A78"/>
<g font-family="Poppins" font-weight="700" fill="#fff" text-anchor="middle"><text x="152" y="238" font-size="84">½</text><text x="332" y="184" font-size="62">¼</text><text x="332" y="350" font-size="62">¼</text></g></svg>'''

def f(i,t): return f'<div class="f"><div class="i">{i}</div><div>{t}</div></div>'
def n(i,t): return f'<div class="f"><div class="i n">{i}</div><div>{t}</div></div>'
def sw(a,z): return f'<div class="sw"><div class="a">{a}</div><div class="m">→</div><div class="z">{z}</div></div>'

FOTO="foto-navidad.jpg"
PORTADA=f'''
<div style="position:absolute;top:172px;left:0;right:0;text-align:center;font-family:Cinzel;font-weight:600;font-size:31px;letter-spacing:.16em;color:#A0523F">Guía rápida para hipertensos</div>
<h2 style="position:absolute;top:226px;left:0;right:0;text-align:center;font-size:190px;line-height:.86">Navidad<br><em>sin sustos</em></h2>
<div style="position:absolute;top:590px;left:0;right:0;text-align:center;font-size:46px;line-height:1.3;font-weight:600">Sí, puedes comer hallaca.<br><span style="color:#A0523F">Te digo cómo, hora por hora.</span></div>
<div style="position:absolute;top:800px;left:70px;transform:rotate(-4deg)">{hallaca(430)}</div>
<svg style="position:absolute;top:0;left:0" width="1080" height="1350"><path d="M170 1050 C160 1160,200 1170,262 1150" stroke="#4B1B4C" stroke-width="11" fill="none" stroke-linecap="round"/></svg>
<div style="position:absolute;top:1052px;left:250px;width:320px;height:190px;border-radius:38px;background:#fff;box-shadow:0 18px 40px #3e164030;padding:18px"><div style="height:100%;border-radius:24px;background:#2B0F2E;color:#F0B6A4;display:flex;align-items:center;justify-content:center;gap:16px;font-weight:700;font-size:58px">118/76 <span style="font-size:42px">♥</span></div></div>
<img class="foto" src="{FOTO}" style="right:50px;top:770px;width:460px">
'''

L=[
(None,PORTADA,"Desliza →"),
("El verdadero culpable",f'''<h2>No es la hallaca.<br><em>Es todo junto.</em></h2>
<div class="caja">{f("🧂","<strong>Más sal</strong>en casi todo lo que se sirve")}{f("🥂","<strong>Más tragos</strong>que en un mes normal")}{f("💊","<strong>Una pastilla olvidada</strong>entre tanta visita")}{f("😴","<strong>Menos sueño</strong>y más corre-corre")}</div>
<div class="fr">Cada cosa empuja un poquito tu tensión. Y <b>cada una tiene solución.</b></div>''',"Empieza tu 24 →"),
("24 dic · 8:00 a. m.",f'''<h2>Mídete <em>antes</em><br>de la fiesta</h2><div class="p">Así sabes con qué número arrancas el día.</div>
<div class="caja">{n(1,"Antes del café y de tu pastilla")}{n(2,"Sentado y tranquilo <strong class=l>5 minutos</strong>")}{n(3,"Espalda apoyada, pies en el piso y brazo a la altura del corazón")}{n(4,"Mide <strong class=l>2 veces</strong> con 1 minuto de diferencia, y anota")}</div>''',"Ahora, tu pastilla →"),
("A tu hora de siempre",f'''<h2>Tu pastilla <em>no sale</em><br>de vacaciones</h2>
<div class="caja">{f("⏰","<strong>Ponle alarma en el celular</strong>también el 25, el 31 y el 1")}{f("🧳","¿Cenas o duermes fuera? <strong>Llévala contigo</strong>")}{f("🍷","No la saltes <strong>«porque hoy voy a brindar»</strong>")}</div>
<div class="fr"><b>¿Se te olvidó?</b> No tomes doble para compensar. Sigue con tu próxima dosis y, si dudas, consulta a tu médico.</div>''',"Vamos a la cocina →"),
("24 dic · 3:00 p. m.",f'''<h2>Mismo sabor,<br><em>menos sal</em></h2><div class="p">Tres cambios que nadie va a notar en la mesa:</div>
<div class="caja">{sw("Cubitos y sazonador","Ajo, cebolla, ají dulce y comino")}{sw("Aceitunas y alcaparras del frasco","Enjuágalas y usa menos")}{sw("Salero en la mesa","Limón y hierbas frescas")}</div>
<div class="fr">Truco: <b>prueba antes de salar.</b> Ya trae sal.</div>''',"Hora de servir →"),
("24 dic · 9:00 p. m.",f'''<h2>Arma tu plato <em>así</em></h2><div class="p">Tu hallaca también tiene su puesto.</div>
<div class="caja" style="flex-direction:row;align-items:center;gap:36px">{PLATO}<div style="display:flex;flex-direction:column;gap:32px;font-size:35px;line-height:1.28">
<div><strong style="color:#4F7D49;font-size:40px">½ vegetales</strong><br>Ensalada fresca, sin tanta mayonesa</div>
<div><strong style="color:#A26A28;font-size:40px">¼ tu hallaca</strong><br>Una, sentado y saboreada</div>
<div><strong style="color:#A0523F;font-size:40px">¼ proteína</strong><br>Pollo o pernil, sin el cuerito</div></div></div>
<div class="fr">¿Pan de jamón también? <b>Una rodaja fina</b>, y ese es tu antojo salado de la noche.</div>''',"¿Y el brindis? →"),
("Medianoche",f'''<h2>Brinda, pero con<br><em>un plan</em></h2>
<div class="caja">{f("💧","<strong>Lo mejor para tu tensión: cero alcohol</strong>El agua con parchita también brinda")}{f("🥂","<strong>¿Vas a brindar igual?</strong>Máximo 1 trago (mujer) o 2 (hombre)")}{f("🔁","<strong>Un trago, un vaso de agua</strong>y nunca con el estómago vacío")}</div>
<div class="fr">Si tomas otros medicamentos o tienes una enfermedad del corazón, <b>pregunta primero a tu médico.</b></div>''',"Lo que casi nadie te dice →"),
("25 dic · 10:00 a. m.",f'''<h2>Ojo con lo que tomas<br>para <em>el malestar</em></h2><div class="p">Hay remedios que <b>pueden subir la tensión:</b></div>
<div class="caja">{f("💊","<strong>Antiinflamatorios</strong>ibuprofeno, diclofenac, naproxeno")}{f("🤧","<strong>Antigripales con descongestionante</strong>pseudoefedrina, fenilefrina")}{f("🫧","<strong>Efervescentes con sodio</strong>revisa la etiqueta")}</div>
<div class="fr">Antes de tomarlos, di esta frase en la farmacia: <b>«Soy hipertenso, ¿este me sirve?»</b></div>''',"¿Y si me sale alta? →"),
("A cualquier hora",f'''<h2 style="font-size:92px;line-height:1.05">¿Salió <em>180/120</em> o más?<br>Respira y sigue esto</h2>
<div class="caja" style="gap:20px">{n(1,"Siéntate en calma <strong>5 minutos y repite</strong>")}{n(2,"<strong>¿Sigue alta y te sientes bien?</strong>Llama a tu médico enseguida. Si no lo consigues, ve a un centro de salud. No tomes pastillas extra por tu cuenta")}
<div class="fr" style="font-size:35px"><b>Ve a la emergencia de una vez,</b> marque lo que marque el tensiómetro, si tienes:<br>dolor en el pecho · falta de aire · debilidad o adormecimiento de un lado · dificultad para hablar · cambios en la visión</div></div>''',"Tu guía completa →"),
("Haz captura 📌",f'''<h2 style="font-size:92px">Tu Navidad <em>sin sustos</em></h2>
<div style="background:#fff;border-radius:34px;padding:24px 40px;margin-top:30px;box-shadow:0 12px 32px #3e164018;font-size:37px;line-height:1.72">'''+"".join(f'<div><span style="color:#5F8F5C;font-weight:700">✓</span>&nbsp; {t}</div>' for t in ["Me mido en la mañana","Tomo mi pastilla a su hora","Pruebo antes de salar","Medio plato de vegetales","Brindo con agua o con un plan","Pregunto antes de automedicarme","Sé cuándo ir a la emergencia"])+f'''</div>
<div style="margin-top:34px;width:560px"><div style="font-family:Cormorant;font-weight:700;font-size:62px;line-height:1;color:#4B1B4C">Envíasela a tu hipertenso <em>favorito</em></div><div style="font-size:33px;line-height:1.35;margin-top:20px">Y sígueme para cuidar tu corazón <b>sin miedo y con ciencia</b></div></div>
<img class="foto" src="{FOTO}" style="right:0;bottom:0;width:330px">''',"@drajahzeelvalero"),
]
h=""
for k,(hora,c,sig) in enumerate(L,1):
    cab=f'<div class="hora">{hora}</div><div class="num">{k}/{N}</div>' if hora else ""
    h+=f'<section class="s">{luces(k)}{cab}'+(f'<div class="cont">{c}</div>' if hora else c)+f'<div class="pie">Dra. Jahzeel Valero · Cardióloga<span>{sig}</span></div></section>\n'
(AQUI/"carrusel.html").write_text(f'<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><title>Navidad sin sustos</title><style>{CSS}</style></head><body>{h}</body></html>')
