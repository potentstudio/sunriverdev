"""SunRiver Firelight interactive lot map.

The art is Adam's Illustrator export (sitegen/lotmap_template.svg). Each lot shape carries data-lot="N";
the baked-in numbers, number circles and SOLD labels were stripped so they can be drawn from data.
Status and plan colors live in data/lots.json: marking a lot sold is a one-word edit there.
"""
import json
import re
from pathlib import Path

from .lib import S

ROOT = Path(__file__).resolve().parent.parent
GEO = json.loads((ROOT / "sitegen" / "lotmap_geo.json").read_text())
TEMPLATE = (ROOT / "sitegen" / "lotmap_template.svg").read_text()

RED = "#D91E37"
WHITE = "#FFFFFF"
NUM_LIGHT = "#F3F0E8"
BADGE = {"slate": "#355E7A", "sage": "#7BA17D", "orange": "#DF6F29", "gray": "#868C98"}
STATUS_LABEL = {"available": "Available", "sold": "Sold", "model": "Model home", "future": "Future model",
                "sales": "Sales Center", "upcoming": "Future release", "build": "Build job", "occupied": "Occupied",
                "villa": "Discovery Villa"}
LABEL_BLUE = "#38559C"
VILLA_GOLD = "#F0A70F"
VILLA_NAVY = "#1C304D"


def _icon(name):
    """Adam's map icons (sitegen/lotmap_icons/*.svg): (width, height, inner markup with the class fills inlined)."""
    raw = (ROOT / "sitegen" / "lotmap_icons" / (name + ".svg")).read_text()
    vb = [float(v) for v in re.search(r'viewBox="([^"]+)"', raw).group(1).split()]
    fills = dict(re.findall(r"\.(cls-\d+)\s*\{\s*fill:\s*([^;]+);", raw))
    paths = re.findall(r"<path\b[^>]*/>", raw)
    paths = [re.sub(r'class="([^"]+)"', lambda m: 'fill="%s"' % fills.get(m.group(1), "#000"), x) for x in paths]
    return vb[2], vb[3], "".join(paths)


ICONS = {k: _icon(k) for k in ("build", "occupied", "villa")}


# How each status mark is drawn, measured off the sales team's printed map (the 12/1/26 sheet): icon width, the gap from
# icon to label, the label's cap height, its type size and how wide each label line runs, and the label colour.
MARKS = {
    "build": {"width": 12.77, "gap": 5.24, "cap": 3.36, "size": 4.75, "lines": [("BUILD JOB", 24.24)], "fill": LABEL_BLUE},
    "occupied": {"width": 19.65, "gap": 3.02, "cap": 3.5, "size": 4.75, "lines": [("OCCUPIED", 24.86)], "fill": LABEL_BLUE},
    "villa": {"width": 16.6, "gap": 2.6, "cap": 3.5, "size": 4.75, "lines": [("DISCOVERY", 27.6), ("VILLA", 14.6)], "fill": VILLA_NAVY, "lead": 5.0},
}


def icon_mark(kind, cx, cy, angle=0):
    """An icon with a small caps label under it, centred on (cx, cy) and turned by angle, like the printed map.
    Lots that carry an icon on the printed map store its exact centre and angle (lotmap_geo.json, "mark"); any other
    lot falls back to the centre and angle of its best-fit rotated rectangle ("box")."""
    spec = MARKS[kind]
    w, h, inner = ICONS[kind]
    width = spec["width"]
    s = width / w
    ih, gap, cap, lead = h * s, spec["gap"], spec["cap"], spec.get("lead", 5.2)
    lines = spec["lines"]
    total = ih + gap + cap + lead * (len(lines) - 1)
    top = cy - total / 2
    out = '<g transform="translate(%.2f %.2f) scale(%.4f)">%s</g>' % (cx - width / 2, top, s, inner)
    y = top + ih + gap + cap
    for line, length in lines:
        out += '<text class="lm-lbl" x="%.2f" y="%.2f" fill="%s" style="font-size:%spx" textLength="%s" lengthAdjust="spacing">%s</text>' % (
            cx, y, spec["fill"], spec["size"], length, line)
        y += lead
    if abs(angle) >= 0.5:
        out = '<g transform="rotate(%.1f %.2f %.2f)">%s</g>' % (angle, cx, cy, out)
    return out


