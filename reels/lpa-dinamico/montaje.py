import json, subprocess, sys
S = "/tmp/claude-0/s/170943090655/scratchpad"
DUR = 45.53
W = json.load(open(f"{S}/words.json"))

# --- fix transcription ---
fixed = []
for x in W:
    t = x["w"].strip()
    if t == "conmedirla":
        m = (x["s"] + x["e"]) / 2
        fixed += [dict(w="con", s=x["s"], e=m), dict(w="medirla", s=m, e=x["e"])]
        continue
    if t == "A,": t = "(a),"
    if t == "tu" and x["s"] == 0: t = "Tu"
    fixed.append(dict(w=t, s=x["s"], e=x["e"]))
W = fixed

KEY = {"colesterol", "LDL", "malo", "perfecto", "historia", "cardiovascular", "lipoproteína", "(a)",
       "heredamos", "padres", "dieta", "ejercicio", "infarto", "jóvenes", "delgadas", "buena", "noticia",
       "una", "vez", "vida", "guías", "sentencia", "presión", "azúcar", "cigarrillos", "mediste",
       "comentarios", "familia", "fiestas"}
def clean(w): return w.strip(",.").strip()

# --- chunk words (<=3 words, break on punctuation) ---
chunks, cur = [], []
for x in W:
    cur.append(x)
    if len(cur) == 3 or x["w"].endswith(","):
        chunks.append(cur); cur = []
if cur: chunks.append(cur)

