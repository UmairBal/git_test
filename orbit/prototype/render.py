"""ORBIT - 3 second sample. Characters are fixed 'master assets' (functions with locked
specs); only pose/emotion parameters change per frame."""
import cairo, math, random, subprocess, sys

W, H, FPS, DUR = 1080, 1920, 30, 3.0
N = int(FPS * DUR)

def hexc(h, a=1.0):
    h = h.lstrip('#'); return (int(h[0:2],16)/255, int(h[2:4],16)/255, int(h[4:6],16)/255, a)

def lerp(a, b, t): return a + (b - a) * t
def lerpc(c1, c2, t): return tuple(lerp(x, y, t) for x, y in zip(c1, c2))
def ease(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)
def seg(t, a, b): return ease((t - a) / (b - a))

# ---------- LOCKED PALETTE (from character sheet) ----------
NYRA_SKIN, NYRA_EYE, NYRA_ROBE = hexc('#EEF4FF'), hexc('#C9D6E8'), hexc('#9FC3E6')
GLOW = {'calm': hexc('#FFFFFF'), 'love': hexc('#FFD27A'), 'fear': hexc('#FF5A5A'), 'sad': hexc('#3B5BDB')}
TOR_SKIN, TOR_EYE, TOR_SASH, TOR_ARMOR = hexc('#2B2B30'), hexc('#FF7A1A'), hexc('#8B1E1E'), hexc('#0E0E12')
EMBER = {'normal': hexc('#FF7A1A'), 'anger': hexc('#FFF3B0'), 'love': hexc('#4DA3FF'), 'hide': hexc('#40220F')}
GRUSK = hexc('#6B8E23')

random.seed(7)
STARS = [(random.random()*W, random.random()*H*0.75, random.random()*1.8+0.4, random.random()*6.28) for _ in range(260)]
DEBRIS = [(random.random()*W, 900+random.random()*700, random.random()*18+6, random.random()*6.28) for _ in range(14)]

def radial(ctx, x, y, r, col, a0=0.7):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, col[0], col[1], col[2], a0)
    g.add_color_stop_rgba(1, col[0], col[1], col[2], 0)
    ctx.set_source(g); ctx.arc(x, y, r, 0, 2*math.pi); ctx.fill()

def rock(ctx, cx, cy, w, h, seed):
    rnd = random.Random(seed)
    top = [(cx - w/2 + w*i/8, cy + rnd.uniform(-6, 6)) for i in range(9)]
    ctx.move_to(*top[0])
    for p in top[1:]: ctx.line_to(*p)
    ctx.line_to(cx + w*0.3, cy + h*0.55); ctx.line_to(cx + w*0.05, cy + h)
    ctx.line_to(cx - w*0.2, cy + h*0.6); ctx.close_path()
    g = cairo.LinearGradient(0, cy, 0, cy + h)
    g.add_color_stop_rgb(0, .23, .22, .30); g.add_color_stop_rgb(1, .06, .05, .10)
    ctx.set_source(g); ctx.fill()
    ctx.set_source_rgba(.55, .6, .85, .35); ctx.set_line_width(3)
    ctx.move_to(*top[0])
    for p in top[1:]: ctx.line_to(*p)
    ctx.stroke()

