"""Stand-in pictures for Chocolate Chunk Cookies and Mini Cakes, in the warm peach look of the
existing product photos. Replace with real photos when available."""
import math, random
import cairocffi as cairo

W, H = 712, 534

def background(cr):
    g = cairo.RadialGradient(W*0.5, H*0.45, 40, W*0.5, H*0.5, W*0.75)
    g.add_color_stop_rgb(0, 1.0, 0.93, 0.86)
    g.add_color_stop_rgb(1, 0.96, 0.82, 0.70)
    cr.set_source(g); cr.paint()

def shadow(cr, cx, cy, rx, ry, a=0.28):
    for i in range(14):
        k = 1 + i*0.06
        cr.save(); cr.translate(cx, cy); cr.scale(rx*k, ry*k)
        cr.arc(0, 0, 1, 0, 2*math.pi); cr.restore()
        cr.set_source_rgba(0.45, 0.22, 0.08, a/14); cr.fill()

def cookie(cr, cx, cy, r, seed):
    rnd = random.Random(seed)
    shadow(cr, cx+8, cy+r*0.55, r*1.02, r*0.42)
    # edge (thickness)
    cr.save(); cr.translate(cx, cy+r*0.16); cr.scale(1, 0.5)
    cr.arc(0, 0, r, 0, 2*math.pi); cr.restore()
    cr.set_source_rgb(0.62, 0.36, 0.16); cr.fill()
    # top surface with irregular edge
    cr.save(); cr.translate(cx, cy); cr.scale(1, 0.5)
    n = 48
    for i in range(n+1):
        a = 2*math.pi*i/n
        rr = r*(1 + rnd.uniform(-0.035, 0.035))
        (cr.move_to if i == 0 else cr.line_to)(rr*math.cos(a), rr*math.sin(a))
    cr.close_path(); cr.restore()
    g = cairo.RadialGradient(cx-r*0.3, cy-r*0.2, r*0.1, cx, cy, r*1.1)
    g.add_color_stop_rgb(0, 0.90, 0.68, 0.42)
    g.add_color_stop_rgb(0.7, 0.80, 0.54, 0.28)
    g.add_color_stop_rgb(1, 0.66, 0.40, 0.18)
    cr.set_source(g); cr.fill_preserve()
    cr.save(); cr.clip()
    # crackle texture
    for _ in range(70):
        a = rnd.uniform(0, 2*math.pi); d = r*math.sqrt(rnd.random())*0.95
        x, y = cx + d*math.cos(a), cy + d*math.sin(a)*0.5
        cr.set_source_rgba(0.55, 0.30, 0.12, rnd.uniform(0.10, 0.25))
        cr.set_line_width(rnd.uniform(1.2, 2.4))
        cr.move_to(x, y); cr.rel_curve_to(rnd.uniform(-8, 8), rnd.uniform(-3, 3), rnd.uniform(-10, 10), rnd.uniform(-4, 4), rnd.uniform(-16, 16), rnd.uniform(-5, 5))
        cr.stroke()
    # a few chocolate chunks, mostly just under the surface
    for _ in range(7):
        a = rnd.uniform(0, 2*math.pi); d = r*math.sqrt(rnd.random())*0.75
        x, y = cx + d*math.cos(a), cy + d*math.sin(a)*0.5
        s = rnd.uniform(7, 13)
        cr.save(); cr.translate(x, y); cr.rotate(rnd.uniform(0, 3)); cr.scale(1, 0.6)
        cr.rectangle(-s, -s*0.7, s*2, s*1.4); cr.restore()
        cr.set_source_rgba(0.24, 0.11, 0.05, rnd.uniform(0.75, 0.95)); cr.fill()
    for _ in range(6):  # chunks showing faintly through
        a = rnd.uniform(0, 2*math.pi); d = r*math.sqrt(rnd.random())*0.8
        x, y = cx + d*math.cos(a), cy + d*math.sin(a)*0.5
        cr.arc(x, y, rnd.uniform(5, 9), 0, 2*math.pi)
        cr.set_source_rgba(0.35, 0.17, 0.07, 0.35); cr.fill()
    cr.restore()

def mini_cake(cr, cx, by, w, h, top, seed):
    rnd = random.Random(seed)
    shadow(cr, cx+6, by+4, w*0.62, w*0.16)
    # body
    cr.rectangle(cx-w/2, by-h, w, h)
    g = cairo.LinearGradient(cx-w/2, 0, cx+w/2, 0)
    g.add_color_stop_rgb(0, 0.93, 0.82, 0.70); g.add_color_stop_rgb(0.5, 1.0, 0.94, 0.86); g.add_color_stop_rgb(1, 0.88, 0.74, 0.62)
    cr.set_source(g); cr.fill()
    cr.save(); cr.translate(cx, by); cr.scale(w/2, w/8); cr.arc(0, 0, 1, 0, math.pi); cr.restore()
    cr.set_source_rgb(0.90, 0.78, 0.66); cr.fill()
    # filling layers
    for k in (0.36, 0.68):
        cr.rectangle(cx-w/2, by-h*k-3, w, 6); cr.set_source_rgba(*top, 0.55); cr.fill()
    # top glaze with drips
    cr.save(); cr.translate(cx, by-h); cr.scale(w/2, w/8); cr.arc(0, 0, 1, 0, 2*math.pi); cr.restore()
    cr.set_source_rgb(*top); cr.fill()
    cr.move_to(cx-w/2, by-h)
    xs = [cx-w/2 + w*i/10 for i in range(11)]
    for x in xs:
        cr.line_to(x, by-h + rnd.uniform(8, 30))
    cr.line_to(cx+w/2, by-h); cr.close_path(); cr.set_source_rgb(*top); cr.fill()
    # sprinkles + pearl
    for _ in range(14):
        a = rnd.uniform(0, 2*math.pi); d = rnd.uniform(0, 0.8)
        x = cx + d*w/2*math.cos(a); y = by-h + d*w/8*math.sin(a)
        cr.arc(x, y, 2.2, 0, 2*math.pi)
        cr.set_source_rgb(*rnd.choice([(1, 1, 1), (0.98, 0.84, 0.55), (0.85, 0.45, 0.35)])); cr.fill()
    cr.arc(cx, by-h-10, 9, 0, 2*math.pi)
    pg = cairo.RadialGradient(cx-3, by-h-13, 1, cx, by-h-10, 9)
    pg.add_color_stop_rgb(0, 1, 1, 1); pg.add_color_stop_rgb(1, 0.92, 0.80, 0.62)
    cr.set_source(pg); cr.fill()

