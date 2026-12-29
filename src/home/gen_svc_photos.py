"""Crops the service photos to one shape (480 by 300) and writes them small to assets/svc/. The screen copies of the originals
are the input; source, author and licence of each photo are in SVC_PHOTOS in build.py. Usage: gen_svc_photos.py <folder of originals> <out>"""
import os, sys
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps
src, out = sys.argv[1:3]
os.makedirs(out, exist_ok=True)
W, H = 480, 300
CROP = {  # left, top, width; the height follows from the shape
    "driving-licence.jpg": ("licence.jpg", 365, 440, 610), "ntc-esim": ("ntc.jpg", 100, 60, 1050), "police-report": ("police.jpg", 640, 165, 528),
    "pan": ("pan.jpg", 330, 425, 650), "noc": ("noc.jpg", 300, 305, 740), "loksewa": ("loksewa.png", 60, 145, 840),
    "traffic-fine": ("traffic.jpg", 190, 326, 562), "rates": ("rates.jpg", 200, 195, 800), "passport-status": ("ppstatus.jpg", 270, 268, 600),
    "ciaa": ("ciaa.jpg", 240, 205, 880), "hello-sarkar": ("sarkar.jpg", 80, 115, 1105), "postal": ("postal.jpg", 280, 62, 700), "imei": ("imei.jpg", 62, 66, 1100)}
LIGHT = {"pan": 1.12, "postal": 1.18, "passport-status": 1.22, "loksewa": 1.12, "driving-licence": 1.1, "ciaa": 1.05}

def save(im, name):
    im = im.convert("RGB")
    im.save(f"{out}/{name}.webp", quality=74, method=6)
    print(name, os.path.getsize(f"{out}/{name}.webp"))

for name, (f, x, y, w) in CROP.items():
    name = name.replace(".jpg", "")
    im = Image.open(f"{src}/{f}").convert("RGB")
    h = round(w * H / W)
    assert x + w <= im.width and y + h <= im.height, name
    if name == "traffic-fine":  # the number plates in the picture are made unreadable
        for box in ((765, 543, 838, 577), (172, 476, 212, 506), (905, 465, 945, 492)):
            im.paste(im.crop(box).filter(ImageFilter.GaussianBlur(7)), box[:2])
    im = im.crop((x, y, x + w, y + h)).resize((W, H), Image.LANCZOS)
    im = ImageEnhance.Brightness(im).enhance(LIGHT.get(name, 1.0))
    save(im.filter(ImageFilter.UnsharpMask(1.2, 60, 2)), name)

def ground():
    """GovTech Nepal ground for a document shown whole: pale blue, a little deeper at the foot."""
    g = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(g)
    for y in range(H):
        t = y / H
        d.line((0, y, W, y), fill=tuple(round(a + (b - a) * t) for a, b in zip((234, 240, 252), (190, 206, 238))))
    return g

def document(name, im, height, radius):
    k = 3
    im = im.resize((round(im.width * height * k / im.height), height * k), Image.LANCZOS)
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius * k, fill=255)
    big = ground().resize((W * k, H * k))
    x, y = (big.width - im.width) // 2, (big.height - im.height) // 2
    sh = Image.new("L", big.size, 0)
    sh.paste(m, (x, y + 7 * k))
    sh = sh.filter(ImageFilter.GaussianBlur(8 * k)).point(lambda v: v * 0.45)
    big = Image.composite(Image.new("RGB", big.size, (0, 30, 90)), big, sh)
    big.paste(im, (x, y), m)
    save(big.resize((W, H), Image.LANCZOS), name)

document("passport", Image.open(f"{src}/passport.jpg").convert("RGB").crop((314, 2, 962, 946)), 268, 7)
document("enid", Image.open(f"{src}/enid.jpg").convert("RGB").crop((40, 112, 1236, 837)), 236, 12)