def ts(t):
    t = max(0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"

ROSE = "&H6F80C2&"    # #C2806F (BGR)
ROSE2 = "&H66 6FB0&".replace(" ", "")  # #B06F66
PLUM = "&H682A6A&"    # #6A2A68
PLUM2 = "&H40163E&"   # #3E1640
WHITE = "&HFFFFFF&"

ev = []
def add(start, end, style, text, layer=1):
    ev.append(f"Dialogue: {layer},{ts(start)},{ts(end)},{style},,0,0,0,,{text}")

# karaoke subtitles: one event per active word
for ci, ch in enumerate(chunks):
    cend = chunks[ci + 1][0]["s"] if ci + 1 < len(chunks) else DUR
    cend = min(cend, ch[-1]["e"] + 0.6)
    for wi, w in enumerate(ch):
        a = w["s"] if wi else w["s"]
        b = ch[wi + 1]["s"] if wi + 1 < len(ch) else cend
        parts = []
        for k, y in enumerate(ch):
            word = clean(y["w"]) if clean(y["w"]) else y["w"]
            col = ROSE if clean(y["w"]).lower() in {k2.lower() for k2 in KEY} else WHITE
            if k == wi:
                parts.append(f"{{\\c{col}\\fscx100\\fscy100\\t(0,90,\\fscx116\\fscy116)\\t(90,180,\\fscx110\\fscy110)}}{word}{{\\fscx100\\fscy100}}")
            else:
                parts.append(f"{{\\c{col}}}{word}")
        pop = "\\fad(60,0)" if wi == 0 else ""
        add(a, b, "Sub", f"{{\\pos(540,1585){pop}}}" + " ".join(parts), layer=5)

# --- on-screen cards (top zone, above face) ---
def pop_in(dur=260):
    return f"\\fscx40\\fscy40\\t(0,{int(dur*0.6)},\\fscx108\\fscy108)\\t({int(dur*0.6)},{dur},\\fscx100\\fscy100)"
def slide(x, y, dy=-40):
    return f"\\move({x},{y+dy},{x},{y},0,250)"

POPS = []  # sfx times
def card(a, b, style, text, x=540, y=300, anim="pop", fade_out=150, layer=3, extra=""):
    an = pop_in() if anim == "pop" else (slide(x, y) if anim == "slide" else "")
    pos = "" if anim == "slide" else f"\\pos({x},{y})"
    add(a, b, style, f"{{{pos}{an}\\fad(120,{fade_out}){extra}}}{text}", layer)
    POPS.append(a)

# 1. Hook
card(0.05, 6.55, "BoxPlum", "¿Tu colesterol salió perfecto?", y=250, anim="slide")
card(3.0, 6.55, "SerifRose", "Puede no contarte\\Ntoda la historia", y=430)
# 2. Reveal
card(6.66, 9.6, "Cinzel", "TE PRESENTO LA", y=215, anim="slide")
card(7.7, 9.6, "SerifBigW", "Lipoproteína(a)", y=330)
card(8.4, 9.6, "PillRose", "Lp(a)", y=490)
# 3. Herencia
card(10.6, 15.7, "PillRose", "SE HEREDA", y=250)
card(12.9, 15.7, "BoxPlum", "No baja con dieta\\Nni con ejercicio", y=440, anim="slide")
# 4. Riesgo (tono calmado)
card(16.5, 21.9, "BoxPlum", "Más riesgo de infarto", y=250, anim="slide")
card(19.3, 21.9, "SerifRose", "aun en personas\\Njóvenes y delgadas", y=430)
# 5. Buena noticia
card(22.0, 25.85, "SerifRose", "La buena noticia:", y=230, anim="slide")
card(24.3, 25.85, "Stamp", "1 VEZ EN LA VIDA", y=400, extra="\\frz6")
# 6. Guías
card(25.9, 28.1, "BoxPlum", "{\\fnDejaVu Sans\\c" + ROSE + "}✓ {\\fnPoppins ExtraBold\\c" + WHITE + "}Lo recomiendan las guías", y=300)
# 7. No es sentencia
card(28.6, 34.9, "SerifBigW", "No es una sentencia", y=250, anim="slide")
card(31.0, 34.9, "PillRose", "Es un motivo\\Npara cuidarte más", y=430)
# 8. Checklist
card(35.1, 39.6, "Cinzel", "CUIDA TODO LO DEMÁS", y=170, anim="slide")
items = [(35.56, "Presión"), (36.66, "Colesterol LDL"), (38.10, "Azúcar"), (38.96, "Cigarrillo")]
for i, (t0, lab) in enumerate(items):
    y = 275 + i * 105
    add(t0, 39.6, "ListItem",
        f"{{\\an4\\move(40,{y},90,{y},0,200)\\fad(120,150)}}{{\\fnDejaVu Sans Bold\\c{ROSE}}}✓  {{\\fnPoppins ExtraBold\\c{WHITE}}}{lab}", 3)
    POPS.append(t0)
# 9. CTA comentarios
card(39.7, 42.3, "SerifBigW", "¿Ya te la mediste?", y=250, anim="slide")
card(40.9, 42.3, "PillRose", "Cuéntame en\\Nlos comentarios", y=420)
# 10. CTA familia
card(42.4, DUR, "SerifRose", "En estas fiestas…", y=220, anim="slide")
card(43.3, DUR, "BoxPlum", "Envíaselo a tu familia",
     y=360, extra="\\t(400,900,\\fscx106\\fscy106)\\t(900,1400,\\fscx100\\fscy100)")
card(43.3, DUR, "Sign", "DRA. JAHZEEL VALERO · CARDIÓLOGA", y=480, anim="none")

header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Poppins ExtraBold,96,&H00FFFFFF,&H00FFFFFF,&H003E1640,&H80000000,0,0,0,0,100,100,0,0,1,8,3,5,60,60,0,1
Style: BoxPlum,Poppins ExtraBold,86,&H00FFFFFF,&H00FFFFFF,&H00682A6A,&H00000000,0,0,0,0,100,100,0,0,3,22,0,5,60,60,0,1
Style: PillRose,Poppins ExtraBold,78,&H00FFFFFF,&H00FFFFFF,&H006F80C2,&H00000000,0,0,0,0,100,100,1,0,3,20,0,5,60,60,0,1
Style: SerifRose,Cormorant Garamond,112,&H006F80C2,&H00FFFFFF,&H0040163E,&H00000000,1,1,0,0,100,100,0,0,1,4,3,5,60,60,0,1
Style: SerifBigW,Cormorant Garamond,118,&H00FFFFFF,&H00FFFFFF,&H0040163E,&H00000000,1,1,0,0,100,100,0,0,1,6,3,5,60,60,0,1
Style: Cinzel,Cinzel,66,&H00FFFFFF,&H00FFFFFF,&H0040163E,&H00000000,1,0,0,0,100,100,6,0,1,5,2,5,60,60,0,1
Style: Stamp,Poppins ExtraBold,100,&H00FFFFFF,&H00FFFFFF,&H006F80C2,&H00000000,0,0,0,0,100,100,2,0,3,26,0,5,60,60,0,1
Style: ListItem,Poppins ExtraBold,70,&H00FFFFFF,&H00FFFFFF,&H00682A6A,&H00000000,0,0,0,0,100,100,0,0,3,16,0,4,60,60,0,1
Style: Sign,Cinzel,42,&H00FFFFFF,&H00FFFFFF,&H0040163E,&H00000000,1,0,0,0,100,100,4,0,1,4,1,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
open(f"{S}/edit.ass", "w").write(header + "\n".join(ev) + "\n")

# --- dynamic zoom (jump-cut punch-ins + slow drift) ---
segs = [(0, 3.0, 1.22, 1.26), (3.0, 6.6, 1.00, 1.04), (6.6, 9.6, 1.16, 1.20), (9.6, 12.0, 1.00, 1.03),
        (12.0, 15.7, 1.12, 1.16), (15.7, 22.0, 1.00, 1.06), (22.0, 25.9, 1.18, 1.22), (25.9, 28.1, 1.04, 1.06),
        (28.1, 31.0, 1.16, 1.20), (31.0, 35.1, 1.00, 1.04), (35.1, 39.6, 1.06, 1.09), (39.6, 42.3, 1.20, 1.24),
        (42.3, 99, 1.02, 1.08)]
expr = "1"
for a, b, z0, z1 in reversed(segs):
    bb = min(b, DUR)
    expr = f"if(between(t\\,{a}\\,{b})\\,{z0}+({z1}-{z0})*(t-{a})/{bb - a:.3f}\\,{expr})"
z = expr

# --- sfx: soft pops at card entries ---
pops = sorted(set(round(p, 2) for p in POPS))
sfx_inputs, sfx_labels = [], []
fc = []
fc.append(f"[0:v]scale=w='2*trunc(540*({z}))':h='2*trunc(960*({z}))':eval=frame:flags=bicubic,"
          f"crop=1080:1920:(iw-1080)/2:(ih-1920)/2,setsar=1,"
          f"drawbox=x=0:y=0:w='t/{DUR}*1080':h=9:color=0xC2806F:t=fill,"
          f"subtitles={S}/edit.ass:fontsdir={S}/fonts[v]")
for i, p in enumerate(pops):
    ms = int(p * 1000)
    fc.append(f"aevalsrc='0.5*sin(2*PI*(1200-900*t/0.09)*t)*exp(-38*t)':d=0.12:s=48000,adelay={ms}|{ms},apad[p{i}]")
    sfx_labels.append(f"[p{i}]")
fc.append(f"{''.join(sfx_labels)}amix=inputs={len(pops)}:normalize=0,volume=0.22,aformat=channel_layouts=stereo[fx]")
fc.append(f"[0:a]aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=5:release=120,"
          f"loudnorm=I=-14:TP=-1.5:LRA=9[voz]")
fc.append("[voz][fx]amix=inputs=2:duration=first:normalize=0[a]")
open(f"{S}/fc.txt", "w").write(";\n".join(fc))
out = sys.argv[1] if len(sys.argv) > 1 else f"{S}/out.mp4"
cmd = ["ffmpeg", "-v", "error", "-y", "-i", f"{S}/in/src.mp4", "-filter_complex_script", f"{S}/fc.txt",
       "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
       "-r", "30", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", str(DUR), out]
print(len(pops), "pops"); subprocess.run(cmd, check=True); print("ok", out)