def save(draw, path):
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    cr = cairo.Context(s); background(cr); draw(cr); s.write_to_png(path)

save(lambda cr: (cookie(cr, 250, 300, 170, 1), cookie(cr, 470, 250, 165, 2)), "cookie.png")
save(lambda cr: (mini_cake(cr, 220, 400, 170, 150, (0.97, 0.72, 0.66), 3),
                 mini_cake(cr, 490, 410, 170, 150, (0.62, 0.36, 0.20), 4),
                 mini_cake(cr, 355, 470, 170, 150, (0.99, 0.96, 0.90), 5)), "minicake.png")
print("ok")


def roll(cr, cx, cy, r, seed, topping):
    """One dinner roll seen from slightly above. topping: 'rosemary' or 'cheddar'."""
    rnd = random.Random(seed)
    shadow(cr, cx+5, cy+r*0.55, r*1.0, r*0.35, a=0.22)
    cr.save(); cr.translate(cx, cy); cr.scale(1, 0.82)
    cr.arc(0, 0, r, 0, 2*math.pi); cr.restore()
    g = cairo.RadialGradient(cx-r*0.35, cy-r*0.45, r*0.1, cx, cy, r*1.05)
    g.add_color_stop_rgb(0, 0.96, 0.74, 0.42)
    g.add_color_stop_rgb(0.55, 0.84, 0.52, 0.22)
    g.add_color_stop_rgb(1, 0.62, 0.34, 0.13)
    cr.set_source(g); cr.fill_preserve()
    cr.save(); cr.clip()
    # butter sheen
    cr.save(); cr.translate(cx-r*0.3, cy-r*0.35); cr.scale(r*0.45, r*0.22); cr.arc(0, 0, 1, 0, 2*math.pi); cr.restore()
    cr.set_source_rgba(1, 0.95, 0.80, 0.30); cr.fill()
    if topping == "rosemary":
        for _ in range(26):   # parmesan
            a = rnd.uniform(0, 2*math.pi); d = r*math.sqrt(rnd.random())*0.85
            cr.arc(cx+d*math.cos(a), cy+d*math.sin(a)*0.8, rnd.uniform(1.6, 3.2), 0, 2*math.pi)
            cr.set_source_rgba(1, 0.97, 0.88, 0.9); cr.fill()
        for _ in range(16):   # rosemary needles
            a = rnd.uniform(0, 2*math.pi); d = r*math.sqrt(rnd.random())*0.8
            x, y = cx+d*math.cos(a), cy+d*math.sin(a)*0.8
            t = rnd.uniform(0, math.pi)
            cr.move_to(x-5*math.cos(t), y-5*math.sin(t)); cr.line_to(x+5*math.cos(t), y+5*math.sin(t))
            cr.set_source_rgba(0.22, 0.38, 0.18, 0.9); cr.set_line_width(1.8); cr.stroke()
    else:
        for _ in range(9):    # melted cheddar
            a = rnd.uniform(0, 2*math.pi); d = r*math.sqrt(rnd.random())*0.7
            x, y = cx+d*math.cos(a), cy+d*math.sin(a)*0.8
            cr.save(); cr.translate(x, y); cr.rotate(rnd.uniform(0, 3)); cr.scale(rnd.uniform(7, 13), rnd.uniform(4, 7))
            cr.arc(0, 0, 1, 0, 2*math.pi); cr.restore()
            cr.set_source_rgba(0.98, 0.62, 0.12, 0.85); cr.fill()
        for _ in range(22):   # garlic + herb flecks
            a = rnd.uniform(0, 2*math.pi); d = r*math.sqrt(rnd.random())*0.85
            cr.arc(cx+d*math.cos(a), cy+d*math.sin(a)*0.8, rnd.uniform(1.0, 2.0), 0, 2*math.pi)
            cr.set_source_rgba(*rnd.choice([(0.98, 0.94, 0.80, 0.9), (0.35, 0.45, 0.20, 0.8)])); cr.fill()
    cr.restore()


def rolls(cr, topping, seed):
    pts = [(220, 205), (355, 190), (490, 205), (160, 330), (290, 320), (425, 320), (555, 330), (230, 440), (360, 440), (490, 440)]
    for i, (x, y) in enumerate(pts):
        roll(cr, x, y, 72, seed + i, topping)


save(lambda cr: rolls(cr, "rosemary", 10), "rolls_rosemary.png")
save(lambda cr: rolls(cr, "cheddar", 30), "rolls_cheddar.png")
