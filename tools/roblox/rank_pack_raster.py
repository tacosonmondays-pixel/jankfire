# Rank emblems from the RhosGFX "Vector Ranks" pack (CC0; the owner's pick, 4 Dec 2026): renders the pack's SVGs at any
# size, crisp (the 256 px PNGs blur when a small low-rank shield is scaled up to fill its frame). Covers what the pack
# uses: <path> (M L H V C S Q T A Z, both cases), <rect> (with translate/rotate/matrix), <ellipse>, <circle>, <polygon>,
# fills from CSS classes or attributes, groups with opacity 0 skipped. Each subpath fills even-odd (the pack's holes).
#   from rank_pack_raster import render; im = render(svg_path, px)          -> RGBA PIL image, px x px
#   py -3.12 tools/roblox/rank_pack_raster.py check <svg> <png>             -> how far it is from the pack's own PNG
import math, re, sys
import xml.etree.ElementTree as ET
import numpy as np
from PIL import Image, ImageDraw, ImageChops

NUM = re.compile(r"[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?")
CMD = re.compile(r"[MmLlHhVvCcSsQqTtAaZz]|[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?")

def parse_color(c):
    c = c.strip()
    if c.startswith("#"):
        h = c[1:]
        if len(h) == 3: h = "".join(x * 2 for x in h)
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    m = re.match(r"rgb\((\d+),\s*(\d+),\s*(\d+)\)", c)
    if m: return tuple(int(x) for x in m.groups())
    if c in ("none", "transparent"): return None
    NAMED = {"white": (255, 255, 255), "black": (0, 0, 0)}
    return NAMED.get(c, (0, 0, 0))

def mat_mul(a, b):  # 2x3 affine matrices as (a, b, c, d, e, f): x' = a x + c y + e, y' = b x + d y + f
    return (a[0] * b[0] + a[2] * b[1], a[1] * b[0] + a[3] * b[1], a[0] * b[2] + a[2] * b[3], a[1] * b[2] + a[3] * b[3],
            a[0] * b[4] + a[2] * b[5] + a[4], a[1] * b[4] + a[3] * b[5] + a[5])
IDENT = (1, 0, 0, 1, 0, 0)

def parse_transform(t):
    m = IDENT
    for name, args in re.findall(r"(\w+)\s*\(([^)]*)\)", t or ""):
        v = [float(x) for x in NUM.findall(args)]
        if name == "translate": n = (1, 0, 0, 1, v[0], v[1] if len(v) > 1 else 0)
        elif name == "scale": n = (v[0], 0, 0, v[1] if len(v) > 1 else v[0], 0, 0)
        elif name == "rotate":
            a = math.radians(v[0]); ca, sa = math.cos(a), math.sin(a)
            n = (ca, sa, -sa, ca, 0, 0)
            if len(v) == 3: n = mat_mul(mat_mul((1, 0, 0, 1, v[1], v[2]), n), (1, 0, 0, 1, -v[1], -v[2]))
        elif name == "matrix": n = tuple(v)
        else: n = IDENT
        m = mat_mul(m, n)
    return m

def apply(m, pts):
    return [(m[0] * x + m[2] * y + m[4], m[1] * x + m[3] * y + m[5]) for x, y in pts]

def bez3(p0, p1, p2, p3, n=20):
    return [((1 - t) ** 3 * p0[0] + 3 * (1 - t) ** 2 * t * p1[0] + 3 * (1 - t) * t * t * p2[0] + t ** 3 * p3[0],
             (1 - t) ** 3 * p0[1] + 3 * (1 - t) ** 2 * t * p1[1] + 3 * (1 - t) * t * t * p2[1] + t ** 3 * p3[1])
            for t in (i / n for i in range(1, n + 1))]

def bez2(p0, p1, p2, n=16):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1])
            for t in (i / n for i in range(1, n + 1))]

