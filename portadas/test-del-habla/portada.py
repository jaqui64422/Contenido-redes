import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
D = "/tmp/claude-0/s/694161254832/scratchpad/"
W, H = 1080, 1920
_p = Image.open(D + "portada/gym_2.0.png").convert("RGB").resize((W, H)); _z = 1.14; _cw, _ch = W / _z, H / _z
photo = _p.resize((W, H), Image.LANCZOS, box=((W - _cw) / 2, H - _ch, (W + _cw) / 2, H))
photo = ImageEnhance.Contrast(ImageEnhance.Color(photo).enhance(0.75)).enhance(1.05)
def grad(top, bottom, a_top, a_mid, a_bot):
    y = np.linspace(0, 1, H)[:, None]
    col = np.array(top)[None, None, :] * (1 - y[..., None]) + np.array(bottom)[None, None, :] * y[..., None]
    a = np.where(y < 0.5, a_top + (a_mid - a_top) * (y / 0.5), a_mid + (a_bot - a_mid) * ((y - 0.5) / 0.5))
    arr = np.zeros((H, W, 4), np.uint8)
    arr[..., :3] = np.broadcast_to(col, (H, W, 3)); arr[..., 3] = (np.broadcast_to(a, (H, W)) * 255).astype(np.uint8)
    return Image.fromarray(arr, "RGBA")
def cover(top, bottom, accent, name, sub_col=(255, 255, 255)):
    im = photo.convert("RGBA")
    im.alpha_composite(grad(top, bottom, 0.55, 0.30, 0.88))
    d = ImageDraw.Draw(im)
    big = ImageFont.truetype(D + "fonts/Poppins-ExtraBold.ttf", 128)
    sub = ImageFont.truetype(D + "fonts/Poppins-Light.ttf", 50)
    x = 80
    d.text((x, 1150), "TEST DEL", font=big, fill="white")
    d.text((x, 1285), "HABLA", font=big, fill="white")
    d.text((x + 4, 1450), "¿TU EJERCICIO CUIDA", font=sub, fill=sub_col)
    d.text((x + 4, 1512), "TU CORAZÓN?", font=sub, fill=sub_col)
    d.rectangle([x + 4, 1120, x + 120, 1128], fill=accent)
    im.convert("RGB").save(D + f"portada/{name}.png")
    im.convert("RGB").save(D + f"portada/{name}.jpg", quality=92)
cover((150, 110, 200), (60, 170, 175), (255, 255, 255), "portada-tiktok-lila-turquesa")
cover((106, 42, 104), (62, 22, 64), (194, 128, 111), "portada-tiktok-ciruela", (240, 214, 205))
# vista como en la cuadrícula (recorte 3:4 centrado)
for n in ("portada-tiktok-lila-turquesa", "portada-tiktok-ciruela"):
    im = Image.open(D + f"portada/{n}.png"); g = im.crop((0, 240, 1080, 1680)).resize((384, 512))
    g.save(D + f"portada/{n}-grid.jpg")
a = Image.open(D + "portada/portada-tiktok-lila-turquesa-grid.jpg"); b = Image.open(D + "portada/portada-tiktok-ciruela-grid.jpg")
f1 = Image.open(D + "portada/portada-tiktok-lila-turquesa.png").resize((288, 512)); f2 = Image.open(D + "portada/portada-tiktok-ciruela.png").resize((288, 512))
s = Image.new("RGB", (288 * 2 + 384 * 2 + 30, 512), "white")
for i, im in enumerate([f1, a, f2, b]): s.paste(im, ([0, 288, 672 + 30, 960 + 30][i] if i else 0, 0))
s.paste(a, (288, 0)); s.paste(f2, (672 + 30, 0)); s.paste(b, (960 + 30, 0))
s.save(D + "portada/compare.jpg")
