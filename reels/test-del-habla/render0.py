import sys, json, math, subprocess
D = "/tmp/claude-0/s/694161254832/scratchpad/"
src = open(D + "render.py").read()
A = src[:src.index("# ---------- palabras")]
B = src[src.index("# ---------- utilidades de dibujo"):src.index("HOOK, TITLE, ENDC, TAG")]
exec(A); exec(B)
IN = D + "v0/in.mp4"; OUT = D + "v0/silent.mp4"
DUR = 2.566; NF = int(DUR * FPS)
PROG_OFF, PROG_TOTAL = 0.0, 2.57 + 30.70 + 17.27 + 1.2
TAG = brand_tag()
def intro_card():
    w, h = 560, 170
    c = grad_box(w, h, 32); d = ImageDraw.Draw(c)
    d.text((w / 2, 52), "Tu cardióloga", font=corI(52), fill=WHITE + (255,), anchor="mm")
    d.text((w / 2, 118), "TAMBIÉN ENTRENA", font=cin(48), fill=ORO + (255,), anchor="mm")
    return shadowed(c)
CARD = intro_card()
STK = pill("y uso este test", fg=WHITE, bg=CIR1, size=28)
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", IN, "-vf", "scale=720:1280", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
only = [float(a) for a in sys.argv[1:]]; last = None
for n in range(NF):
    t = n / FPS
    buf = dec.stdout.read(W * H * 3)
    if len(buf) == W * H * 3: last = buf
    if only and not any(abs(t - o) < 0.5 / FPS for o in only): continue
    im = Image.frombytes("RGB", (W, H), last)
    z = 1.0 + 0.08 * (t / DUR)                      # acercamiento lento
    cw, chh = W / z, H / z; x0 = (W - cw) / 2; y0 = (H - chh) * 0.35
    im = im.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + chh))
    fr = im.convert("RGBA")
    s, a = anim(t, 0.05, DUR + 1); place(fr, CARD, W / 2, 960, s, a)
    s, a = anim(t, 0.75, DUR + 1); place(fr, STK, W / 2 + 150, 1075, s, a, rot=-4)
    d = ImageDraw.Draw(fr)
    d.rectangle([0, H - 10, W, H], fill=(62, 22, 64, 160))
    d.rectangle([0, H - 10, int(W * min(1, (t + PROG_OFF) / PROG_TOTAL)), H], fill=ORO + (255,))
    place(fr, TAG, W / 2, H - 60, 1, 0.9)
    out = fr.convert("RGB")
    if only: out.save(D + f"v0/check_{t:.2f}.jpg", quality=85); continue
    enc.stdin.write(out.tobytes())
enc.stdin.close(); enc.wait(); dec.kill(); print("ok", NF)
