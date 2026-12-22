#!/usr/bin/env python3
"""Builder Hawsi 10 detik: sprite pose dari lembar karakter di dunia cutaway.
Deterministik, Pillow saja, gratis. Render 720x1280 30fps."""
import base64, io, math, os, pathlib, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "out" / "frames"; OUT.mkdir(parents=True, exist_ok=True)
W, H, FPS, DUR = 720, 1280, 30, 10
random.seed(7)

def font(sz, bold=True):
    paths = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
             "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
    for p in paths:
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()

def load_pose(name):
    data = base64.b64decode((ROOT / "assets" / f"{name}.jpg.b64").read_text())
    return Image.open(io.BytesIO(data)).convert("RGB")

POSES = {n: load_pose(n) for n in ["jempol","tandai","ukur","gali","cincin","siram","penutup"]}

# shot: (pose, label, subtitle)
SHOTS = [
    ("jempol",  "SUMUR RESAPAN",   "Gali lubang ini, halaman tidak banjir lagi."),
    ("tandai",  "TANDAI DULU",     "Tapi lubang asal gali cuma jadi kubangan."),
    ("gali",    "GALI YANG BENAR", "Hujan deras, airnya meluap ke teras."),
    ("cincin",  "CINCIN BETON",    "Kenapa? Tanah liat itu rapat."),
    ("siram",   "AIR MERESAP",     "Air tidak turun. Dia cuma menunggu."),
    ("penutup", "HAWSI BUILT IT",  "Makanya, bangun yang benar."),
]

def rounded(im, rad=36):
    mask = Image.new("L", im.size, 0)
    d = ImageDraw.Draw(mask)
    d.rounded_rectangle([0,0,im.size[0]-1,im.size[1]-1], rad, fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(1.2))
    out = Image.new("RGBA", im.size, (0,0,0,0))
    out.paste(im, (0,0)); out.putalpha(mask)
    return out

def background(t, shot_idx):
    # langit gradien
    im = Image.new("RGB", (W,H), (135,195,235))
    d = ImageDraw.Draw(im, "RGBA")
    for y in range(760):
        r = int(120 + 70*y/760); g = int(185 + 45*y/760); b = int(235 - 20*y/760)
        d.line([(0,y),(W,y)], fill=(r,g,b))
    # awan bergerak
    for i,(cx,cy,s) in enumerate([(120,150,70),(520,110,90),(330,230,55)]):
        x = (cx + t*(8+i*4)) % (W+220) - 110
        for dx,dy,r in [(0,0,s),(s*0.7,8,s*0.7),(-s*0.7,10,s*0.65)]:
            d.ellipse([x+dx-r,cy+dy-r*0.45,x+dx+r,cy+dy+r*0.45], fill=(255,255,255,215))
    # rumah kiri belakang, kamera geser halus (parallax)
    par = int(-14*math.sin(t*0.7))
    d.rectangle([30+par,430,300+par,720], fill=(245,238,222))
    d.polygon([(10+par,445),(165+par,330),(320+par,445)], fill=(165,72,45))
    d.rectangle([120+par,560,205+par,720], fill=(120,82,50))
    d.rectangle([225+par,500,285+par,575], fill=(90,160,210))
    # pohon kanan
    d.rectangle([620-par,560,645-par,760], fill=(110,76,45))
    d.ellipse([545-par,400,720-par,600], fill=(62,150,70))
    # rumput + cutaway tanah
    d.rectangle([0,720,W,790], fill=(78,170,72))
    layers = [(790,900,(122,82,50)),(900,1030,(165,92,58)),(1030,1160,(214,178,116)),(1160,1280,(150,120,88))]
    for y0,y1,c in layers: d.rectangle([0,y0,W,y1], fill=c)
    for _ in range(260):
        x,y = random.randrange(W), random.randrange(800,1260)
        d.ellipse([x,y,x+5,y+3], fill=(0,0,0,35))
    # sumur cutaway kanan bawah, air naik bertahap
    sx = 505
    d.rounded_rectangle([sx,760,sx+170,1130], 18, fill=(178,178,174), outline=(120,120,116), width=5)
    d.ellipse([sx+8,748,sx+162,800], fill=(70,48,30))
    level = 1090 - int(210*min(1,max(0,(t-5.5)/4.0)))
    d.rectangle([sx+14,level,sx+156,1118], fill=(52,140,220,215))
    for yy in range(830,1100,54):
        d.ellipse([sx+22,yy,sx+38,yy+16], fill=(90,90,86))
        d.ellipse([sx+132,yy+20,sx+148,yy+36], fill=(90,90,86))
    # pipa talang ke sumur
    d.line([(300,470),(300,735),(sx+60,735)], fill=(250,250,250), width=15)
    if t > 6.2:
        for i in range(7):
            yy = 735 + int(((t*260)+i*46) % 210)
            d.ellipse([sx+52,yy,sx+68,yy+18], fill=(80,175,245,230))
    return im