def listing_price_text(l):
    p = l.get("price")
    if l.get("askForPricing") or not p:
        return "Ask for pricing"
    return "$" + "{:,}".format(int(p)) if isinstance(p, (int, float)) else str(p)


def load():
    return json.loads((ROOT / "data" / "lots.json").read_text())


FOR_SALE = ("For Sale", "Move in Ready", "Under Construction", "Coming Soon")
# only these lots react to the pointer: a homesite you can still buy. Sold lots, model homes, future models, the Sales
# Center and future-release lots are part of the picture only (no hover, no card, not focusable).
INTERACTIVE = ("available", "villa")  # villa lots link to the Discovery Villas page


def lot_listings(listings):
    """{lot number: listing} for SunRiver Firelight homes currently for sale, read from the listing address
    ("Home 26, 992 W Frank Ave"), so a new listing in Sanity links its lot on the next deploy."""
    out = {}
    for l in listings or ():
        if "firelight" not in (l.get("community") or "").lower() or l.get("status") not in FOR_SALE:
            continue
        m = re.match(r"\s*Home\s+(\d+)", l.get("address") or "")
        if m:
            out[int(m.group(1))] = l
    return out


def key_icon(kind):
    w, h, inner = ICONS[kind]
    return '<svg viewBox="0 0 %s %s" aria-hidden="true">%s</svg>' % (w, h, inner)


_ART = {}


