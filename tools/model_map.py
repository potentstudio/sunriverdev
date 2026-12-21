"""Build the model home map's base drawing from the print PDF's own vector shapes (pdftocairo -svg output).
Kept: streets, lots, street names, parking lines, the star, the compass. Dropped: the navy page, the title, the logo
and the lot labels (the site sets those as live text and links)."""
import re, sys, math
src, out = sys.argv[1], sys.argv[2]
t = open(src).read()
defs, body = t[:t.index('</defs>')], t[t.index('</defs>') + 7:t.rindex('</svg>')]

def hexc(m):
    return '#%02X%02X%02X' % tuple(round(float(v) * 2.55) for v in m.groups())
def clean(s):
    s = re.sub(r'rgb\(([\d.]+)%, ([\d.]+)%, ([\d.]+)%\)', hexc, s)
    s = re.sub(r' (fill|stroke)-opacity="1"| fill-rule="nonzero"| stroke-miterlimit="10"| clip-rule="nonzero"', '', s)
    s = re.sub(r'(\d+\.\d{2})\d+', r'\1', s)
    return s.replace('xlink:href', 'href')

# top-level elements in order
els, i, depth, start = [], 0, 0, None
for m in re.finditer(r'<(/?)(path|use|g)\b[^>]*?(/?)>', body):
    close, tag, selfc = m.group(1), m.group(2), m.group(3)
    if depth == 0 and not close:
        start = m.start()
    if tag == 'g' and not close and not selfc:
        depth += 1
    elif tag == 'g' and close:
        depth -= 1
    if depth == 0:
        els.append(body[start:m.end()])
print(len(els), 'top-level elements')
kind = []
for e in els:
    g = re.findall(r'#glyph-(\d+)-', e)
    kind.append(('glyph', int(g[0])) if g else ('compass',) if 'source-5' in e else ('shape',))
MODEL_BLUE, YELLOW = '#38559C', '#F2A80E'
keep, lots = [], []
seen_shape = False
for e, k in zip(els, kind):
    if k[0] == 'glyph':
        if k[1] in (1, 2, 3, 13, 14):  # street names and "Parking Lot"
            keep.append(clean(e))
        continue
    if k[0] == 'compass':
        keep.append('<g opacity=".49">%s</g>' % re.sub(r'^<g mask="[^"]*">|</g>$', '', clean(e).strip()))
        continue
    c = clean(e)
    if not seen_shape:   # the navy page
        seen_shape = True; continue
    if YELLOW in c and re.search(r'd="M 5\d\d\.|d="M 4\d\d\.|d="M 51|d="M 50', c) and 'M 83.' not in c and 'M 90.' not in c and 'M 344.' not in c:
        continue  # the sun logo's rays
    keep.append(c)
base = '\n'.join(keep)
# drop the logo's "S" (first sand path near the top right) if it slipped through
base = '\n'.join(l for l in base.split('\n') if not re.match(r'<path fill="#FDF8F2" d="M 508\.', l))
used = set(re.findall(r'href="#([^"]+)"', base))
dd = []
for gid in sorted(used):
    m = re.search(r'<g id="%s"[^>]*>.*?</g>' % re.escape(gid), defs, re.S) if gid.startswith('glyph') else None
    if m: dd.append(clean(m.group(0)))
m = re.search(r'<clipPath id="clip-0">.*?(<g id="source-5".*?)\n</defs>|<clipPath id="clip-0">.*', defs, re.S)
comp = clean(defs[defs.index('<clipPath id="clip-0">'):])
dd.append(comp)
d = '\n'.join(dd)
# ids are prefixed so the drawing can sit inline on any page
for old in set(re.findall(r'id="([^"]+)"', d)):
    d = d.replace('id="%s"' % old, 'id="mm-%s"' % old).replace('url(#%s)' % old, 'url(#mm-%s)' % old)
    base = base.replace('href="#%s"' % old, 'href="#mm-%s"' % old)
open(out, 'w').write('<defs>\n%s\n</defs>\n%s\n' % (d, base))
print(len(d) + len(base), 'bytes')