def arc(p0, rx, ry, phi, large, sweep, p1):
    # the SVG endpoint arc -> points (SVG 1.1 implementation notes, F.6.5)
    if rx == 0 or ry == 0: return [p1]
    rx, ry = abs(rx), abs(ry)
    ph = math.radians(phi); cp, sp = math.cos(ph), math.sin(ph)
    dx, dy = (p0[0] - p1[0]) / 2, (p0[1] - p1[1]) / 2
    x1, y1 = cp * dx + sp * dy, -sp * dx + cp * dy
    lam = x1 * x1 / (rx * rx) + y1 * y1 / (ry * ry)
    if lam > 1: rx, ry = rx * math.sqrt(lam), ry * math.sqrt(lam)
    num = rx * rx * ry * ry - rx * rx * y1 * y1 - ry * ry * x1 * x1
    den = rx * rx * y1 * y1 + ry * ry * x1 * x1
    co = math.sqrt(max(0.0, num / den)) if den else 0.0
    if large == sweep: co = -co
    cx1, cy1 = co * rx * y1 / ry, -co * ry * x1 / rx
    cx, cy = cp * cx1 - sp * cy1 + (p0[0] + p1[0]) / 2, sp * cx1 + cp * cy1 + (p0[1] + p1[1]) / 2
    def ang(ux, uy, vx, vy):
        a = math.atan2(ux * vy - uy * vx, ux * vx + uy * vy)
        return a
    t1 = ang(1, 0, (x1 - cx1) / rx, (y1 - cy1) / ry)
    dt = ang((x1 - cx1) / rx, (y1 - cy1) / ry, (-x1 - cx1) / rx, (-y1 - cy1) / ry)
    if not sweep and dt > 0: dt -= 2 * math.pi
    elif sweep and dt < 0: dt += 2 * math.pi
    n = max(6, int(abs(dt) / (math.pi / 24)))
    out = []
    for i in range(1, n + 1):
        t = t1 + dt * i / n
        x, y = rx * math.cos(t), ry * math.sin(t)
        out.append((cp * x - sp * y + cx, sp * x + cp * y + cy))
    return out

def path_polys(d):
    toks = CMD.findall(d)
    i = 0; polys = []; cur = []; x = y = 0.0; sx = sy = 0.0; cmd = None; lc = None; lq = None
    def num():
        nonlocal i
        v = float(toks[i]); i += 1; return v
    def flag():
        # arc flags may be packed ("011"): take one digit
        nonlocal i
        t = toks[i]
        if len(t) > 1 and t[0] in "01" and not t.startswith(("0.", "1.")):
            toks[i] = t[1:]; return int(t[0])
        i += 1; return int(float(t))
    while i < len(toks):
        t = toks[i]
        if re.match(r"[A-Za-z]", t): cmd = t; i += 1
        elif cmd is None: i += 1; continue
        rel = cmd.islower(); C = cmd.upper()
        if C == "Z":
            if cur: polys.append(cur); cur = []
            x, y = sx, sy; lc = lq = None
            continue
        if C == "M":
            if cur: polys.append(cur)
            nx, ny = num(), num()
            if rel: nx, ny = x + nx, y + ny
            x, y = sx, sy = nx, ny; cur = [(x, y)]
            cmd = "l" if rel else "L"; lc = lq = None
        elif C == "L":
            nx, ny = num(), num()
            if rel: nx, ny = x + nx, y + ny
            x, y = nx, ny; cur.append((x, y)); lc = lq = None
        elif C == "H":
            nx = num(); x = x + nx if rel else nx; cur.append((x, y)); lc = lq = None
        elif C == "V":
            ny = num(); y = y + ny if rel else ny; cur.append((x, y)); lc = lq = None
        elif C in "CS":
            if C == "C":
                x1, y1 = num(), num()
                if rel: x1, y1 = x + x1, y + y1
            else:
                x1, y1 = (2 * x - lc[0], 2 * y - lc[1]) if lc else (x, y)
            x2, y2, nx, ny = num(), num(), num(), num()
            if rel: x2, y2, nx, ny = x + x2, y + y2, x + nx, y + ny
            cur += bez3((x, y), (x1, y1), (x2, y2), (nx, ny)); lc = (x2, y2); lq = None; x, y = nx, ny
        elif C in "QT":
            if C == "Q":
                x1, y1 = num(), num()
                if rel: x1, y1 = x + x1, y + y1
            else:
                x1, y1 = (2 * x - lq[0], 2 * y - lq[1]) if lq else (x, y)
            nx, ny = num(), num()
            if rel: nx, ny = x + nx, y + ny
            cur += bez2((x, y), (x1, y1), (nx, ny)); lq = (x1, y1); lc = None; x, y = nx, ny
        elif C == "A":
            rx, ry, phi = num(), num(), num(); large, sweep = flag(), flag()
            nx, ny = num(), num()
            if rel: nx, ny = x + nx, y + ny
            cur += arc((x, y), rx, ry, phi, large, sweep, (nx, ny)); x, y = nx, ny; lc = lq = None
        else:
            i += 1
    if cur: polys.append(cur)
    return [p for p in polys if len(p) >= 3]