def _art(plans=(), listings=()):
    """The lot map drawing with every lot coloured, tagged and numbered from data/lots.json: (svg text, card data as
    JSON, homesites available, homesites taken). Built once per run and shared by the full map and the listing pages."""
    key = (id(plans), id(listings))
    if key in _ART:
        return _ART[key]
    data = load()
    homes = lot_listings(listings)
    by_name = {q["name"].lower(): q for q in plans}
    colors = data["colors"]
    lots = {e["lot"]: e for e in data["lots"]}
    out = TEMPLATE
    marks = []
    for n, e in lots.items():
        g = GEO.get(str(n))
        if not g:
            continue
        st = e.get("status", "available")
        plan_key = e.get("color") if st == "available" and e.get("color") in colors else None
        plan = e.get("plan") or (colors[plan_key]["plan"] if plan_key else None)
        tip = "Lot %d: %s" % (n, STATUS_LABEL.get(st, st.title()))
        if plan and st not in ("sold", "model"):
            tip += " (%s plan)" % plan
        elif st == "model":
            tip = "Lot %d: %s model home" % (n, plan)
        fill = None
        if st == "sold":
            fill = RED
        elif st in ("build", "occupied"):
            fill = WHITE
        elif st == "villa":
            fill = VILLA_GOLD
        elif plan_key:
            fill = colors[plan_key]["hex"]
        elif st in ("available", "upcoming"):
            fill = WHITE
        q = by_name.get((plan or "").lower())
        home = homes.get(n) if st in ("available", "build") else None  # a home for sale links its lot, even one still marked Build job
        if home:
            tip = "Lot %d: %s for sale" % (n, home.get("title") or plan or "Home")
        if st in INTERACTIVE or home:
            attrs = ' data-tip="%s" data-status="%s" tabindex="0" role="link" aria-label="%s"' % (tip, st, tip)
        else:
            attrs = ' data-status="%s"' % st
        if st == "villa":
            tip = "Lot %d: Discovery Villa. Stay a few nights" % n
            attrs = attrs.replace('data-tip="Lot %d: Discovery Villa"' % n, 'data-tip="%s"' % tip).replace('aria-label="Lot %d: Discovery Villa"' % n, 'aria-label="%s"' % tip)
            attrs += ' data-plan="villa"'
        elif q:
            attrs += ' data-plan="%s"' % q["slug"]
        if home:
            attrs += ' data-home="%s"' % home["slug"]
        if fill:
            attrs += ' style="fill:%s"' % fill

        def tag(m, attrs=attrs, st=st, n=n):
            head = re.sub(r'\sclass="([^"]*)"', lambda c: ' class="%s lm-lot is-%s"' % (c.group(1), st), m.group(2))
            if "lm-lot" not in head:
                head += ' class="lm-lot is-%s"' % st
            return m.group(1) + head + ' data-lot="%d"%s' % (n, attrs)
        # tag the lot's shape in the Illustrator art
        out, k = re.subn(r'(<(?:path|polygon|rect|polyline)\b)([^>]*?)\sdata-lot="%d"' % n, tag, out, count=1)
        if not k or g.get("strip") and st != "sold":
            continue
        if "c" not in g:
            continue
        cx, cy = g["c"]
        ix, iy, ia = g.get("mark") or g.get("box", g["c"] + [0])  # where the printed map puts the icon, else the lot's rotated box
        if st in ("build", "occupied", "villa"):
            marks.append(icon_mark(st, ix, iy, ia))
        elif st == "sold":
            marks.append('<circle cx="%.2f" cy="%.2f" r="8.47" fill="%s"/>' % (cx, cy, WHITE))
            marks.append('<text x="%.2f" y="%.2f" fill="%s">%d</text>' % (cx, cy + 3.45, RED, n))
            # no "SOLD" label: the red fill and the key already say it
        elif plan_key:
            marks.append('<text x="%.2f" y="%.2f" fill="%s">%d</text>' % (cx, cy + 3.45, WHITE, n))
        else:
            badge = "gray" if st == "upcoming" else e.get("badge", "slate")
            marks.append('<circle cx="%.2f" cy="%.2f" r="8.47" fill="%s"/>' % (cx, cy, BADGE.get(badge, BADGE["slate"])))
            marks.append('<text x="%.2f" y="%.2f" fill="%s">%d</text>' % (cx, cy + 3.45, NUM_LIGHT, n))
    out = out.replace("</svg>", '<g class="lm-marks" aria-hidden="true">%s</g></svg>' % "".join(marks))
    cards = {}
    for q in plans:
        ref = q.get("gallery") and q["gallery"][0]["asset"]
        cards[q["slug"]] = {"name": q["name"], "sqft": "{:,}".format(q["squareFootage"]), "price": q.get("priceRange", ""),
                            "spec": q.get("specLine", ""), "img": S(ref, 640) if ref else "", "url": "/floor-plans/%s" % q["slug"]}
    from .figma_assets import FG
    cards["villa"] = {"name": "Discovery Villa", "sqft": "", "price": "", "spec": "", "img": FG("dv-living"), "url": "/discovery-villas"}
    for n, l in homes.items():
        cards["home:" + l["slug"]] = {"name": l.get("title") or "Home", "sqft": "{:,}".format(l.get("squareFootage") or 0),
                                      "price": listing_price_text(l), "spec": "%s bed | %s bath" % (l.get("beds") or "", l.get("baths") or ""),
                                      "img": S(l["photo"], 640) if l.get("photo") else "", "url": "/homes-for-sale/%s" % l["slug"]}
    plan_json = json.dumps(cards, separators=(",", ":")).replace("</", "<\\/")
    avail = sum(1 for e in lots.values() if e.get("status") == "available")
    taken = sum(1 for e in lots.values() if e.get("status") in ("sold", "build", "occupied"))
    out = re.sub(r"<\?xml[^>]*>", "", out)
    _ART[key] = (out, plan_json, avail, taken)
    return _ART[key]


