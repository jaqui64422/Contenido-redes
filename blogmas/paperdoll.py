"""Blogmas «Una mañana conmigo», estilo paperdoll.
Uso: python3 paperdoll.py <storyboard.jpg> <video_referencia.mp4> <carpeta_fuentes> <salida.mp4>
Recorta los 8 fotogramas del storyboard, separa la figura (recorte con borde blanco tipo sticker),
la anima sobre su fondo desenfocado, añade el texto manuscrito y une todo con transiciones de ola.
El cierre «bienvenidas a mi Blogmas» se toma del video de referencia (desde el segundo 16,6)."""
import sys, math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from rembg import remove, new_session

SRC, REF, FD, OUT = sys.argv[1:5]
W, H, FPS = 1080, 1920, 30
PLUM, PINK, ROSE = (107, 42, 107), (232, 163, 196), (196, 96, 140)
SCRIPT = f"{FD}/Courgette-Regular.ttf"; SERIF = f"{FD}/CormorantGaramond-Italic%5Bwght%5D.ttf"
CINZEL = f"{FD}/Cinzel%5Bwght%5D.ttf"; POP = f"{FD}/Poppins-Medium.ttf"

def font(path, size, wght=None):
    f = ImageFont.truetype(path, size)
    if wght:
        try: f.set_variation_by_axes([wght])
        except Exception: pass
    return f

def ease(t): return 0.5 - 0.5 * math.cos(math.pi * min(max(t, 0), 1))
def back(t):  # entrada con rebote
    t = min(max(t, 0), 1); c = 1.7; return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2

def heart_pts(cx, cy, s, n=80):
    return [(cx + s * 16 * math.sin(a) ** 3 / 16, cy - s * (13 * math.cos(a) - 5 * math.cos(2*a) - 2 * math.cos(3*a) - math.cos(4*a)) / 16)
            for a in np.linspace(0, 2 * math.pi, n)]

def draw_heart(d, cx, cy, s, color, width=6, fill=None):
    pts = heart_pts(cx, cy, s)
    if fill: d.polygon(pts, fill=fill)
    else: d.line(pts + [pts[0]], fill=color, width=width, joint="curve")

def ecg_heart(d, cx, cy, s, color, line=(255, 255, 255)):
    draw_heart(d, cx, cy, s, None, fill=color)
    w = s * 1.1; y = cy - s * 0.05
    d.line([(cx - w, y), (cx - w*0.35, y), (cx - w*0.2, y - s*0.35), (cx, y + s*0.3), (cx + w*0.15, y - s*0.1), (cx + w*0.3, y), (cx + w, y)],
           fill=line, width=max(3, int(s * 0.09)), joint="curve")

# ---------- escenas ----------
TEXTOS = ["Mi primer\nBlogmas", "Un último\nmomento\nen la cama...", "...un buen\nestirón", "...y a\nponernos\nde pie",
          "Con calma...", "Y listo...", "¡Buenos\ndías!", "¡Que empiece\nBlogmas!"]
xs = [(70, 360), (396, 686)]; ys = [(187, 451), (468, 732), (749, 1013), (1030, 1294)]
I = 6; badges = [(10, 7, 43, 40), (11, 221, 41, 254), (205, 235, 285, 260)]
im = cv2.imread(SRC); sess = new_session("u2net_human_seg"); sess2 = new_session("isnet-general-use")

def text_layer(txt, n):
    L = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(L)
    f = font(SCRIPT, 104 if len(max(txt.split("\n"), key=len)) < 11 else 92)
    lines = txt.split("\n"); lh = int(f.size * 1.12)
    tw = max(d.textlength(l, font=f) for l in lines); th = lh * len(lines)
    T = Image.new("RGBA", (int(tw) + 60, th + 150)); td = ImageDraw.Draw(T)
    for i, l in enumerate(lines):
        td.text(((T.width - td.textlength(l, font=f)) / 2, 10 + i * lh), l, font=f, fill=PLUM + (255,))
    draw_heart(td, T.width / 2, th + 70, 46, PLUM + (255,), width=7)
    T = T.rotate(6, resample=Image.BICUBIC, expand=True)
    x = W - T.width - 50
    y = 150
    # resplandor suave detrás del texto para que se lea sobre cualquier fondo
    glow = Image.new("RGBA", (W, H)); gd = ImageDraw.Draw(glow)
    gd.rounded_rectangle([x + 20, y + 20, x + T.width - 20, y + T.height - 20], 120, fill=(255, 250, 247, 170))
    L.alpha_composite(glow.filter(ImageFilter.GaussianBlur(45)))
    L.alpha_composite(T, (x, y))
    return L