def shape_polys(el, tag):
    g = lambda k, dflt=0.0: float(el.get(k, dflt))
    if tag == "path": return path_polys(el.get("d", ""))
    if tag == "rect":
        x, y, w, h = g("x"), g("y"), g("width"), g("height")
        return [[(x, y), (x + w, y), (x + w, y + h), (x, y + h)]]
    if tag in ("ellipse", "circle"):
        cx, cy = g("cx"), g("cy")
        rx = g("r") if tag == "circle" else g("rx"); ry = g("r") if tag == "circle" else g("ry")
        return [[(cx + rx * math.cos(2 * math.pi * k / 96), cy + ry * math.sin(2 * math.pi * k / 96)) for k in range(96)]]
    if tag in ("polygon", "polyline"):
        v = [float(t) for t in NUM.findall(el.get("points", ""))]
        return [list(zip(v[0::2], v[1::2]))]
    return []

def render(svg_path, px, ss=4):
    root = ET.parse(svg_path).getroot()
    ns = lambda t: t.split("}")[-1]
    styles = {}
    for st in root.iter():
        if ns(st.tag) == "style" and st.text:
            for sel, body in re.findall(r"([^{}]+)\{([^}]*)\}", st.text):
                props = dict((k.strip(), v.strip()) for k, v in (p.split(":", 1) for p in body.split(";") if ":" in p))
                for cl in sel.split(","):
                    styles.setdefault(cl.strip().lstrip("."), {}).update(props)
    vb = [float(v) for v in NUM.findall(root.get("viewBox", "0 0 128 128"))]
    W = px * ss
    sc = W / vb[2]
    base = (sc, 0, 0, sc, -vb[0] * sc, -vb[1] * sc)
    canvas = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    def props_of(el):
        p = {}
        for cl in (el.get("class") or "").split():
            p.update(styles.get(cl, {}))
        for k in ("fill", "opacity", "fill-opacity", "display"):
            if el.get(k) is not None: p[k] = el.get(k)
        for kv in (el.get("style") or "").split(";"):
            if ":" in kv: k, v = kv.split(":", 1); p[k.strip()] = v.strip()
        return p
    def walk(el, m, inherited):
        tag = ns(el.tag)
        if tag in ("defs", "style", "title", "metadata", "clipPath", "mask"): return
        p = dict(inherited); own = props_of(el)
        op = float(own.get("opacity", 1)) * float(inherited.get("_op", 1))
        p.update({k: v for k, v in own.items() if k != "opacity"}); p["_op"] = op
        if op <= 0.001 or p.get("display") == "none": return
        m = mat_mul(m, parse_transform(el.get("transform")))
        if tag in ("path", "rect", "ellipse", "circle", "polygon", "polyline"):
            col = parse_color(p.get("fill", "#000"))
            if col is None: return
            a = op * float(p.get("fill-opacity", 1))
            mask = Image.new("L", (W, W), 0)
            for poly in shape_polys(el, tag):
                pm = Image.new("L", (W, W), 0)
                ImageDraw.Draw(pm).polygon(apply(m, poly), fill=255)
                mask = ImageChops.logical_xor(mask.convert("1"), pm.convert("1")).convert("L")
            if a < 1: mask = mask.point(lambda v: int(v * a))
            layer = Image.new("RGBA", (W, W), col + (255,)); layer.putalpha(mask)
            canvas.alpha_composite(layer)
        for ch in el: walk(ch, m, p)
    walk(root, base, {})
    return canvas.resize((px, px), Image.LANCZOS)

if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "check":
    ref = Image.open(sys.argv[3]).convert("RGBA")
    mine = render(sys.argv[2], ref.size[0])
    a = np.array(ref).astype(np.float32); b = np.array(mine).astype(np.float32)
    pa = np.dstack([a[:, :, :3] * a[:, :, 3:] / 255, a[:, :, 3:]]); pb = np.dstack([b[:, :, :3] * b[:, :, 3:] / 255, b[:, :, 3:]])
    diff = np.abs(pa - pb)   # premultiplied: a transparent pixel's hidden colour doesn't count
    print("mean abs diff", round(float(diff.mean()), 2), "pixels off by >40:", int((diff.max(2) > 40).sum()), "of", ref.size[0] ** 2)
    if len(sys.argv) > 4: Image.fromarray(np.hstack([a, b]).astype(np.uint8)).save(sys.argv[4])