# lot outlines for the labels: centre of each coloured lot
def pts(el):
    dm = re.search(r' d="([^"]+)"', el).group(1)
    nums = [float(x) for x in re.findall(r'-?\d+\.?\d*', dm)]
    P = list(zip(nums[0::2], nums[1::2]))
    tm = re.search(r'matrix\(1, 0, 0, -1, ([\d.]+), ([\d.]+)\)', el)
    if tm:
        tx, ty = float(tm.group(1)), float(tm.group(2)); P = [(x + tx, ty - y) for x, y in P]
    return P
allp = []
for l in base.split('\n'):
    if l.startswith('<path'):
        P = pts(l); allp += P
        if 'fill="%s"' % MODEL_BLUE in l or 'fill="%s"' % YELLOW in l:
            xs, ys = [p[0] for p in P], [p[1] for p in P]
            print(re.search(r'fill="(#\w+)"', l).group(1), 'centre %.1f %.1f  box %.0f-%.0f x %.0f-%.0f  n=%d' % ((min(xs)+max(xs))/2, (min(ys)+max(ys))/2, min(xs), max(xs), min(ys), max(ys), len(P)))
xs, ys = [p[0] for p in allp], [p[1] for p in allp]
print('bbox', min(xs), max(xs), min(ys), max(ys))

# ---------------------------------------------------------------- the finished drawing, with live labels and links
MODELS = [("astoria", "Astoria", 135.6, 299.6, -3.2), ("elmwood", "Elmwood", 142.8, 364.2, -3.2),
          ("evergreen", "Evergreen", 144.5, 432.9, 1.1), ("tara", "Tara", 141.5, 500.9, 2.3), ("hamlet", "Hamlet", 134.6, 565.1, 5.9)]
lines = base.split('\n')
blue = [i for i, l in enumerate(lines) if 'fill="#38559C"' in l]
assert len(blue) == 5, blue
outl = []
skip = set()
for n, i in enumerate(blue):
    slug, name, cx, cy, rot = MODELS[n]
    grp = [lines[i]]
    j = i + 1
    while j < len(lines) and 'stroke="#38559C"' in lines[j] and 'fill="none"' in lines[j]:
        grp.append(lines[j]); skip.add(j); j += 1
    lines[i] = ('<a class="vm-lot" href="/floor-plans/%s" aria-label="%s model home: see the floor plan">%s'
                '<text x="%.1f" y="%.1f" transform="rotate(%.1f %.1f %.1f)">%s</text></a>') % (slug, name, ''.join(grp), cx, cy + 5, rot, cx, cy, name)
yel = [i for i, l in enumerate(lines) if 'fill="#F2A80E"' in l]
assert len(yel) == 3, yel
star = [i for i, l in enumerate(lines) if l.startswith('<path fill="#FDF8F2"')]
assert len(star) == 1
lines[yel[0]] = '<g class="vm-sales">' + lines[yel[0]] + lines[yel[1]] + '<g transform="translate(0 -6)">' + lines[star[0]] + '</g>' \
    + '<text x="125.7" y="659" transform="rotate(7.5 125.7 655)">Sales Center</text></g>'
skip.update([yel[1], star[0]])
lines[yel[2]] = ('<a class="vm-design" href="/design" aria-label="The Design Center: see what happens there">%s'
                 '<text transform="rotate(-10.9 379.5 627.4)"><tspan x="379.5" y="624">Design</tspan><tspan x="379.5" y="639">Center</tspan></text></a>') % lines[yel[2]]
final = '\n'.join(l for i, l in enumerate(lines) if i not in skip)
final = final.replace('#38559C', '#325A96').replace('#F2A80E', '#F5AF1C')   # the site's own blue and yellow
svg = ('<svg class="vm-svg" xmlns="http://www.w3.org/2000/svg" viewBox="46 100 544 664" role="group" '
       'aria-label="Map of the five model homes on Cottonwood Dr, the Sales Center at the south end of the row, and the Design Center across the street">\n'
       '<defs>\n%s\n</defs>\n%s\n</svg>\n' % (d, final))
open(sys.argv[3], 'w').write(svg)
print('final', len(svg))