def brand_bar():
    L = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(L)
    d.rectangle([0, H - 230, W, H], fill=(110, 20, 60, 255))
    L2 = Image.new("RGBA", (W, H)); ImageDraw.Draw(L2).rectangle([0, H - 300, W, H - 230], fill=(110, 20, 60, 255))
    L.alpha_composite(L2.filter(ImageFilter.GaussianBlur(25)))
    d = ImageDraw.Draw(L)
    draw_heart(d, 300, H - 118, 62, (255, 255, 255, 255), width=6)
    d.line([(225, H - 110), (275, H - 110), (292, H - 150), (312, H - 75), (330, H - 120), (380, H - 120)], fill="white", width=6, joint="curve")
    d.text((410, H - 180), "Dra. Jahzeel Valero", font=font(SERIF, 70, 600), fill="white")
    d.text((520, H - 98), "CARDIÓLOGA", font=font(CINZEL, 30, 500), fill=(240, 220, 230))
    return L

def motion(n, t):  # (dx, dy, rot) en px de salida
    s = math.sin; p = 2 * math.pi * t
    return {1: (0, -8 * s(p * 1.5), 2.2 * s(p * 1.5)), 2: (0, -6 * s(p), 0.8 * s(p)), 3: (0, -22 * s(math.pi * t) ** 2, 3 * s(p)),
            4: (0, -40 * ease(t), 1.5 * s(p)), 5: (10 * s(p), -6 * abs(s(p)), 2 * s(p)), 6: (-40 + 80 * ease(t), -12 * abs(s(p * 2)), 1.5 * s(p * 2)),
            7: (-50 + 100 * t, -14 * abs(s(p * 2.5)), 2 * s(p * 2.5)), 8: (0, -5 * s(p), 1.6 * s(p))}[n]

