import sys, json, math, subprocess
D = "/tmp/claude-0/s/694161254832/scratchpad/"
src = open(D + "render.py").read()
A = src[:src.index("# ---------- palabras")]
B = src[src.index("# ---------- utilidades de dibujo"):src.index("HOOK, TITLE, ENDC, TAG")]
C = src[src.index("# ---------- subtítulos"):src.index("# ---------- eventos")]
exec(A); exec(B); exec(C)
IN = D + "v2/in.mp4"; OUT = D + "v2/silent.mp4"
DUR = 17.27; HOLD = 1.2; TOTAL = DUR + HOLD; NF = int(round(TOTAL * FPS))
PROG_OFF, PROG_TOTAL = 2.57 + 30.70, 2.57 + 30.70 + 17.27 + HOLD
TAG = brand_tag()

words = json.load(open(D + "v2/words.json"))
fixes = {"Ahora,": "Ahora:", "una": "un", "ojo,": "ahogo", "buscan": "busca", "inmediata.": "inmediata.",
         "que": None, "si": "siempre"}
items = []
for k, (a, b, t) in enumerate(words):
    if t == "y" and abs(a - 7.88) < 0.05: continue           # "y inmediata" -> "inmediata"
    if t == "que" and abs(a - 9.6) < 0.05:  t = "es"; items.append((a, b, "bueno:")); continue
    if t == "bueno": continue
    if t == "es" and abs(a - 9.78) < 0.05: continue
    if t == "si" and abs(a - 10.34) < 0.05: t = "siempre"
    elif t in ("una", "ojo,", "buscan", "Ahora,"): t = fixes[t]
    if t == "Ahora:": t = "Ahora,"
    items.append((a, b, t))
items.sort()
# "Lo bueno: es gratis"
items = [(a, b, ("es" if t == "es" else t)) for a, b, t in items]
KEY = {"dolor", "pecho,", "mareo", "ahogo", "detente", "atención", "médica", "gratis", "funciona,", "guarda", "caminata",
       "compártelo", "corazón."}
starts = ["si", "mareo", "que", "detente", "busca", "Lo", "es", "siempre", "y", "guarda", "para", "y", "con", "que"]
chunks, cur, bi = [], [], 0
for it in items:
    if bi < len(starts) and it[2] == starts[bi]:
        if cur: chunks.append(cur); cur = []
        bi += 1
    cur.append(it)
chunks.append(cur)
fin = []
for c in chunks:
    while len(c) > 4: fin.append(c[:3]); c = c[3:]
    fin.append(c)
chunks = []
for c in fin:
    cur = []
    for w in c:
        trial = cur + [w]
        if cur and sum(text_w(pop(50), x[2]) for x in trial) + 22 * (len(trial) - 1) > 620:
            chunks.append(cur); cur = [w]
        else: cur = trial
    chunks.append(cur)

seg_starts = [0.0, 5.48, 9.14, 12.06, 14.22]
zooms = [1.0, 1.14, 1.0, 1.12, 1.04]
def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3
def zoom_at(t):
    k = max(i for i, s in enumerate(seg_starts) if t >= s)
    prev = zooms[k - 1] if k else zooms[0]
    return prev + (zooms[k] - prev) * ease((t - seg_starts[k]) / 0.35)

def warn_card():
    w, h = 620, 250
    c = grad_box(w, h, 32); d = ImageDraw.Draw(c)
    d.text((w / 2, 40), "IMPORTANTE", font=cin(26), fill=ORO + (255,), anchor="mm")
    d.line([(w / 2 - 70, 64), (w / 2 + 70, 64)], fill=ORO + (255,), width=2)
    d.text((w / 2, 104), "Dolor en el pecho, mareo", font=pop(36), fill=WHITE + (255,), anchor="mm")
    d.text((w / 2, 148), "o ahogo que no se pasa", font=pop(36), fill=WHITE + (255,), anchor="mm")
    return shadowed(c)
def act_card():
    return pill("Detente y busca atención médica", fg=WHITE, bg=ROSA, size=27)
WARN, ACT = warn_card(), act_card()
P3 = [(9.9, pill("Es gratis", size=30)), (10.56, pill("Siempre contigo", size=30)), (11.34, pill("Funciona", size=30))]
def check_pill(img, k):
    return img
def end_card2():
    w, h = 620, 230
    c = grad_box(w, h, 34); d = ImageDraw.Draw(c)
    d.text((w / 2, 52), "Guárdalo para tu", font=corI(46), fill=WHITE + (255,), anchor="mm")
    d.text((w / 2, 112), "PRÓXIMA CAMINATA", font=cin(46), fill=ORO + (255,), anchor="mm")
    d.line([(w / 2 - 90, 152), (w / 2 + 90, 152)], fill=ORO + (255,), width=2)
    d.text((w / 2, 190), "y compártelo con quien quieres cuidar", font=popm(24), fill=CREAM + (255,), anchor="mm")
    return shadowed(c)
END2 = end_card2()
json.dump([0.15, 5.48, 9.9, 10.56, 11.34, 12.06], open(D + "v2/pops.json", "w"))

dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", IN, "-vf", "scale=720:1280", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
FX, FY = 0.50, 0.40
last = None; only = [float(a) for a in sys.argv[1:]]
for n in range(NF):
    t = n / FPS
    if t < DUR:
        buf = dec.stdout.read(W * H * 3)
        if len(buf) == W * H * 3: last = buf
    if only and not any(abs(t - o) < 0.5 / FPS for o in only): continue
    srcim = Image.frombytes("RGB", (W, H), last)
    z = zoom_at(min(t, DUR - 0.01))
    if z > 1.001:
        cw, chh = W / z, H / z
        x0 = min(max(FX * W - cw / 2, 0), W - cw); y0 = min(max(FY * H - chh / 2, 0), H - chh)
        srcim = srcim.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + chh))
    fr = srcim.convert("RGBA")
    s, a = anim(t, 0.15, 8.9); place(fr, WARN, W / 2, 240, s, a)
    s, a = anim(t, 5.48, 8.9); place(fr, ACT, W / 2, 400, s, a, rot=-2)
    for k, (ta, img) in enumerate(P3):
        s, a = anim(t, ta, 11.95)
        place(fr, img, W / 2 + (k - 1) * 0, 170 + k * 95, s, a, rot=(-3, 2, -2)[k])
    s, a = anim(t, 12.06, TOTAL + 1, din=0.45); place(fr, END2, W / 2, 270, s, a)
    draw_subs(fr, t)
    d = ImageDraw.Draw(fr)
    d.rectangle([0, H - 10, W, H], fill=(62, 22, 64, 160))
    d.rectangle([0, H - 10, int(W * min(1, (t + PROG_OFF) / PROG_TOTAL)), H], fill=ORO + (255,))
    place(fr, TAG, W / 2, H - 60, 1, 0.9)
    out = fr.convert("RGB")
    if only: out.save(D + f"v2/check_{t:.2f}.jpg", quality=85); continue
    enc.stdin.write(out.tobytes())
enc.stdin.close(); enc.wait(); dec.kill(); print("ok", NF)