# ---------- MASTER ASSET: NYRA (7 heads) ----------
def nyra(ctx, fx, fy, glow, pulse):
    head = 70; Ht = head * 7
    radial(ctx, fx, fy - Ht*0.55, 330 + 25*pulse, glow, 0.38)
    hx, hy = fx + 6, fy - Ht + head*0.55
    # robe
    ctx.move_to(fx - 38, fy - Ht*0.76); ctx.line_to(fx + 40, fy - Ht*0.76)
    ctx.curve_to(fx + 60, fy - Ht*0.4, fx + 85, fy - 60, fx + 95, fy)
    ctx.line_to(fx - 85, fy); ctx.curve_to(fx - 75, fy - 60, fx - 55, fy - Ht*0.4, fx - 38, fy - Ht*0.76)
    g = cairo.LinearGradient(fx - 90, 0, fx + 95, 0)
    g.add_color_stop_rgba(0, *NYRA_ROBE[:3], 1); g.add_color_stop_rgba(1, *lerpc(NYRA_ROBE, glow, .35)[:3], 1)
    ctx.set_source(g); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, .25); ctx.set_line_width(3)
    for k in (-30, 0, 30):
        ctx.move_to(fx + k*0.4, fy - Ht*0.7); ctx.curve_to(fx + k, fy - Ht*0.4, fx + k*1.6, fy - 120, fx + k*2, fy - 6); ctx.stroke()
    skin = lerpc(NYRA_SKIN, glow, .22)
    # arms (sleeveless) - right arm reaches toward chest in fear
    ctx.set_source_rgba(*skin); ctx.set_line_width(20); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(fx - 40, fy - Ht*0.74); ctx.curve_to(fx - 70, fy - Ht*0.55, fx - 72, fy - Ht*0.45, fx - 62, fy - Ht*0.36); ctx.stroke()
    ctx.move_to(fx + 42, fy - Ht*0.74); ctx.curve_to(fx + 55, fy - Ht*0.62, fx + 30, fy - Ht*0.6, fx + 14, fy - Ht*0.64); ctx.stroke()
    # long neck
    ctx.set_line_width(26); ctx.move_to(hx - 4, hy + head*0.4); ctx.line_to(fx, fy - Ht*0.76); ctx.stroke()
    # collarbone star mark (left collarbone = viewer's right)
    sx, sy = fx + 22, fy - Ht*0.745
    radial(ctx, sx, sy, 26, glow, .9)
    ctx.set_source_rgba(1, 1, 1, 1); ctx.move_to(sx, sy - 9)
    for i in range(1, 10):
        a = -math.pi/2 + i*math.pi/5; r = 9 if i % 2 == 0 else 3.5
        ctx.line_to(sx + r*math.cos(a), sy + r*math.sin(a))
    ctx.close_path(); ctx.fill()
    # silver map-pendant
    ctx.set_source_rgba(.85, .88, .95, 1); ctx.set_line_width(2)
    ctx.move_to(fx - 20, fy - Ht*0.755); ctx.curve_to(fx - 15, fy - Ht*0.68, fx + 5, fy - Ht*0.68, fx + 10, fy - Ht*0.755); ctx.stroke()
    ctx.arc(fx - 4, fy - Ht*0.675, 9, 0, 2*math.pi); ctx.fill()
    ctx.set_source_rgba(.4, .5, .7, 1); ctx.set_line_width(1.5); ctx.arc(fx - 4, fy - Ht*0.675, 5, 0, 2*math.pi); ctx.stroke()
    # head
    ctx.save(); ctx.translate(hx, hy); ctx.scale(0.82, 1)
    ctx.arc(0, 0, head*0.55, 0, 2*math.pi); ctx.restore()
    ctx.set_source_rgba(*skin); ctx.fill()
    # three crystal ridges
    for i, (ox, hgt) in enumerate(((-16, 48), (0, 64), (16, 48))):
        ctx.move_to(hx + ox - 9, hy - head*0.38); ctx.line_to(hx + ox*1.3, hy - head*0.38 - hgt); ctx.line_to(hx + ox + 9, hy - head*0.38); ctx.close_path()
        cg = cairo.LinearGradient(0, hy - 100, 0, hy - 20)
        cg.add_color_stop_rgba(0, *glow[:3], .95); cg.add_color_stop_rgba(1, .85, .92, 1, .9)
        ctx.set_source(cg); ctx.fill_preserve(); ctx.set_source_rgba(1, 1, 1, .8); ctx.set_line_width(1.5); ctx.stroke()
    # large almond silver eyes (no pupils), turned slightly right toward Torvak
    for ex in (-12, 16):
        ctx.save(); ctx.translate(hx + ex, hy - 2); ctx.rotate(-0.25 if ex < 0 else 0.25)
        ctx.move_to(-13, 0); ctx.curve_to(-6, -11, 6, -11, 13, 0); ctx.curve_to(6, 9, -6, 9, -13, 0)
        ctx.set_source_rgba(*NYRA_EYE); ctx.fill(); ctx.restore()
        radial(ctx, hx + ex + 3, hy - 4, 6, (1, 1, 1), .9)

