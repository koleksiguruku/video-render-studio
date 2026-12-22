#!/usr/bin/env python3
"""Builder Hawsi v2: karakter cutout transparan (rembg isnet) menyatu di
dunia cutaway sumur resapan. Tanpa kartu/frame. Pillow, gratis, 720x1280."""
import base64, io, math, os, pathlib, random
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "out" / "frames"; OUT.mkdir(parents=True, exist_ok=True)
W, H, FPS, DUR = 720, 1280, 30, 10
GROUND_Y = 828  # garis kaki karakter di halaman

def font(sz):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()

def load_pose(name):
    data = base64.b64decode((ROOT / "assets" / f"{name}.png.b64").read_text())
    im = Image.open(io.BytesIO(data)).convert("RGBA")
    # selaraskan warna dengan latar: sedikit turun saturasi/terang
    rgb = ImageEnhance.Color(im.convert("RGB")).enhance(0.93)
    rgb = ImageEnhance.Brightness(rgb).enhance(0.99)
    rgb.putalpha(im.getchannel("A"))
    return rgb

POSES = {n: load_pose(n) for n in ["jempol","tandai","ukur","gali","cincin","siram","penutup"]}
# pose, label, subtitle, tinggi target, x tengah karakter
SHOTS = [
    ("jempol",  "SUMUR RESAPAN",   "Gali lubang ini, halaman tidak banjir lagi.", 640, 300),
    ("tandai",  "TANDAI DULU",     "Tapi lubang asal gali cuma jadi kubangan.",   470, 320),
    ("gali",    "GALI YANG BENAR", "Hujan deras, airnya meluap ke teras.",        470, 320),
    ("cincin",  "CINCIN BETON",    "Kenapa? Tanah liat itu rapat.",               560, 330),
    ("siram",   "AIR MERESAP",     "Air tidak turun. Dia cuma menunggu.",         520, 360),
    ("penutup", "HAWSI BUILT IT",  "Makanya, bangun yang benar.",                 505, 305),
]

