"""Draw the Herald Court market map as inline SVG.
Street layout from geocoded intersections (rotated so Herald Ct runs left-right):
Herald Ct w=0, W Olympia Ave w=+72 m, W Marion Ave w=-76 m; Taylor St u=0, S Tamiami Trail u=147 m.
The parking garage sits on the Olympia side of Herald Ct; the booth is in front of it, facing the garage.
"""
import math
S = 3.0                       # px per metre
X0, Y0 = 150, 250             # Taylor & Herald
ROAD = 34
def X(u): return X0 + u*S
def Y(w): return Y0 + w*S
W, H = 760, 520
BG, BLOCK, GARAGE, ROADC, EDGE, INK, PINK = "#FEF5EC", "#F9E1CA", "#F3C9A6", "#FFFFFF", "#E9C7A8", "#702604", "#E8489C"

xs = {"taylor": X(0), "tamiami": X(147)}
ys = {"marion": Y(-76), "herald": Y(0), "olympia": Y(72)}
h = ROAD/2
out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="map-t map-d" style="display:block;width:100%;height:auto">',
       '<title id="map-t">Map: our booth on Herald Court, Punta Gorda</title>',
       '<desc id="map-d">Herald Court runs between Taylor Street and South Tamiami Trail. Our pink tent is on Herald Court directly in front of the parking garage, between Herald Court and West Olympia Avenue.</desc>',
       f'<rect width="{W}" height="{H}" rx="18" fill="{BG}"/>']
# blocks (between streets)
xe = [-40, xs["taylor"], xs["tamiami"], W+40]
ye = [-40, ys["marion"], ys["herald"], ys["olympia"], H+40]
for i in range(3):
    for j in range(4):
        x1, x2, y1, y2 = xe[i]+h+10, xe[i+1]-h-10, ye[j]+h+10, ye[j+1]-h-10
        if x2 <= x1 or y2 <= y1: continue
        fill = GARAGE if (i == 1 and j == 2) else BLOCK
        out.append(f'<rect x="{x1:.0f}" y="{y1:.0f}" width="{x2-x1:.0f}" height="{y2-y1:.0f}" rx="10" fill="{fill}"/>')
# garage details: hatch + label
gx1, gx2, gy1, gy2 = xs["taylor"]+h+10, xs["tamiami"]-h-10, ys["herald"]+h+10, ys["olympia"]-h-10
for k in range(3):
    yy = gy1 + 22 + k*20
    if yy > gy2-20: break
    out.append(f'<line x1="{gx1+16:.0f}" y1="{yy:.0f}" x2="{gx2-16:.0f}" y2="{yy:.0f}" stroke="#E7B48D" stroke-width="2" stroke-dasharray="14 10"/>')
out.append(f'<text x="{(gx1+gx2)/2+60:.0f}" y="{gy2-50:.0f}" text-anchor="middle" font-family="Cinzel, serif" font-weight="700" font-size="28" fill="{INK}">PARKING GARAGE</text>')
out.append(f'<text x="{(gx1+gx2)/2+60:.0f}" y="{gy2-20:.0f}" text-anchor="middle" font-family="EB Garamond, Georgia, serif" font-size="24" fill="{INK}">Herald Court Centre</text>')
# roads
for x in xs.values():
    out.append(f'<rect x="{x-h:.0f}" y="-10" width="{ROAD}" height="{H+20}" fill="{ROADC}" stroke="{EDGE}" stroke-width="2"/>')
for y in ys.values():
    out.append(f'<rect x="-10" y="{y-h:.0f}" width="{W+20}" height="{ROAD}" fill="{ROADC}" stroke="{EDGE}" stroke-width="2"/>')
for x in xs.values():   # clean intersections
    for y in ys.values():
        out.append(f'<rect x="{x-h+1:.0f}" y="{y-h+1:.0f}" width="{ROAD-2}" height="{ROAD-2}" fill="{ROADC}"/>')
def lbl(x, y, t, rot=0, size=23, bold=True):
    tr = f' transform="rotate({rot} {x:.0f} {y:.0f})"' if rot else ''
    out.append(f'<text x="{x:.0f}" y="{y:.0f}"{tr} text-anchor="middle" dominant-baseline="central" font-family="Cinzel, serif" font-weight="{700 if bold else 500}" font-size="{size}" letter-spacing="1" fill="{INK}">{t}</text>')
lbl(X(110), ys["herald"], "HERALD CT", size=26)
lbl(X(73.5), ys["olympia"], "W OLYMPIA AVE")
lbl(X(73.5), ys["marion"], "W MARION AVE")
lbl(xs["taylor"], Y(-36), "TAYLOR ST", rot=-90)
lbl(xs["tamiami"], Y(36), "TAMIAMI TRL", rot=-90, size=21)
# booth: X in front of the garage, facing it, Herald Ct behind
bx, by = X(68), ys["herald"] + h + 26
out.append(f'<circle cx="{bx:.0f}" cy="{by:.0f}" r="27" fill="#FFFFFF" stroke="{PINK}" stroke-width="4"/>')
d = 13
out.append(f'<path d="M{bx-d:.0f} {by-d:.0f} L{bx+d:.0f} {by+d:.0f} M{bx+d:.0f} {by-d:.0f} L{bx-d:.0f} {by+d:.0f}" stroke="{PINK}" stroke-width="8" stroke-linecap="round"/>')
# callout
cx, cy = X(72), ys["herald"] - h - 66
out.append(f'<path d="M{bx:.0f} {by-27:.0f} L{bx:.0f} {cy+26:.0f}" stroke="{PINK}" stroke-width="3" stroke-dasharray="5 5"/>')
out.append(f'<rect x="{cx-175:.0f}" y="{cy-36:.0f}" width="350" height="70" rx="35" fill="{PINK}"/>')
out.append(f'<text x="{cx:.0f}" y="{cy-8:.0f}" text-anchor="middle" font-family="Cinzel, serif" font-weight="700" font-size="22" fill="#FFFFFF">X MARKS THE SPOT</text>')
out.append(f'<text x="{cx:.0f}" y="{cy+20:.0f}" text-anchor="middle" font-family="EB Garamond, Georgia, serif" font-size="22" fill="#FFFFFF">Look for the pink tent</text>')
# north arrow: north points up-right in this rotated map (44 degrees)
nx, ny = W-62, 64
out.append(f'<circle cx="{nx}" cy="{ny}" r="30" fill="#FFFFFF" stroke="{EDGE}" stroke-width="2"/>'
           f'<g transform="rotate(44 {nx} {ny})"><path d="M{nx} {ny-20} L{nx+8} {ny+10} L{nx} {ny+5} L{nx-8} {ny+10} Z" fill="{INK}"/></g>'
           f'<text x="{nx}" y="{ny+48}" text-anchor="middle" font-family="Cinzel, serif" font-weight="700" font-size="14" fill="{INK}">N</text>')
out.append('</svg>')
svg = "".join(out)
open("market-map.svg", "w").write(svg)
print(len(svg))