# ---------- MASTER ASSET: TORVAK (8.5 heads) ----------
CRACKS_L = [(0, 0), (8, 22), (-4, 44), (10, 70), (2, 96), (14, 120)]
CRACKS_R = [(0, 0), (-10, 26), (4, 50), (-8, 78), (6, 104)]
def crack(ctx, x0, y0, pts, col, s=1.0, w=4):
    ctx.set_line_width(w); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.move_to(x0 + pts[0][0]*s, y0 + pts[0][1]*s)
    for p in pts[1:]: ctx.line_to(x0 + p[0]*s, y0 + p[1]*s)
    ctx.set_source_rgba(col[0], col[1], col[2], .35); ctx.set_line_width(w*3.5); ctx.stroke_preserve()
    ctx.set_source_rgba(*col); ctx.set_line_width(w); ctx.stroke()

def torvak(ctx, fx, fy, ember, spear_a, breath):
    head = 84; Ht = head * 8.5
    radial(ctx, fx, fy - Ht*0.5, 300, ember, 0.16)
    sh_y = fy - Ht*0.8 + breath
    # legs
    ctx.set_source_rgba(*TOR_SKIN); ctx.set_line_width(50); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(fx - 40, fy - Ht*0.45); ctx.line_to(fx - 50, fy - 18); ctx.stroke()
    ctx.move_to(fx + 40, fy - Ht*0.45); ctx.line_to(fx + 52, fy - 18); ctx.stroke()
    # torso
    ctx.move_to(fx - 120, sh_y); ctx.line_to(fx + 120, sh_y); ctx.line_to(fx + 80, fy - Ht*0.42); ctx.line_to(fx - 80, fy - Ht*0.42); ctx.close_path()
    ctx.set_source_rgba(*TOR_SKIN); ctx.fill()
    # obsidian armour
    ctx.move_to(fx - 100, sh_y + 10); ctx.line_to(fx + 100, sh_y + 10); ctx.line_to(fx + 72, fy - Ht*0.5); ctx.line_to(fx, fy - Ht*0.46); ctx.line_to(fx - 72, fy - Ht*0.5); ctx.close_path()
    ag = cairo.LinearGradient(fx - 100, sh_y, fx + 100, fy - Ht*0.5)
    ag.add_color_stop_rgb(0, .2, .2, .26); ag.add_color_stop_rgb(.5, *TOR_ARMOR[:3]); ag.add_color_stop_rgb(1, .16, .16, .22)
    ctx.set_source(ag); ctx.fill()
    ctx.set_source_rgba(.5, .5, .6, .5); ctx.set_line_width(2); ctx.move_to(fx, sh_y + 14); ctx.line_to(fx, fy - Ht*0.47); ctx.stroke()
    # red sash diagonal
    ctx.move_to(fx + 95, sh_y + 8); ctx.line_to(fx + 120, sh_y + 40); ctx.line_to(fx - 70, fy - Ht*0.44); ctx.line_to(fx - 92, fy - Ht*0.48); ctx.close_path()
    ctx.set_source_rgba(*TOR_SASH); ctx.fill()
    # left arm (viewer's right) hangs, with cracks
    ctx.set_source_rgba(*TOR_SKIN); ctx.set_line_width(46)
    ctx.move_to(fx + 115, sh_y + 20); ctx.line_to(fx + 140, fy - Ht*0.45); ctx.stroke()
    crack(ctx, fx + 125, sh_y + 30, CRACKS_L, ember, 1.4)
    # right arm (viewer's left) holds spear, angle driven
    hand = (fx - 150 - 40*math.cos(spear_a), sh_y + 120 - 70*math.sin(spear_a) + 60)
    ctx.set_source_rgba(*TOR_SKIN); ctx.set_line_width(46)
    ctx.move_to(fx - 112, sh_y + 20); ctx.curve_to(fx - 150, sh_y + 60, hand[0] + 20, hand[1] - 30, *hand); ctx.stroke()
    crack(ctx, fx - 128, sh_y + 32, CRACKS_R, ember, 1.3)
    # spear
    L = 520; dx, dy = -math.cos(spear_a), math.sin(spear_a)
    tip = (hand[0] + dx*L*0.62, hand[1] + dy*L*0.62); butt = (hand[0] - dx*L*0.38, hand[1] - dy*L*0.38)
    ctx.set_source_rgba(.18, .12, .1, 1); ctx.set_line_width(10); ctx.move_to(*butt); ctx.line_to(*tip); ctx.stroke()
    px, py = -dy, dx
    ctx.move_to(tip[0] + dx*70, tip[1] + dy*70); ctx.line_to(tip[0] + px*16, tip[1] + py*16); ctx.line_to(tip[0] - px*16, tip[1] - py*16); ctx.close_path()
    ctx.set_source_rgba(.05, .05, .08, 1); ctx.fill_preserve(); ctx.set_source_rgba(*ember[:3], .9); ctx.set_line_width(2.5); ctx.stroke()
    ctx.set_source_rgba(*TOR_SKIN); ctx.arc(*hand, 26, 0, 2*math.pi); ctx.fill()
    # neck + head
    hx, hy = fx - 6, sh_y - head*0.55
    ctx.set_source_rgba(*TOR_SKIN); ctx.rectangle(hx - 30, hy, 60, head*0.6); ctx.fill()
    ctx.move_to(hx - 46, hy - 40); ctx.line_to(hx + 46, hy - 40); ctx.line_to(hx + 40, hy + 30); ctx.line_to(hx, hy + 52); ctx.line_to(hx - 40, hy + 30); ctx.close_path()
    ctx.fill()
    # horns: his LEFT intact (viewer's right), his RIGHT broken (viewer's left)
    ctx.set_source_rgba(.75, .7, .62, 1)
    ctx.move_to(hx + 30, hy - 38); ctx.curve_to(hx + 70, hy - 70, hx + 72, hy - 120, hx + 52, hy - 150); ctx.curve_to(hx + 56, hy - 100, hx + 44, hy - 70, hx + 18, hy - 40); ctx.close_path(); ctx.fill()
    ctx.move_to(hx - 30, hy - 38); ctx.curve_to(hx - 55, hy - 58, hx - 62, hy - 72, hx - 60, hy - 84); ctx.line_to(hx - 50, hy - 78); ctx.line_to(hx - 44, hy - 88); ctx.line_to(hx - 18, hy - 40); ctx.close_path(); ctx.fill()
    # deep-set glowing eyes
    for ex in (-18, 18):
        radial(ctx, hx + ex, hy - 6, 20, TOR_EYE, .8)
        ctx.set_source_rgba(1, .85, .5, 1); ctx.rectangle(hx + ex - 9, hy - 9, 18, 5); ctx.fill()
    # cheek crack on his left cheek (viewer's right)
    crack(ctx, hx + 24, hy + 2, [(0, 0), (8, 10), (4, 22), (12, 32)], ember, 1.0, 3)