def background(t):
    rng = random.Random(7)
    im = Image.new("RGB", (W, H), (135, 195, 235))
    d = ImageDraw.Draw(im, "RGBA")
    for y in range(800):
        d.line([(0, y), (W, y)], fill=(int(105+80*y/800), int(175+55*y/800), int(232-25*y/800)))
    par = int(-16 * math.sin(t * 0.65))          # parallax kamera
    zoom = 1 + 0.02 * math.sin(t * 0.9)
    for i, (cx, cy, s) in enumerate([(120,150,70),(520,105,90),(335,225,52)]):
        x = (cx + t*(9+i*4)) % (W+240) - 120
        for dx, dy, r in [(0,0,s),(s*.7,9,s*.7),(-s*.7,11,s*.62)]:
            d.ellipse([x+dx-r, cy+dy-r*.42, x+dx+r, cy+dy+r*.42], fill=(255,255,255,220))
    # rumah kiri belakang
    d.rectangle([18+par, 452, 292+par, 792], fill=(246,238,220))
    d.polygon([(-4+par,468),(155+par,338),(314+par,468)], fill=(166,72,45))
    d.polygon([(20+par,468),(155+par,368),(290+par,468)], fill=(186,88,55))
    d.rectangle([112+par, 586, 198+par, 792], fill=(122,84,50))
    d.rectangle([218+par, 516, 278+par, 596], fill=(96,164,212), outline=(255,255,255), width=5)
    d.rectangle([44+par, 516, 96+par, 580], fill=(96,164,212), outline=(255,255,255), width=5)
    # pohon kanan + semak
    d.rectangle([628-par, 575, 652-par, 800], fill=(110,76,45))
    for cx, cy, r in [(640,470,105),(575,525,72),(700,530,78)]:
        d.ellipse([cx-r-par, cy-r, cx+r-par, cy+r], fill=(58,146,66))
        d.ellipse([cx-r*.6-par, cy-r*.75, cx+r*.35-par, cy+r*.1], fill=(84,172,82))
    # halaman rumput bertekstur sampai garis kaki
    d.rectangle([0, 760, W, 862], fill=(76,166,70))
    d.rectangle([0, 760, W, 786], fill=(96,188,84))
    for _ in range(900):
        x, y = rng.randrange(W), rng.randrange(762, 862)
        d.line([(x, y), (x+rng.randrange(-3,4), y-rng.randrange(4,11))],
               fill=(52+rng.randrange(50), 140+rng.randrange(60), 55), width=2)
    # cutaway tanah di bawah halaman
    for y0, y1, c in [(862,968,(124,84,50)),(968,1088,(168,94,58)),
                      (1088,1196,(216,180,118)),(1196,1280,(152,122,90))]:
        d.rectangle([0, y0, W, y1], fill=c)
    for _ in range(700):
        x, y = rng.randrange(W), rng.randrange(868, 1272)
        d.ellipse([x, y, x+rng.randrange(3,9), y+3], fill=(0,0,0,32))
    # sumur cutaway kanan: cincin beton + air naik
    sx = 512
    d.rounded_rectangle([sx, 812, sx+176, 1152], 16, fill=(182,182,178), outline=(122,122,118), width=5)
    d.ellipse([sx+6, 796, sx+170, 852], fill=(74,50,32))
    d.ellipse([sx+22, 806, sx+154, 842], fill=(52,36,22))
    level = 1124 - int(225 * min(1, max(0, (t-5.5)/4.0)))
    d.rectangle([sx+14, level, sx+162, 1140], fill=(52,140,220,220))
    for yy in range(878, 1120, 52):
        d.ellipse([sx+24, yy, sx+40, yy+16], fill=(92,92,88))
        d.ellipse([sx+136, yy+20, sx+152, yy+36], fill=(92,92,88))
    # pipa talang rumah ke sumur
    d.line([(292,478),(292,742),(sx+58,796)], fill=(250,250,250), width=13)
    d.line([(292,478),(292,742),(sx+58,796)], fill=(205,215,222), width=4)
    if t > 6.2:
        for i in range(7):
            yy = 782 + int(((t*260)+i*46) % 200)
            d.ellipse([sx+50, yy, sx+66, yy+18], fill=(84,178,248,235))
    if zoom != 1:
        nw, nh = int(W*zoom), int(H*zoom)
        im = im.resize((nw, nh), Image.LANCZOS).crop(
            ((nw-W)//2, (nh-H)//2, (nw-W)//2+W, (nh-H)//2+H))
    return im

def foreground(im, t):
    """Gundukan tanah + rumput depan menutup kaki: karakter tertanam."""
    d = ImageDraw.Draw(im, "RGBA")
    rng = random.Random(11)
    d.ellipse([-60, 806, 470, 900], fill=(110,76,46))
    d.ellipse([300, 818, 780, 902], fill=(122,84,50))
    for _ in range(420):
        x, y = rng.randrange(W), rng.randrange(820, 896)
        d.ellipse([x, y, x+rng.randrange(3,10), y+4], fill=(0,0,0,38))
    for _ in range(260):
        x = rng.randrange(W); y = rng.randrange(812, 866)
        d.line([(x, y), (x+rng.randrange(-4,5), y-rng.randrange(8,20))],
               fill=(58+rng.randrange(45), 150+rng.randrange(55), 58), width=3)
    return im

def wrap(draw, text, fnt, maxw):
    lines, cur = [], ""
    for w in text.split():
        trial = (cur+" "+w).strip()
        if draw.textlength(trial, font=fnt) <= maxw: cur = trial
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

for frame in range(FPS*DUR):
    t = frame / FPS
    shot = min(len(SHOTS)-1, int(t / (DUR/len(SHOTS))))
    local = t - shot*(DUR/len(SHOTS))
    pose_name, label, subtitle, target_h, cx = SHOTS[shot]
    im = background(t)
    d = ImageDraw.Draw(im, "RGBA")

    pose = POSES[pose_name]
    scale = target_h / pose.size[1] * (1 + 0.012*math.sin(t*3.0))
    pw, ph = int(pose.size[0]*scale), int(pose.size[1]*scale)
    sprite = pose.resize((pw, ph), Image.LANCZOS)
    sway = int(7*math.sin(t*1.7 + shot*1.3))
    bob = int(3*math.sin(t*4.2))            # kecil: kaki tetap menapak
    x = cx - pw//2 + sway
    y = GROUND_Y - ph + bob
    if local < 0.30:                        # melangkah masuk, kaki di tanah
        x += int((0.30-local)/0.30 * 70)
        y -= int(abs(math.sin(local/0.30*math.pi)) * 10)
    # bayangan kontak elips di bawah kaki, mengikuti posisi/skala
    sh = Image.new("RGBA", (W, H), (0,0,0,0))
    sd = ImageDraw.Draw(sh)
    sd.ellipse([cx-pw*0.34+sway, GROUND_Y-16, cx+pw*0.34+sway, GROUND_Y+22],
               fill=(20,40,18,120))
    im.paste(Image.alpha_composite(im.convert("RGBA"),
             sh.filter(ImageFilter.GaussianBlur(9))).convert("RGB"), (0,0))
    im.paste(sprite, (x, y), sprite)        # cutout transparan, tanpa kartu
    im = foreground(im, t)
    d = ImageDraw.Draw(im, "RGBA")

    if pose_name == "gali":
        for i in range(26):
            px = 330 + int((i*47 + t*180) % 240) - 50
            py = 812 - int(((t*230)+i*31) % 140)
            d.ellipse([px, py, px+9, py+7], fill=(150,105,65,205))
    if pose_name == "siram":
        for i in range(22):
            px = 520 + int((i*29 + t*120) % 110)
            py = 742 + int(((t*300)+i*37) % 150)
            d.ellipse([px, py, px+7, py+12], fill=(90,185,250,225))

    lf = font(30); tw = d.textlength(label, font=lf)
    d.rounded_rectangle([34,96,34+tw+36,148], 14, fill=(18,38,58,215))
    d.text((52,106), label, font=lf, fill=(255,209,80))
    wf = font(27); wtxt = "@hai.hawsi"; ww = d.textlength(wtxt, font=wf)
    d.text(((W-ww)/2+2,34), wtxt, font=wf, fill=(0,0,0,120))
    atw = d.textlength("@", font=wf)
    d.text(((W-ww)/2,32), "@", font=wf, fill=(242,193,78,235))
    d.text(((W-ww)/2+atw,32), "hai.hawsi", font=wf, fill=(255,255,255,235))
    sf = font(36); lines = wrap(d, subtitle, sf, 600)
    bh = len(lines)*46 + 26
    d.rounded_rectangle([46,H-190-bh,W-46,H-190], 20, fill=(8,18,30,218))
    for i, line in enumerate(lines):
        lw = d.textlength(line, font=sf)
        d.text(((W-lw)/2, H-190-bh+14+i*46), line, font=sf, fill=(255,255,255))
    d.rectangle([0,H-10,int(W*t/DUR),H], fill=(242,193,78))
    im.save(OUT / f"f{frame:04d}.jpg", quality=92)
    if frame % 60 == 0: print("frame", frame)
print("SELESAI", FPS*DUR, "frame")