class Scene:
    def __init__(self, n, dur=3.0):
        self.n, self.N = n, int(dur * FPS)
        r, c = divmod(n - 1, 2); (x0, x1), (y0, y1) = xs[c], ys[r]
        p = im[y0 + I:y1 - I, x0 + I:x1 - I].copy(); mk = np.zeros(p.shape[:2], np.uint8)
        for a, b, cc, dd in badges: mk[b - I:dd - I, a - I:cc - I] = 255
        p = cv2.inpaint(p, mk, 4, cv2.INPAINT_TELEA)
        cut = {1: 212, 8: 176}.get(n)  # quitar la cápsula de texto de abajo (paneles 1 y 8)
        if cut: p = p[:cut - I]
        big = cv2.resize(p, None, fx=4, fy=4, interpolation=cv2.INTER_LANCZOS4)
        big = cv2.addWeighted(big, 1.5, cv2.GaussianBlur(big, (0, 0), 3), -0.5, 0)
        rgb = Image.fromarray(cv2.cvtColor(big, cv2.COLOR_BGR2RGB)); h, w = big.shape[:2]
        alpha = np.array(remove(rgb, session=sess))[:, :, 3]
        alpha = np.where(alpha > 128, 255, 0).astype(np.uint8)
        if n == 2:  # escena de la cama: otro modelo y sin la burbuja de texto
            alpha = np.array(remove(rgb, session=sess2))[:, :, 3]
            alpha = np.where(alpha > 128, 255, 0).astype(np.uint8)
            alpha[:250] = 0; alpha[:440, 560:] = 0
        # mantener solo la figura principal
        k, lab, st, _ = cv2.connectedComponentsWithStats(alpha)
        alpha = np.where(lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]), 255, 0).astype(np.uint8)
        alpha = cv2.GaussianBlur(alpha, (0, 0), 1.2)
        ys_, xs_ = np.nonzero(alpha > 128); bx0, bx1, by0, by1 = xs_.min(), xs_.max(), ys_.min(), ys_.max()
        self.touch_bottom = by1 > h - 15
        # fondo: tapar la figura y desenfocar a pantalla completa
        hole = cv2.dilate((alpha > 20).astype(np.uint8) * 255, np.ones((35, 35), np.uint8))
        # borrar del fondo los textos y burbujas originales
        hsv = cv2.cvtColor(big, cv2.COLOR_BGR2HSV)
        txt = ((hsv[..., 0] >= 140) & (hsv[..., 0] <= 172) & (hsv[..., 1] > 60) & (hsv[..., 2] < 190))
        wht = (big.min(axis=2) > 242) & ((big.max(axis=2).astype(int) - big.min(axis=2)) < 12)
        tm = cv2.dilate(((txt | wht) * 255).astype(np.uint8), np.ones((45, 45), np.uint8))
        hole = cv2.bitwise_or(hole, tm)
        sm = cv2.inpaint(cv2.resize(big, (w // 4, h // 4)), cv2.resize(hole, (w // 4, h // 4)), 8, cv2.INPAINT_TELEA)
        bg = np.where(hole[..., None] > 0, cv2.resize(sm, (w, h), interpolation=cv2.INTER_CUBIC), big)
        sc = H / h; bw = int(w * sc); bgI = cv2.resize(bg, (bw, H), interpolation=cv2.INTER_CUBIC)
        cx = int(((bx0 + bx1) / 2) * sc); left = min(max(cx - W // 2, 0), bw - W)
        bgI = cv2.GaussianBlur(bgI[:, left:left + W], (0, 0), 16)
        bgI = cv2.addWeighted(bgI, 0.85, np.full_like(bgI, 250), 0.15, 0)
        self.bg = Image.fromarray(cv2.cvtColor(bgI, cv2.COLOR_BGR2RGB)).convert("RGBA")
        # figura tipo sticker: borde blanco + sombra
        fig = rgb.convert("RGBA"); fig.putalpha(Image.fromarray(alpha))
        fig = fig.crop((bx0, by0, bx1 + 1, by1 + 1)); fw, fh = fig.size
        s = min((1.25 if self.touch_bottom else 0.98) * W / fw, (0.80 if self.touch_bottom else 0.70) * H / fh)
        fig = fig.resize((int(fw * s), int(fh * s)), Image.LANCZOS)
        B = 16; pad = 60
        a = np.array(fig.split()[3]); a = np.pad(a, pad)
        out = cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * B + 1, 2 * B + 1)))
        if self.touch_bottom: out[-pad:, :] = 0
        stk = Image.new("RGBA", (a.shape[1], a.shape[0]), (0, 0, 0, 0))
        sh = Image.new("RGBA", stk.size, (70, 20, 50, 0)); sh.putalpha(Image.fromarray(out).filter(ImageFilter.GaussianBlur(18)).point(lambda v: v * 0.45))
        stk.alpha_composite(sh, (8, 14))
        wl = Image.new("RGBA", stk.size, (255, 255, 255, 0)); wl.putalpha(Image.fromarray(cv2.GaussianBlur(out, (0, 0), 1.0)))
        stk.alpha_composite(wl); stk.alpha_composite(fig, (pad, pad))
        self.stk = stk
        fx = ((bx0 + bx1) / 2) * sc - left  # posición horizontal original
        fx = min(max(fx, stk.width / 2 - 40), W - stk.width / 2 + 40) if stk.width < W else W / 2
        self.anchor = (fx, (H - 170 if n == 8 else H) + pad - 2 if self.touch_bottom else int(H * 0.93))  # punto inferior central
        self.text = text_layer(TEXTOS[n - 1], n)
        self.bar = brand_bar() if n == 8 else None

    def frames(self):
        for i in range(self.N):
            t = i / (self.N - 1)
            z = 1 + 0.06 * t
            bg = self.bg.resize((int(W * z), int(H * z)), Image.BILINEAR)
            fr = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2, (bg.width - W) // 2 + W, (bg.height - H) // 2 + H))
            pop = back(i / 12) if i < 12 else 1
            dx, dy, rot = motion(self.n, t)
            sw, sh = int(self.stk.width * pop), int(self.stk.height * pop)
            st = self.stk.resize((max(sw, 1), max(sh, 1)), Image.BILINEAR) if pop != 1 else self.stk
            st = st.rotate(rot, resample=Image.BICUBIC, expand=True, center=(st.width / 2, st.height))
            fr.alpha_composite(st, (int(self.anchor[0] - st.width / 2 + dx), int(self.anchor[1] - st.height + dy)))
            if self.bar: fr.alpha_composite(self.bar)
            ta = ease((i - 6) / 12)
            if ta > 0:
                tl = self.text if ta >= 1 else Image.fromarray((np.array(self.text) * np.array([1, 1, 1, ta])).astype(np.uint8))
                fr.alpha_composite(tl, (0, int(30 * (1 - ta))))
            yield fr.convert("RGB")

class Intro:
    N = int(2.2 * FPS)
    def frames(self):
        base = Image.new("RGB", (W, H), (250, 232, 238)); d = ImageDraw.Draw(base)
        for x in range(0, W, 56): d.rectangle([x, 0, x + 27, H], fill=(246, 222, 230))
        rng = np.random.default_rng(3); sp = [(rng.integers(40, W - 40), rng.integers(80, H - 80), rng.uniform(0, 6.28)) for _ in range(26)]
        ft = font(SERIF, 230, 700); fs = font(SERIF, 64, 500); word = "Blogmas"; sub = "una mañana conmigo"
        for i in range(self.N):
            fr = base.copy(); d = ImageDraw.Draw(fr)
            for x, y, ph in sp:
                a = 0.5 + 0.5 * math.sin(ph + i / 5); r = 4 + 6 * a
                d.line([(x - r, y), (x + r, y)], fill=(222, 150, 180), width=3); d.line([(x, y - r), (x, y + r)], fill=(222, 150, 180), width=3)
            k = min(len(word), int(i / 3) + 1); tw = d.textlength(word, font=ft)
            d.text(((W - tw) / 2 + 6, 668), word[:k], font=ft, fill=(200, 160, 190))
            d.text(((W - tw) / 2, 660), word[:k], font=ft, fill=PLUM)
            if i > 22:
                a = ease((i - 22) / 12); c = tuple(int(250 + (v - 250) * a) for v in ROSE)
                sw = d.textlength(sub, font=fs) + 50; d.text(((W - sw) / 2, 935), sub, font=fs, fill=c)
                draw_heart(d, (W + sw) / 2 - 18, 975, 18, None, fill=c)
            if i > 12:
                s = 95 * back((i - 12) / 12) * (1 + 0.05 * math.sin(i / 3))
                ecg_heart(d, W / 2, 1210, s, PLUM)
            yield fr

class Outro:
    def __init__(self, path, start=16.6):
        self.path, self.start = path, start
        dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]))
        self.N = int((dur - start) * FPS) - 1
    def frames(self):
        p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-ss", str(self.start), "-i", self.path, "-vf", f"scale={W}:{H},fps={FPS}",
                              "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        last = None
        for _ in range(self.N):
            b = p.stdout.read(W * H * 3)
            if len(b) == W * H * 3: last = Image.frombytes("RGB", (W, H), b)
            yield last
        p.stdout.close(); p.wait()