# ---------- MASTER ASSET: GRUSK ----------
def grusk(ctx, x, y, tilt, blink):
    ctx.save(); ctx.translate(x, y); ctx.rotate(tilt)
    ctx.set_source_rgba(*lerpc(GRUSK, (0, 0, 0, 1), .35)); ctx.set_line_width(7); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(6):
        lx = -42 + i*17; ctx.move_to(lx, 20); ctx.line_to(lx + (i - 2.5)*4, 52); ctx.stroke()
    g = cairo.RadialGradient(-12, -16, 4, 0, 0, 52)
    g.add_color_stop_rgba(0, .62, .78, .32, 1); g.add_color_stop_rgba(1, *GRUSK[:3], 1)
    ctx.set_source(g); ctx.arc(0, 0, 48, 0, 2*math.pi); ctx.fill()
    ctx.set_source_rgba(1, 1, .95, 1); ctx.save(); ctx.scale(1, max(.08, 1 - blink)); ctx.arc(0, -6, 20, 0, 2*math.pi); ctx.restore(); ctx.fill()
    if blink < .8:
        ctx.set_source_rgba(.08, .08, .1, 1); ctx.arc(8, -6, 9, 0, 2*math.pi); ctx.fill()
        ctx.set_source_rgba(1, 1, 1, 1); ctx.arc(11, -9, 3, 0, 2*math.pi); ctx.fill()
    ctx.restore()