def locator(plans=(), listings=(), lot=None, label=""):
    """The community map for one home's listing page: the same drawing as the full lot map, not interactive, with that
    homesite outlined. site.js ("Homesite locator") zooms it in on the lot, adds the ring and places the label and the
    small whole-community inset. Returns "" when the lot is not on the map."""
    if not lot or str(lot) not in GEO:
        return ""
    art = _art(plans, listings)[0]
    m = re.search(r'<(path|polygon|rect|polyline)\b([^>]*?)\sdata-lot="%d"[^>]*?/?>' % int(lot), art)
    if not m:
        return ""
    geo = " ".join('%s="%s"' % kv for kv in re.findall(r'\b(d|points|x|y|width|height|transform)="([^"]*)"', m.group(0)))
    head = re.match(r"\s*<svg\b[^>]*>", art)
    view = re.search(r'viewBox="([^"]+)"', head.group(0)).group(1)
    inner = art[head.end():art.rindex("</svg>")]
    # a picture, not a control: nothing in it takes focus, shows a tooltip or reacts to the pointer
    inner = re.sub(r'\s(?:tabindex|role|data-tip|aria-label|data-home)="[^"]*"', "", inner)
    return '''<div class="hm-map-card" data-locator>
      <svg class="lotmap-svg hm-map-svg" viewBox="%s" role="img" aria-label="SunRiver Firelight community map with %s highlighted" xmlns="http://www.w3.org/2000/svg">
        <g id="hm-map-art">%s</g>
        <%s class="hm-here-shape" %s/>
      </svg>
      <span class="hm-here"><i></i>%s</span>
      <div class="hm-inset" aria-hidden="true"><svg viewBox="%s" xmlns="http://www.w3.org/2000/svg"><use href="#hm-map-art"/></svg><p>SunRiver Firelight</p></div>
    </div>''' % (view, label, inner, m.group(1), geo, label, view)


def svg(plans=(), listings=()):
    out, plan_json, avail, taken = _art(plans, listings)
    out = re.sub(r"<svg\b", '<svg class="lotmap-svg" role="group" aria-label="SunRiver Firelight lot map: %d homesites available, %d built or under construction"' % (avail, taken), out, count=1)
    # lot card: Option 1 "Light" (chosen 2026-10-29); the "More info" style stays in site.js under .card-detail
    return '''<div class="lotmap card-light">
  <div class="lotmap-scroll lotmap-window">
    <div class="lotmap-stage">%s</div>
    <div class="lotmap-zoom" role="group" aria-label="Map zoom">
      <button type="button" data-zoom="in" aria-label="Zoom in"><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M10 4v12M4 10h12"/></svg></button>
      <button type="button" data-zoom="out" aria-label="Zoom out"><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M4 10h12"/></svg></button>
      <button type="button" data-zoom="reset" aria-label="Show the whole map"><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M3 7.5V3h4.5M12.5 3H17v4.5M17 12.5V17h-4.5M7.5 17H3v-4.5"/></svg></button>
    </div>
    <p class="lotmap-hint">Drag to explore. Pinch or use + to zoom.</p>
    <ul class="lotmap-key" aria-label="Map key">
      <li><span class="sw sw-open"></span>Available</li>
      <li><span class="sw sw-plan"></span>Plan selected</li>
      <li><span class="sw sw-icon">%s</span>Build job</li>
      <li><span class="sw sw-icon">%s</span>Occupied</li>
      <li><span class="sw sw-villa"></span>Discovery Villa</li>
      <li><span class="sw sw-model"></span>Model home</li>
      <li><span class="sw sw-future"></span>Future model</li>
    </ul>
    <div class="lotmap-card" hidden></div>
    <script type="application/json" class="lotmap-plans">%s</script>
  </div>
</div>''' % (out.strip(), key_icon("build"), key_icon("occupied"), plan_json)