def wave(A, B, u):
    """transición de ola: banda ciruela con borde rosa que barre de izquierda a derecha"""
    yy = np.arange(H)[:, None]; xx = np.arange(W)[None, :]
    X = -700 + (W + 1400) * ease(u)
    lead = X + 40 * np.sin(yy / 110 + u * 6); trail = lead - 520 + 30 * np.sin(yy / 90)
    a, b = np.array(A), np.array(B)
    out = np.where((xx > lead)[..., None], a, b).copy()
    band = (xx <= lead) & (xx > trail)
    out[band] = PLUM
    pinkband = (xx <= lead) & (xx > lead - 70)
    out[pinkband] = PINK
    return Image.fromarray(out)

segs = [Intro()] + [Scene(n) for n in range(1, 9)] + [Outro(REF)]
T = 14
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-shortest",
                       "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium", "-c:a", "aac", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
its = [s.frames() for s in segs]
for k, s in enumerate(segs):
    first = T if k > 0 else 0
    last = s.N - T if k < len(segs) - 1 else s.N
    for _ in range(first, last): ff.stdin.write(next(its[k]).tobytes())
    if k < len(segs) - 1:
        for j in range(T):
            ff.stdin.write(wave(next(its[k]), next(its[k + 1]), (j + 1) / (T + 1)).tobytes())
    print("segmento", k, "listo", flush=True)
ff.stdin.close(); ff.wait()