def frame(i):
    t = i / FPS
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); ctx = cairo.Context(surf)
    # slow push-in camera
    z = 1 + 0.05 * ease(t / DUR)
    ctx.translate(W/2, H*0.55); ctx.scale(z, z); ctx.translate(-W/2, -H*0.55)
    # sky
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, .02, .02, .07); g.add_color_stop_rgb(.55, .07, .04, .16); g.add_color_stop_rgb(1, .02, .01, .04)
    ctx.set_source(g); ctx.paint()
    for sx, sy, r, ph in STARS:
        ctx.set_source_rgba(1, 1, 1, .4 + .4*math.sin(ph + t*3)); ctx.arc(sx, sy, r, 0, 2*math.pi); ctx.fill()
    # Velora (glass world) top-left, Kharun (fire world) top-right
    radial(ctx, 210, 330, 330, (.6, .75, 1), .35)
    pg = cairo.RadialGradient(170, 280, 20, 210, 330, 210)
    pg.add_color_stop_rgb(0, .95, .97, 1); pg.add_color_stop_rgb(1, .45, .6, .9)
    ctx.set_source(pg); ctx.arc(210, 330, 200, 0, 2*math.pi); ctx.fill()
    radial(ctx, 900, 520, 300, (1, .35, .1), .3)
    ctx.set_source_rgb(.12, .08, .08); ctx.arc(900, 520, 170, 0, 2*math.pi); ctx.fill()
    ctx.save(); ctx.arc(900, 520, 170, 0, 2*math.pi); ctx.clip()
    ctx.set_source_rgba(1, .45, .1, .85); ctx.set_line_width(5)
    for k in range(5):
        y0 = 400 + k*55; ctx.move_to(720, y0)
        for xx in range(720, 1090, 40): ctx.line_to(xx, y0 + 18*math.sin(xx*0.05 + k))
        ctx.stroke()
    ctx.restore()
    # floating debris
    for dx, dy, r, ph in DEBRIS:
        rock(ctx, dx, dy + 10*math.sin(t*1.5 + ph), r*3, r*2, int(ph*100))
    # emotion timeline
    spear = lerp(0.12, -1.45, seg(t, 0.9, 2.0))        # aimed at Nyra -> lowered
    ember = lerpc(EMBER['normal'], EMBER['love'], seg(t, 1.2, 2.3))
    glow = lerpc(GLOW['fear'], GLOW['calm'], seg(t, 1.6, 2.8))
    pulse = math.sin(t * 14) * (1 - seg(t, 1.6, 2.6))
    # bridge rocks
    bob = lambda ph: 8*math.sin(t*1.8 + ph)
    rock(ctx, 300, 1360 + bob(0), 360, 220, 1)
    rock(ctx, 560, 1400 + bob(1.3), 150, 90, 2)
    rock(ctx, 790, 1390 + bob(2.1), 400, 230, 3)
    nyra(ctx, 300, 1362 + bob(0), glow, pulse)
    torvak(ctx, 800, 1392 + bob(2.1), ember, spear, 3*math.sin(t*2.4))
    blink = max(0, 1 - abs(t - 2.4) * 10)
    grusk(ctx, 640 + 0, 1340 + bob(2.1), 0.32 * seg(t, 1.9, 2.4), blink)
    # title fade
    ta = seg(t, 2.2, 2.9)
    if ta > 0:
        ctx.identity_matrix()
        ctx.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(110)
        e = ctx.text_extents('ORBIT')
        radial(ctx, W/2, 1660, 260, (.3, .6, 1), .25*ta)
        ctx.set_source_rgba(.9, .95, 1, ta); ctx.move_to(W/2 - e.width/2 - e.x_bearing, 1700); ctx.show_text('ORBIT')
    return surf.get_data()

if __name__ == '__main__':
    if len(sys.argv) > 1:  # preview stills
        for t in map(float, sys.argv[1:]):
            i = int(t*FPS); frame(i)
            s = cairo.ImageSurface.create_for_data(bytearray(frame(i)), cairo.FORMAT_RGB24, W, H)
            s.write_to_png(f'/home/claude/orbit/still_{t}.png')
        sys.exit()
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '/home/claude/orbit/tmp_orbit.mp4'], stdin=subprocess.PIPE)
    for i in range(N): p.stdin.write(bytes(frame(i)))
    p.stdin.close(); sys.exit(p.wait())