def wrap(draw, text, fnt, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur+" "+w).strip()
        if draw.textlength(trial, font=fnt) <= maxw: cur = trial
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

for frame in range(FPS*DUR):
    t = frame / FPS
    shot = min(len(SHOTS)-1, int(t / (DUR/len(SHOTS))))
    local = t - shot*(DUR/len(SHOTS))
    pose_name, label, subtitle = SHOTS[shot]
    im = background(t, shot)
    d = ImageDraw.Draw(im, "RGBA")

    # sprite pose: bobbing + condong + napas skala, bukan still diam
    pose = POSES[pose_name].copy()
    target_h = 700 if pose_name in ("jempol",) else 560
    scale = target_h / pose.size[1] * (1 + 0.018*math.sin(t*3.1))
    pose = pose.resize((int(pose.size[0]*scale), int(pose.size[1]*scale)), Image.LANCZOS)
    card = rounded(pose, 40)
    angle = 1.6*math.sin(t*2.2 + shot)
    card = card.rotate(angle, expand=True, resample=Image.BICUBIC)
    bob = int(9*math.sin(t*4.2))
    sway = int(10*math.sin(t*1.7 + shot*1.3))
    x = (W - card.size[0])//2 + sway - (70 if shot >= 3 else 0)
    y = 150 + bob
    # masuk meluncur di awal shot
    if local < 0.28:
        x += int((0.28-local)/0.28 * 90)
    shadow = Image.new("RGBA", card.size, (0,0,0,0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle([8,10,card.size[0]-8,card.size[1]-4], 40, fill=(0,0,0,105))
    shadow = shadow.filter(ImageFilter.GaussianBlur(10))
    im.paste(shadow, (x+8,y+14), shadow)
    im.paste(card, (x,y), card)
    d = ImageDraw.Draw(im, "RGBA")
    d.rounded_rectangle([x+3,y+3,x+card.size[0]-4,y+card.size[1]-4], 40, outline=(255,255,255,235), width=6)

    # partikel debu saat menggali, percik saat menyiram
    if pose_name == "gali":
        for i in range(26):
            px = 300 + int((i*47 + t*180) % 260) - 60
            py = 760 - int(((t*230)+i*31) % 150)
            d.ellipse([px,py,px+9,py+7], fill=(150,105,65,200))
    if pose_name == "siram":
        for i in range(22):
            px = 470 + int((i*29 + t*120) % 120)
            py = 700 + int(((t*300)+i*37) % 190)
            d.ellipse([px,py,px+7,py+12], fill=(90,185,250,220))

    # label bagian
    lf = font(30)
    tw = d.textlength(label, font=lf)
    d.rounded_rectangle([34,96,34+tw+36,148], 14, fill=(18,38,58,215))
    d.text((52,106), label, font=lf, fill=(255,209,80))

    # watermark varian B atas-tengah
    wf = font(27)
    wtxt = "@hai.hawsi"
    ww = d.textlength(wtxt, font=wf)
    d.text(((W-ww)/2+2,34), wtxt, font=wf, fill=(0,0,0,120))
    # @ emas, sisanya putih: gambar dua bagian
    atw = d.textlength("@", font=wf)
    d.text(((W-ww)/2,32), "@", font=wf, fill=(242,193,78,235))
    d.text(((W-ww)/2+atw,32), "hai.hawsi", font=wf, fill=(255,255,255,235))

    # subtitle bawah zona aman
    sf = font(36)
    lines = wrap(d, subtitle, sf, 600)
    bh = len(lines)*46 + 26
    d.rounded_rectangle([46,H-190-bh,W-46,H-190], 20, fill=(8,18,30,218))
    for i,line in enumerate(lines):
        lw = d.textlength(line, font=sf)
        d.text(((W-lw)/2, H-190-bh+14+i*46), line, font=sf, fill=(255,255,255))
    # progress bar
    d.rectangle([0,H-10,int(W*t/DUR),H], fill=(242,193,78))
    im.save(OUT / f"f{frame:04d}.jpg", quality=90)
    if frame % 60 == 0: print("frame", frame)
print("SELESAI", FPS*DUR, "frame")
