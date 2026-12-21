"""Pages driven by the Sanity CMS: floor plans, homes for sale, Bucketlist Living blog."""
from . import lotmap
from . import seo
import json
import os
import urllib.error
import urllib.request
from pathlib import Path
from . import nearmap
ROOT = Path(__file__).resolve().parent.parent
import math
import re

from .figma_assets import FG
from .lib import (dv_book_form, full_hero, lp_chrome, HONEYPOT, PAGES, PHONE, PHONE_TEL, S, V, VP, FOUNDERS_BADGE, add, btn, chat_section, clean, esc, hs_attrs, img, money,
                  nice_date, sand_hero, simg, slugify, star_list)

# "Under Construction" (Clark, Dec 3 2026): a home for sale that is still being built. It wears a yellow tag with sand lettering and a sand dot.
STATUS_ORDER = {"Move in Ready": 0, "Under Construction": 1, "For Sale": 2, "Under Contract": 3, "Sold": 4}
COMMUNITIES = ["SunRiver Firelight", "SunRiver Villas", "SunRiver St George"]  # add "Sand Ridge" back when a Sand Ridge home is listed
COMMUNITY_LABEL = {"SunRiver St George": "SunRiver St. George", "Sand Ridge": "Sand Ridge, St. George"}
SQFT_RANGES = [(1250, 1400), (1450, 1700), (1750, 1900)]
DISCLAIMER = ("Prices are subject to change without notice and reflect standard homesites. Dimensions and square footage are approximate. "
              "Renderings are artist's conceptions and are not meant to show specific detailing. Marketed by SunRiver St. George Realty, L.C.")
ICON_BED, ICON_BATH, ICON_GARAGE = VP("/images/icons/bed.png"), VP("/images/icons/bath.png"), VP("/images/icons/garage.png")


def num(v):
    if v is None:
        return ""
    return ("%g" % float(v))


# ================================================================== FLOOR PLANS
def plan_image(p):
    g = p.get("gallery") or []
    return g[0]["asset"] if g else (p.get("planDiagram") or {}).get("asset")


def plan_card(p, sizes="(max-width: 860px) 100vw, 33vw"):
    badge = '<span class="badge">%s</span>' % esc(p["badge"]) if p.get("badge") else ""
    ref = plan_image(p)
    pic = simg(ref, "%s exterior rendering at SunRiver Firelight" % p["name"], 800, sizes=sizes) if ref else ""
    return '''<a class="plan-card" href="/floor-plans/%s">
  <div class="plan-img">%s%s</div>
  <div class="plan-body"><span class="sqft">%s</span><span class="arrow" aria-hidden="true"></span>
    <span class="name">%s</span><span class="meta">%s ft&sup2; | %s</span><span class="price">%s</span><span class="explore">Explore</span></div></a>''' % (
        p["slug"], pic, badge, p["squareFootage"], esc(p["name"]), "{:,}".format(p["squareFootage"]), esc(p.get("specLine", "")), esc(p.get("priceRange", "")))


def fp_card(p):
    """Floor plan card from the OFFICIAL Figma "Homes for Sale / Model Homes" frame (6:206): photo, number and
    name with a yellow underline, sand band with size, spec and price, then the Explore pill."""
    ref = plan_image(p)
    pic = simg(ref, "%s exterior rendering at SunRiver Firelight" % p["name"], 540, sizes="270px") if ref else ""
    badge = '<em>%s</em>' % esc(p["badge"]) if p.get("badge") else ""
    # keep each part together and let the line break after a bar, like the design ("2 BED | 2 BATH | +")
    spec = " ".join("%s&nbsp;|" % part.strip().replace(" ", "&nbsp;") for part in esc(p.get("specLine", "")).split("|"))[:-len("&nbsp;|")].replace("&nbsp;(", " (")
    return '''<a class="fp-card" href="/floor-plans/%s">
  <span class="fp-img">%s</span>
  <span class="fp-head"><span class="fp-num">%s%s</span><span class="fp-name">%s</span></span>
  <span class="fp-band"><span class="fp-sqft">%s ft<sup>2</sup></span><span class="fp-spec">%s</span><span class="fp-price">%s</span></span>
  <span class="fp-foot"><span class="fp-btn">Explore</span></span>
</a>''' % (p["slug"], pic, p["squareFootage"], badge, esc(p["name"]), p["squareFootage"], spec, esc(p.get("priceRange", "")))


def min_price(plans):
    vals = []
    for p in plans:
        m = re.search(r"\$([\d,]+)", p.get("priceRange") or "")
        if m:
            vals.append(int(m.group(1).replace(",", "")))
    return "${:,}".format(min(vals)) if vals else ""


def mh_card(p):
    """Plan card from the OFFICIAL Figma "Homes for Sale / Model Homes NEW" frame: photo with a yellow tag,
    number, name in yellow, size and spec line, serif price on sand."""
    ref = plan_image(p)
    pic = simg(ref, "%s exterior rendering at SunRiver Firelight" % p["name"], 782, sizes="(max-width: 700px) 100vw, 391px") if ref else ""
    tag = '<span class="mh-tag">%s</span>' % esc(p["badge"]) if p.get("badge") else ""
    spec = " &nbsp;|&nbsp; ".join(["%s ft" % p["squareFootage"]] + [esc(x.strip()) for x in (p.get("specLine") or "").split("|") if x.strip()])
    return '''<a class="mh-card" href="/floor-plans/%s">
  <span class="mh-img">%s%s</span>
  <span class="mh-body"><span class="mh-num">%s</span><span class="mh-name">%s</span><span class="mh-spec">%s</span><span class="mh-price">%s</span><span class="mh-go" aria-hidden="true"></span></span>
</a>''' % (p["slug"], pic, tag, p["squareFootage"], esc(p["name"]), spec, esc(p.get("priceRange", "")))


def build_floor_plans(plans):
    """Floor Plans main page: OFFICIAL Figma "Homes for Sale / Model Homes NEW" (6:206).
    Photo hero with the Founders tab, then every plan in a three-column grid."""
    grid = "".join(mh_card(p) for p in plans)
    add("/floor-plans", "Floor Plans", "%d SunRiver Firelight floor plans in Toquerville, Utah, starting at %s." % (len(plans), min_price(plans)), "life-overlay", '''
<section class="fah-hero fp-banner">
  %s
  <div class="wrap fah-hero-inner">
    <h1>Floor Plans</h1>
    <p class="fp-banner-sub">SunRiver Firelight</p>
  </div>
</section>
<section class="mh-section">
  <div class="wrap">
    <h2 class="visually-hidden">SunRiver Firelight floor plans</h2>
    <div class="mh-grid">%s</div>
  </div>
</section>
<section class="fl-founders">
  %s
  <div class="wrap fl-founders-inner">
    <div class="fl-founders-text">
      <h2>Be part of <span>history</span> at SunRiver Firelight</h2>
      <p>Become a member of the SunRiver Firelight Founders Club and be among the first 74 homeowners to help shape this exciting new community!</p>
      <a class="flp-btn light" href="/founders-club">Learn more</a>
    </div>
    %s
  </div>
</section>
<section class="fl-trails">
  <h2>Over 22 miles of trails</h2>
  %s
</section>
<section class="fl-smart">
  %s
  <div class="wrap fl-smart-inner">
    <h2>Explore our <span>Smart Home</span> options</h2>
    <p>Working alongside our talented designers, you can create a home that captures your imagination and leaves your home just plain smart.</p>
    <a class="flp-btn" href="/energy">Learn more</a>
  </div>
</section>''' % (img("/assets/img/floor-plans-sky.webp", "Blue sky with white clouds over Southern Utah", "fah-hero-img", "eager", 'style="object-position:50% 72%"'), grid,
         img(FG("fl-founders"), "", "fl-bg"), img(V("founders-badge-tilt.3k3jxq99pwu_k.svg"), "SunRiver Firelight Founders Club badge", "fl-badge"),
         img(FG("fl-trails"), "Red rock and mountain trail country near SunRiver Firelight", "fl-trails-img"),
         img(FG("fl-smart"), "", "fl-bg")))

    for i, p in enumerate(plans):
        build_plan(p, i, plans)


def contact_row(founders=True):
    """Founders Club card and Contact Our Sales Team card (OFFICIAL "Homes for Sale Home Detail", 6:503)."""
    fc = ""
    if founders:
        fc = '''<a class="hd-founders" href="/founders-club"><h2>Join the <span>SunRiver Firelight Founders Club</span></h2><p>Reserve your homesite now and lock in Founders Club pricing.</p>%s</a>''' % (
            img(V("founders-badge-tilt.3k3jxq99pwu_k.svg"), "", "hd-badge"))
    return '''<div class="hd-bottom%s">
      %s
      <div class="hd-sales">
        <div class="hd-sales-text"><h2>Contact Our Sales Team</h2><p class="hd-q">Questions? Inquiries?</p>
          <p class="hd-contact"><a href="mailto:info@sunriver.com">info@sunriver.com</a><span aria-hidden="true">|</span><a href="%s">%s</a></p>
          <a class="hd-btn yellow" href="/contact-us">Contact Us Today</a></div>
        <div class="hd-team">%s</div>
      </div>
    </div>''' % ("" if fc else " solo", fc, PHONE_TEL, PHONE, img("/assets/img/sales-team-2026.webp", "The SunRiver Firelight sales team"))


def thumbs_html(refs, alt, contain=()):
    if len(refs) < 2:
        return ""
    return '<div class="hd-thumbs%s">%s%s</div>' % (
        " has-more" if len(refs) > 4 else "",
        "".join('<button type="button" class="thumb%s" data-src="%s"%s aria-label="Show image %d">%s</button>' % (
            " is-active" if k == 0 else "", S(r, 1600), ' data-fit="contain"' if r in contain else "", k + 1, img(S(r, 320), "%s %d" % (alt, k + 1))) for k, r in enumerate(refs)),
        '<button type="button" class="see-more" aria-expanded="false">See more</button>' if len(refs) > 4 else "")


PLAN_MEDIA = json.loads((ROOT / "data" / "plan_media.json").read_text(encoding="utf-8"))


def plan_thumbs(p, refs, alt):
    """Thumbnail strip under a floor plan's main image: every rendering with its caption (garage option and so on),
    plus a Virtual Tour thumbnail that plays the 3D tour in the main viewer."""
    media = PLAN_MEDIA.get(p["name"], {})
    labels = media.get("labels") or []
    items = [(r, labels[k] if k < len(labels) else "") for k, r in enumerate(refs)] + [tuple(x) for x in media.get("extra") or []]
    out = []
    for k, (r, lab) in enumerate(items):
        out.append('<button type="button" class="thumb pd-thumb%s" data-src="%s" aria-label="Show %s"><span class="pd-thumb-img">%s</span>%s</button>' % (
            " is-active" if k == 0 else "", S(r, 1600), esc(lab or "image %d" % (k + 1)), img(S(r, 320), "%s %s" % (alt, lab or k + 1)),
            '<span class="pd-thumb-cap">%s</span>' % esc(lab) if lab else ""))
    if p.get("matterportId"):
        out.append('<button type="button" class="thumb pd-thumb pd-thumb-tour" data-tour="https://my.matterport.com/show/?m=%s&amp;play=1" aria-label="Play the %s virtual tour">'
                   '<span class="pd-thumb-img"><span class="pd-tour-ico" aria-hidden="true"></span>Virtual tour</span><span class="pd-thumb-cap">3D virtual tour</span></button>' % (p["matterportId"], esc(p["name"])))
    if len(out) < 2:
        return ""
    return '<div class="hd-thumbs pd-thumbs">%s</div>' % "".join(out)


ICON_HOBBY = '<svg class="chip-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 20l5-12 4 7 2-3 5 8z" fill="none" stroke="#335A97" stroke-width="1.8" stroke-linejoin="round"/><circle cx="17" cy="6" r="2" fill="none" stroke="#335A97" stroke-width="1.8"/></svg>'


def plan_chips(p):
    """Bed, Bath, Hobby, Garage chips, in the order of the Figma floor plan frame."""
    spec = p.get("specLine") or ""
    garage = re.search(r"(Ext\.\s*)?(\d+(?:\.\d+)?)\s*Car Garage", spec)
    chips = []
    if p.get("bedrooms"):
        chips.append('<span class="chip">%s%s Bed</span>' % (img(ICON_BED, "", "chip-icon"), num(p["bedrooms"])))
    if p.get("bathrooms"):
        chips.append('<span class="chip">%s%s Bath</span>' % (img(ICON_BATH, "", "chip-icon"), num(p["bathrooms"])))
    if "hobby" in spec.lower():
        chips.append('<span class="chip">%sHobby</span>' % ICON_HOBBY)
    if garage:
        chips.append('<span class="chip">%s%s%s Car Garage</span>' % (img(ICON_GARAGE, "", "chip-icon"), "Ext. " if garage.group(1) else "", garage.group(2)))
    return '<div class="chips pd-chips">%s</div>' % "".join(chips)


def plan_link_card(q):
    ref = plan_image(q)
    pic = simg(ref, "%s exterior rendering" % q["name"], 760, sizes="(max-width: 860px) 100vw, 380px") if ref else ""
    return '<a class="po-card" href="/floor-plans/%s"><span class="po-img">%s</span><span class="po-bar"><span class="po-sqft">%s</span><span class="po-name">%s</span><span class="po-go" aria-hidden="true"></span></span></a>' % (
        q["slug"], pic, q["squareFootage"], esc(q["name"]))


def build_plan(p, i, plans):
    """Floor plan page, built on the OFFICIAL Figma floor plan detail frame (the "Hamlet" version of
    "Homes for Sale Home Detail"): number and big name, gallery, price card with features, floor plan
    drawing card, virtual tour, other floor plans, Founders Club and sales team cards."""
    name = esc(p["name"])
    gallery = p.get("gallery") or []
    refs = [g["asset"] for g in gallery]
    alt = gallery[0].get("alt") if gallery and gallery[0].get("alt") else "%s at SunRiver Firelight" % p["name"]
    main = simg(refs[0], alt, 1400, loading="eager", sizes="(max-width: 860px) 100vw, 667px", priority=True) if refs else ""
    sqft = "{:,}".format(p["squareFootage"])
    beds, baths = num(p.get("bedrooms")), num(p.get("bathrooms"))
    spec = (p.get("specLine") or "").lower()
    extras = " and a hobby room" if "hobby" in spec else ""
    story = ("The %s offers %s sq ft on one level with %s beds, %s baths%s around a bright great room, "
             "in SunRiver Firelight, SunRiver's newest 55+ Active Adult community." % (p["name"], sqft, beds, baths, extras))
    feats = "".join("<li>%s</li>" % esc(f) for f in (p.get("features") or []))
    features = '<h2 class="pd-feat-title">Standard Luxury Features</h2><ul class="pd-feats">%s</ul>' % feats if feats else ""
    diagram = p.get("planDiagram") or {}
    drawing = ""
    if diagram.get("asset"):
        drawing = '''<div class="pd-plan">
      <h2>The %s Floor Plan</h2>
      <a class="pd-plan-img" href="%s" data-lightbox data-zoom>%s<span class="pd-zoom-hint">Click to zoom in and explore</span></a>
    </div>''' % (name, S(diagram["asset"], 2400), simg(diagram["asset"], diagram.get("alt") or "%s floor plan drawing" % p["name"], 940, sizes="(max-width: 860px) 100vw, 470px"))
    tour = ""
    if p.get("matterportId"):
        tour = '''<div class="pd-tour" id="tour">
      <h2>Take a virtual tour</h2>
      <div class="pd-tour-frame"><iframe src="https://my.matterport.com/show/?m=%s" title="%s 3D virtual tour" allow="xr-spatial-tracking; fullscreen" allowfullscreen loading="lazy"></iframe></div>
    </div>''' % (p["matterportId"], name)
    others = [plans[(i + k) % len(plans)] for k in (1, 2, 3) if len(plans) > k]
    base = re.search(r"\$([\d,]+)", p.get("priceRange") or "")
    seo.home_schema("/floor-plans/%s" % p["slug"], "%s floor plan at SunRiver Firelight" % p["name"], "plan", beds=p.get("bedrooms"), baths=p.get("bathrooms"),
                    sqft=p.get("squareFootage"), price=int(base.group(1).replace(",", "")) if base else None,
                    plan_image=S(diagram["asset"], 1600) if diagram.get("asset") else None)
    # A plan that is open as a model home says so, and points to the map of the model homes on the Contact page
    model_note = ('<p class="pd-model"><strong>Model home</strong><span>Walk the %s in person. <a href="/contact-us#visit">See where to find it</a></span></p>' % name
                  if p.get("badge") == "Model Home" else "")
    add("/floor-plans/%s" % p["slug"], "%s Floor Plan" % p["name"],
        "The %s at SunRiver Firelight: %s sq ft, %s, %s." % (p["name"], sqft, p.get("specLine", ""), p.get("priceRange", "")), "life", '''
<section class="hd pd">
  <div class="wrap">
    <a class="hd-back" href="/floor-plans">See all floor plans</a>
    <p class="pd-num">%s</p>
    <h1 class="pd-title">%s</h1>
    <div class="pd-top">
      <div class="hd-media viewer"><div class="viewer-main">%s</div>%s</div>
      <div class="pd-card">
        <p class="pd-price">%s</p>
        <p class="pd-line"><span>%s ft<sup>2</sup></span><strong>Smart Single-Level Living</strong></p>
        <p class="pd-story">%s</p>
        %s
        %s
        %s
        <div class="hd-actions"><a class="hd-btn solid" href="/contact-us">Schedule a Tour</a><a class="hd-btn hd-info" href="/contact-us#team">Request Info</a><a class="hd-btn hd-call" href="tel:+14356881000">Call Us</a></div>
      </div>
    </div>
    %s
    %s
    <div class="pd-others">
      <h2>Check out other floor plans</h2>
      <div class="pd-others-grid">%s</div>
    </div>
    %s
  </div>
</section>''' % (p["squareFootage"], name, main, plan_thumbs(p, refs, alt), esc(p.get("priceRange", "")), sqft, esc(story),
                 plan_chips(p), features, model_note, drawing, tour, "".join(plan_link_card(q) for q in others), contact_row()), body_class="sand-page")


# ================================================================== HOMES FOR SALE
def listing_sort_key(l):
    return (STATUS_ORDER.get(l.get("status"), 9), -int((l.get("statusDate") or "0000-00-00").replace("-", "")), l.get("title") or "")


def listing_sort_price(l):
    """The number the "Sort by" control uses: 0 for a home with no public price."""
    return 0 if (l.get("askForPricing") or not l.get("price")) else int(l["price"])


def listing_price(l):
    if l.get("askForPricing") or not l.get("price"):
        return "Ask for pricing"
    return money(l["price"])


def status_chip(status):
    return '<span class="status status-%s">%s</span>' % (slugify(status or ""), esc(status or ""))


def spec_chips(l, cls="chips"):
    chips = []
    if l.get("beds"):
        chips.append('<span class="chip">%s%s Bed</span>' % (img(ICON_BED, "", "chip-icon"), num(l["beds"])))
    if l.get("baths"):
        chips.append('<span class="chip">%s%s Bath</span>' % (img(ICON_BATH, "", "chip-icon"), num(l["baths"])))
    if l.get("garageSpaces"):
        chips.append('<span class="chip">%s%s Car Garage</span>' % (img(ICON_GARAGE, "", "chip-icon"), num(l["garageSpaces"])))
    return '<span class="%s">%s</span>' % (cls, "".join(chips))


def short_address(l):
    """'Home 26, 992 W Frank Ave, Toquerville, UT' -> '992 W Frank Ave, Toquerville, UT'"""
    return re.sub(r"^\s*Home\s+\d+,\s*", "", l.get("address") or "")


BADGE_LABEL = {"Move in Ready": "Move-In-Ready"}


def home_icon(cls="home-ico"):
    """The house (Build Job) icon from the lot map, marking a homesite number."""
    w, h, inner = lotmap.ICONS["build"]
    return '<svg class="%s" viewBox="0 0 %s %s" aria-hidden="true">%s</svg>' % (cls, w, h, inner)


def homesite_no(l):
    m = re.match(r"\s*Home\s+(\d+)", l.get("address") or "")
    return m.group(1) if m else ""


FOUNDERS_HOMESITES = 74  # the Founders Club covers SunRiver Firelight homesites 1 to 74 (Clark, Nov 2026)


def is_founders(l):
    """True for a Founders Club home. Only these listings show the badge, the Founders Club link and card, and the
    sentence about HOA dues."""
    n = homesite_no(l)
    return l.get("community") == "SunRiver Firelight" and n.isdigit() and 1 <= int(n) <= FOUNDERS_HOMESITES


def listing_card(l, plan_order=None):
    """Homes for sale card, styled like the developers' Vercel build (sunriver-website.vercel.app/homes-for-sale):
    status pill with a dot, plan name and square feet with a yellow underline, address and home number, price, spec chips."""
    photo = simg(l["photo"], l.get("photoAlt") or l.get("title"), 568, sizes="(max-width: 700px) 100vw, 284px") if l.get("photo") else ""
    # data-price drives the "Sort by" control: 0 for a home with no public price, which sorts to the end either way
    data = 'data-community="%s" data-status="%s" data-sqft="%s" data-beds="%s" data-baths="%s" data-garage="%s" data-hobby="%s" data-price="%s"' % (
        esc(l.get("community", "")), esc(l.get("status", "")), l.get("squareFootage") or 0, l.get("beds") or 0,
        l.get("baths") or 0, l.get("garageSpaces") or 0, l.get("hobbyRooms") or 0, listing_sort_price(l))
    if plan_order is not None:
        data += ' data-i="%d"' % plan_order   # the card's place in "Floor plan: A to Z" order, for the Sort by control
    st = l.get("status") or ""
    badge = '<span class="home-badge is-%s"><i aria-hidden="true"></i>%s</span>' % (slugify(st), esc(BADGE_LABEL.get(st, st))) if st else ""
    n = homesite_no(l)
    home_no = '<span class="home-no" title="Homesite %s">%s<span class="sr-only">Homesite </span>%s</span>' % (n, home_icon(), n) if n else ""
    feat = '<span class="home-feat">Featured Home</span>' if l.get("featured") else ""
    # a price, or "Ask for pricing"; a home under contract with no price shows none
    price = "" if (st == "Under Contract" and not l.get("price")) else listing_price(l)
    return '''<a class="home-card" href="/homes-for-sale/%s" %s><span class="home-card-in">
  <span class="home-img">%s%s%s</span>
  <span class="home-body">
    <span class="home-title"><span class="home-tl"><strong>%s</strong><span class="home-address">%s</span></span><span class="home-tr"><span class="home-sf">%s sf</span>%s</span></span>
    %s
    %s
  </span>
</span></a>''' % (l["slug"], data, photo, badge, feat, esc(clean(l.get("title"))), esc(short_address(l)),
             l.get("squareFootage") or "", home_no, '<span class="home-price">%s</span>' % price if price else "", spec_chips(l))


def box(name, value, label, checked=False):
    return '<label><input type="checkbox" name="%s" value="%s"%s><span>%s</span></label>' % (name, value, " checked" if checked else "", label)


def plus_group(name, label, options):
    """Minimum-count group (2+, 3+, 4+): square boxes like the design, only one on at a time."""
    return '<fieldset><legend>%s</legend><div class="opts two" data-single>%s</div></fieldset>' % (
        label, "".join(box(name, v, "%s+" % v) for v in options))


def build_homes(listings, plans=()):
    # The page opens sorted by price, low to high (Clark, Dec 2 2026): the cards are written in that order, so it is
    # right before any script runs. Each card also carries its place in the floor plan order (data-i), which the
    # "Floor plan: A to Z" choice puts back. A home with no public price goes last.
    ls = sorted(listings, key=listing_sort_key)
    by_price = sorted(enumerate(ls), key=lambda il: (listing_sort_price(il[1]) == 0, listing_sort_price(il[1]), il[0]))
    cards = "".join(listing_card(l, i) for i, l in by_price)
    comm = "".join(box("community", c, c, c == "SunRiver Firelight") for c in COMMUNITIES)
    stat = "".join(box("status", st, st) for st in STATUS_ORDER)
    sqft = "".join(box("sqft", "%d-%d" % (a, b), "%d-%d <small>ft2</small>" % (a, b)) for a, b in SQFT_RANGES)
    add("/homes-for-sale", "Homes for Sale", "Move-in ready and available homes at SunRiver Firelight, SunRiver Villas and SunRiver St. George.", "homes-overlay", '''
<section class="fah-hero hfs-hero">%s<div class="wrap fah-hero-inner"><h1>Homes for sale</h1></div></section>
<section class="hfs">
  <div class="wrap hfs-grid">
    <aside class="filters" aria-label="Filter homes">
      <form id="home-filters">
        <button type="button" class="filters-title" aria-expanded="false" aria-controls="filters-body">Filter<svg class="filters-chev" viewBox="0 0 16 16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 6l4 4 4-4"/></svg></button>
        <div class="filters-body" id="filters-body">
        <fieldset><legend>Community</legend><div class="opts">%s</div></fieldset>
        <fieldset><legend>Status</legend><div class="opts">%s</div></fieldset>
        <fieldset><legend>SQFT</legend><div class="opts">%s</div></fieldset>
        %s%s%s%s
        <button type="submit" class="filter-btn">Filter</button>
        <a class="filter-btn filter-map" href="#map">View map</a>
        </div>
      </form>
    </aside>
    <div class="hfs-results">
      <div class="hfs-bar">
        <p class="results-count" aria-live="polite"><span id="home-count">%d</span> homes</p>
        <label class="hfs-sort"><span>Sort by</span>
          <select id="home-sort" aria-label="Sort homes">
            <option value="price-asc" selected>Price: low to high</option>
            <option value="price-desc">Price: high to low</option>
            <option value="plan">Floor plan: A to Z</option>
          </select>
        </label>
      </div>
      <div class="home-grid" id="home-grid">%s</div>
      <div class="empty-state" id="home-empty" hidden><h2 class="h3">No homes match those filters.</h2><p>Try widening your search, or talk with our sales team about homes coming soon.</p>%s</div>
    </div>
  </div>
</section>
<section class="hfs-map" id="map">
  <div class="wrap">
    <p class="li-eyebrow" id="lot-map">SunRiver Firelight lot map</p>
    <h2 class="li-title">See every homesite.</h2>
    <p class="li-copy">Homes for sale link straight to their listing. Open homesites are ready for the floor plan you choose.</p>
    %s
    <div class="li-walk"><div><h3>Walk the ground.</h3><p>The right location makes more sense in person.</p></div><div class="li-walk-btns"><a class="li-btn solid" href="/contact-us">Meet with an agent</a><a class="li-btn" href="#home-grid">See all homes for sale</a></div></div>
  </div>
</section>''' % (img("/assets/img/hfs-red-rock.webp", "Red rock formations and desert brush under a clear blue sky", "fah-hero-img", "eager"), comm, stat, sqft,
                  plus_group("beds", "Beds", [2, 3, 4]), plus_group("baths", "Bath", [2, 3, 4]), plus_group("garage", "Garage", [2, 3, 4]),
                  plus_group("hobby", "Hobby", [1, 2]), len(ls), cards, btn("Contact Sales", "/contact-us"), lotmap.svg(plans, listings)), body_class="sand-page")

    for l in ls:
        build_listing(l, plans=plans, listings=listings)


def listing_story(l):
    """Heading and paragraph for the description card. Uses the CMS description when one is published."""
    sa = short_address(l)
    city = sa.split(",")[1].strip() if sa.count(",") >= 2 else "Southern Utah"
    head = "Single Family Home in %s" % city
    d = l.get("description")
    if isinstance(d, list):
        d = " ".join("".join(c.get("text", "") for c in b.get("children", [])) for b in d if isinstance(b, dict) and b.get("_type") == "block")
    if isinstance(d, str) and d.strip():
        return head, clean(d.strip())
    title = clean(l.get("title") or "")
    comm = COMMUNITY_LABEL.get(l.get("community"), l.get("community") or "SunRiver")
    parts = []
    if l.get("beds"):
        parts.append("%s bedrooms" % num(l["beds"]))
    if l.get("baths"):
        parts.append("%s bathrooms" % num(l["baths"]))
    if l.get("hobbyRooms"):
        parts.append("a hobby room")
    if l.get("garageSpaces"):
        parts.append("a %s car garage" % num(l["garageSpaces"]))
    spec = (", ".join(parts[:-1]) + " and " + parts[-1]) if len(parts) > 1 else "".join(parts)
    plan = "This %s floor plan home" % title if title and title.lower() != "single family" else "This single family home"
    status = {"Move in Ready": " It is move in ready, so you can settle in and start living here right away.",
              "Under Construction": " It is under construction now.",
              "For Sale": " It is available now.",
              "Under Contract": " It is under contract. Our sales team can show you similar homes.",
              "Sold": " It has sold. Our sales team can show you similar homes."}.get(l.get("status"), "")
    extra = ""
    if l.get("community") == "SunRiver Firelight":
        extra = (" SunRiver Firelight is SunRiver's newest 55+ community, just west of Toquerville with mountain views in every direction "
                 "and Zion 31 minutes away.")
        if is_founders(l):
            extra += " Founders Club homeowners get two years of HOA dues paid by SunRiver."
    return head, "%s at %s has %s of living space%s.%s%s" % (
        plan, comm, "{:,} sq ft".format(l.get("squareFootage") or 0), (" with " + spec) if spec else "", status, extra)


STATUS_DOT = {"Move in Ready": "ready", "Under Construction": "construction", "For Sale": "ready", "Coming Soon": "soon", "Under Contract": "contract", "Sold": "sold"}
ICON_CAMERA = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="6" width="18" height="14" rx="2"/><circle cx="12" cy="13" r="3.5"/><path d="M8 6l1.5-2h5L16 6"/></svg>'


ICON_PLAY = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M8.2 5.4v13.2a.8.8 0 0 0 1.2.7l11-6.6a.8.8 0 0 0 0-1.4l-11-6.6a.8.8 0 0 0-1.2.7z"/></svg>'
_YT_THUMB = {}


def yt_thumb(vid):
    """Still image for a YouTube video. The large one when YouTube has it, else the standard one every video has.
    Both show an upright (Shorts) video in the middle third of a wide frame; the page crops to that middle (styles.css)."""
    if vid not in _YT_THUMB:
        big, small = "https://i.ytimg.com/vi/%s/maxresdefault.jpg" % vid, "https://i.ytimg.com/vi/%s/hqdefault.jpg" % vid
        url = big
        if os.environ.get("OFFLINE") != "1":
            try:
                req = urllib.request.Request(big, method="HEAD", headers={"User-Agent": "sunriver-build"})
                with urllib.request.urlopen(req, timeout=8):
                    pass
            except urllib.error.HTTPError as e:
                if e.code == 404:
                    url = small
            except Exception:
                pass  # could not check: keep the large one, which every current video has
        _YT_THUMB[vid] = url
    return _YT_THUMB[vid]


def listing_media(l, pics, vids, alt, plan_url, map_anchor):
    """The photos at the top of a listing (Clark, Nov 2026). Video tours come after all the photos, on every listing
    (Clark, Dec 3 2026): in the viewer they are the last items, and "Video Tour" jumps straight to the first one.
    Five or more photos and videos make a mosaic, one large and four small, which is all photos whenever the home
    has five of them; a home with fewer shows one wide photo, with its videos in a column beside it. Any tile,
    "Photo Gallery", "Video Tour" or the count opens the full-screen viewer (site.js "Photo viewer"), which reads
    everything from the JSON list here and plays the videos in place."""
    name = clean(l.get("title")) or "this home"
    items = [("p", r) for r in pics] + [("v", v) for v in vids]
    n, n_pics = len(items), len(pics)
    first_vid = n_pics if vids else None   # where the videos start in the viewer
    numbered = list(enumerate(items))
    side = min(2, sum(1 for _, (kind, _) in numbered[1:] if kind == "v"))
    mosaic = n >= 5
    shown = numbered[:5] if mosaic else numbered[:1] + [x for x in numbered[1:] if x[1][0] == "v"][:side]
    layout = "hm-mosaic" if mosaic else ("hm-duo hm-duo-%d" % side if side else "hm-solo")
    tiles, shot = [], 0
    for pos, (k, (kind, r)) in enumerate(shown):
        big = pos == 0
        if kind == "v":
            tiles.append('<button type="button" class="hm-tile is-vid" data-pv-open="%d" aria-label="Play the video tour of %s"><img src="%s" alt="" loading="%s" decoding="async"><span class="hm-play">%s</span></button>' % (
                k, esc(name), yt_thumb(r), "eager" if big else "lazy", ICON_PLAY))
            continue
        shot += 1
        sizes = "(max-width: 860px) 1px, 25vw"
        if big:
            sizes = "(max-width: 860px) 100vw, 50vw" if mosaic else "(max-width: 860px) 100vw, 1200px"
        pic = simg(r, alt if big else "%s photo %d" % (alt, shot), 1400 if big else 800, loading="eager" if big else "lazy", sizes=sizes, priority=big)
        tiles.append('<button type="button" class="hm-tile" data-pv-open="%d" aria-label="Open photo %d of %d">%s</button>' % (k, shot, n_pics, pic))
    status = l.get("status") or ""
    badge = '<span class="hm-pill hm-status is-%s">%s</span>' % (STATUS_DOT.get(status, "other"), esc(BADGE_LABEL.get(status, status))) if status else ""
    count = '<button type="button" class="hm-pill hm-count" data-pv-open="0">%s%d Photos</button>' % (ICON_CAMERA, n_pics) if n_pics > 1 else ""
    btns = []
    if n_pics > 1:
        btns.append('<button type="button" class="hm-pill" data-pv-open="0">Photo Gallery</button>')
    if vids:
        btns.append('<button type="button" class="hm-pill" data-pv-open="%d">%sVideo Tour</button>' % (first_vid, ICON_PLAY))
    if plan_url:
        btns.append('<a class="hm-pill" href="%s">%s Floor Plan</a>' % (plan_url, esc(clean(l.get("title")))))
    btns.append('<a class="hm-pill" href="#%s">Map</a>' % map_anchor)
    data, shot = [], 0
    for kind, r in items:
        if kind == "v":
            data.append({"v": r, "t": yt_thumb(r), "a": "Video tour of %s" % name})
        else:
            shot += 1
            data.append({"s": S(r, 1600), "t": S(r, 320), "a": "%s photo %d" % (alt, shot)})
    photos = json.dumps(data, separators=(",", ":")).replace("</", "<\\/")
    return """<div class="hm %s" data-pv>
      <div class="hm-grid">%s%s%s</div>
      <div class="hm-btns">%s</div>
      <script type="application/json" class="hm-photos">%s</script>
    </div>""" % (layout, "".join(tiles), badge, count, "".join(btns), photos)


def build_listing(l, path=None, plans=(), listings=()):
    """Listing page (Clark, Nov 2026): photo mosaic, then the address with the home's numbers beside it, the buttons
    and price breakdown in a side column, the community map with this homesite outlined, the street map, the sales
    team. Video tours are in with the photos at the top."""
    pics = ([l["photo"]] if l.get("photo") else []) + [g for g in (l.get("gallery") or []) if g != l.get("photo")]
    alt = l.get("photoAlt") or l.get("title")
    home_no = homesite_no(l)
    title = clean(l.get("title"))
    firelight = l.get("community") == "SunRiver Firelight"
    comm = COMMUNITY_LABEL.get(l.get("community"), l.get("community", ""))
    plan = next((q for q in plans if q.get("name", "").lower() == (title or "").lower()), None) if firelight else None
    plan_url = "/floor-plans/%s" % plan["slug"] if plan else ""
    locator = lotmap.locator(plans, listings, int(home_no), "Homesite %s" % home_no) if firelight and home_no else ""
    vids = [v for v in (l.get("youtubeShortIds") or []) if v]
    media = listing_media(l, pics, vids, alt, plan_url, "homesite-map" if locator else "location") if pics or vids else ""
    addr = short_address(l) or l.get("address") or ""
    street, _, city = addr.partition(",")
    if l.get("noStreet"):   # no street address on file: the homesite number heads the page
        street, city = "Homesite %s" % home_no, addr
    stats = [(home_no, "Homesite") if home_no and not l.get("noStreet") else None,   # homesite number leads the stats row (Clark, Dec 20 2026)
             (num(l["beds"]), "Beds") if l.get("beds") else None, (num(l["baths"]), "Baths") if l.get("baths") else None,
             (num(l["garageSpaces"]), "Car garage") if l.get("garageSpaces") else None,
             ("{:,}".format(l["squareFootage"]), "Sq. ft.") if l.get("squareFootage") else None]
    stats_html = "".join(
        ('<div class="hm-site" title="Homesite %s"><b>%s</b><span>%s<span class="sr-only">Homesite</span></span></div>' % (x[0], x[0], home_icon())
         if i == 0 and x[1] == "Homesite" else "<div><b>%s</b><span>%s</span></div>" % x)   # house icon in place of the word, faded (Clark, Dec 20 2026)
        for i, x in enumerate(stats) if x)
    # the line of crumbs under the stats is gone (Clark, Dec 20 2026)
    crumbs = []
    if home_no:
        crumbs.append("Homesite %s" % home_no)
    if title and title.lower() != "single family":
        crumbs.append('Based on the <a href="%s">%s</a> floor plan' % (plan_url, esc(title)) if plan_url else "%s floor plan" % esc(title))
    if comm:
        crumbs.append(esc(comm))
    _, story = listing_story(l)
    feat = '<p class="hd-feat"><strong>Featured Home</strong>Ask for pricing!</p>' if l.get("featured") else ""
    breakdown = ""
    if l.get("basePrice") and l.get("status") != "Sold":   # a sold home shows its total price only (Clark, Dec 4 2026)
        rows = [("%s base price" % title, money(l["basePrice"]))]
        rows += [(clean(lbl), money(a) if a else "Included") for lbl, a in l.get("options") or []]
        if l.get("upgrades"):
            rows.append(("Design upgrades", money(l["upgrades"])))
        # the design upgrade credit shows here, in the price breakdown, and nowhere else on the listing (Clark, Dec 3 2026)
        credit_row = '<div class="hm-break-credit"><dt>%s</dt><dd>&minus;%s</dd></div>' % (esc(l["creditLabel"]), money(l["credit"])) if l.get("credit") else ""
        breakdown = '<dl class="hm-break">%s%s<div class="hm-break-total"><dt>Price</dt><dd>%s</dd></div></dl>' % (
            "".join("<div><dt>%s</dt><dd>%s</dd></div>" % (esc(a), b) for a, b in rows), credit_row, listing_price(l))
    more = []
    if plan_url:
        more.append('<a href="%s">%s floor plan</a>' % (plan_url, esc(title)))
    founders = is_founders(l)
    if founders:
        more.append('<a href="/founders-club">Founders Club</a>')
    more_html = '<div class="hm-more"><div><p>Learn more</p>%s</div>%s</div>' % (
        "".join(more), '<a class="hm-badge" href="/founders-club">%s</a>' % img(FOUNDERS_BADGE, "SunRiver Firelight Founders Club: this is a Founders Club homesite", sizes="112px") if founders else "") if more else ""
    site_map = ""
    if locator:
        site_map = """<div class="hm-map" id="homesite-map">
      <div class="hm-map-head"><div><p class="hm-eyebrow">Community map</p><h2>Where Homesite %s sits</h2></div><a class="hd-btn" href="/homes-for-sale#lot-map">See every homesite</a></div>
      %s
    </div>""" % (home_no, locator)
    where = [x.strip() for x in addr.split(",")]
    region = where[2].split() if len(where) > 2 else []
    postal = dict([("streetAddress", where[0])] + ([("addressLocality", where[1])] if len(where) > 1 else [])
                  + ([("addressRegion", region[0])] if region else []) + ([("postalCode", region[1])] if len(region) > 1 else []))
    seo.home_schema(path or "/homes-for-sale/%s" % l["slug"], "%s, %s" % (title, addr), "listing", beds=l.get("beds"), baths=l.get("baths"),
                    sqft=l.get("squareFootage"), price=None if l.get("askForPricing") else l.get("price"),
                    available=l.get("status") in ("Move in Ready", "For Sale"), address=postal)
    add(path or "/homes-for-sale/%s" % l["slug"], "%s, %s" % (title, addr),
        "%s at %s: %s sq ft, %s bed, %s bath. %s." % (title, l.get("address") or "", "{:,}".format(l.get("squareFootage") or 0), num(l.get("beds")), num(l.get("baths")), l.get("status", "")), "homes", """
<section class="hd hm-page">
  <div class="wrap">
    <a class="hd-back" href="/homes-for-sale">See all homes for sale</a>
    %s
    <div class="hm-info">
      <div class="hm-main">
        <div class="hm-head">
          <div class="hm-addr"><h1>%s</h1><p class="hm-city">%s</p><p class="hm-price">%s</p></div>
          <div class="hm-stats%s">%s</div>
        </div>
        <p class="hm-desc">%s</p>
      </div>
      <aside class="hm-side" aria-label="Contact and price">
        %s
        <a class="hd-btn solid" href="/contact-us">Schedule a Tour</a>
        <div class="hm-two"><a class="hd-btn" href="/contact-us#team">Request Info</a><a class="hd-btn" href="tel:+14356881000">Call Us</a></div>
        %s
        %s
      </aside>
    </div>
    %s
    <div class="hm-loc" id="location">
      <p class="hm-eyebrow">Location</p>
      <div class="hd-map hm-gmap"><iframe src="https://www.google.com/maps?q=%s&amp;output=embed" title="Map of %s" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe></div>
    </div>
    %s
  </div>
</section>""" % (media, esc(street.strip()), esc(city.strip()), listing_price(l), " has-site" if stats and stats[0] else "", stats_html, esc(story),
         feat, breakdown, more_html, site_map, esc(addr).replace(" ", "+"), esc(addr),
         contact_row(founders)), body_class="sand-page")


# ================================================================== BLOG
PER_PAGE = 24


def render_spans(children, mark_defs):
    defs = {d.get("_key"): d for d in mark_defs or []}
    out = []
    for c in children or []:
        t = esc(clean(c.get("text", ""))).replace("\n", "<br>")
        for m in reversed(c.get("marks") or []):
            if m == "strong":
                t = "<strong>%s</strong>" % t
            elif m == "em":
                t = "<em>%s</em>" % t
            elif m == "underline":
                t = "<u>%s</u>" % t
            elif m == "strike-through":
                t = "<s>%s</s>" % t
            elif m == "code":
                t = "<code>%s</code>" % t
            elif m in defs and defs[m].get("_type") == "link" and defs[m].get("href"):
                href = defs[m]["href"]
                ext = href.startswith("http") and "sunriver.com" not in href
                t = '<a href="%s"%s>%s</a>' % (esc(href), ' target="_blank" rel="noopener"' if ext else "", t)
        out.append(t)
    return "".join(out)


YT_LINE = re.compile(r"^https?://(?:www\.|m\.)?(?:youtube\.com/(?:watch\?(?:\S*&)?v=|shorts/|embed/)|youtu\.be/)([\w-]{11})\S*$")


def yt_block_id(b):
    """The YouTube id when a paragraph of a post is nothing but a YouTube address, otherwise None. That is how a video
    goes into a Bucketlist post (Dec 2026): paste the video's address on a line of its own in Sanity."""
    if not isinstance(b, dict) or b.get("_type") != "block" or b.get("listItem"):
        return None
    m = YT_LINE.match("".join(c.get("text", "") for c in b.get("children") or []).strip())
    return m.group(1) if m else None


def yt_tall_id(b):
    """The id when the paragraph is the address of a YouTube Short (youtube.com/shorts/...). Put straight after a video's
    address, it is that video's tall version, which phones play instead of the wide one."""
    vid = yt_block_id(b)
    return vid if vid and "/shorts/" in "".join(c.get("text", "") for c in b.get("children") or []) else None


def yt_player(vid, title, poster="", tall=None):
    """A video in a post: its picture with a play button. The player itself loads only when someone presses play
    ("Post videos" in site.js), so the page stays fast and nothing is sent to YouTube before then. tall: the id of
    the same video as a Short, for phones."""
    poster = poster or '<img src="https://i.ytimg.com/vi/%s/hqdefault.jpg" alt="" loading="lazy" decoding="async" width="480" height="360">' % esc(vid)
    return ('<div class="post-video" data-post-yt="%s"%s data-title="%s"><button type="button" aria-label="Play the video: %s">%s'
            '<span class="post-video-play" aria-hidden="true"></span></button></div>') % (
                esc(vid), ' data-post-yt-tall="%s"' % esc(tall) if tall else "", esc(title), esc(title), poster)


def portable_text(body, video_title="Video"):
    out, list_type, items = [], None, []

    def flush():
        nonlocal list_type, items
        if list_type:
            tag = "ol" if list_type == "number" else "ul"
            out.append("<%s>%s</%s>" % (tag, "".join("<li>%s</li>" % i for i in items), tag))
        list_type, items = None, []

    body = list(body or [])
    skip = False
    for n, b in enumerate(body):
        if skip:            # the tall version of the video before it
            skip = False
            continue
        t = b.get("_type")
        if t == "block" and b.get("listItem"):
            if list_type != b["listItem"]:
                flush()
                list_type = b["listItem"]
            items.append(render_spans(b.get("children"), b.get("markDefs")))
            continue
        flush()
        if yt_block_id(b):
            tall = yt_tall_id(body[n + 1]) if n + 1 < len(body) and not yt_tall_id(b) else None
            skip = bool(tall)
            out.append(yt_player(yt_block_id(b), video_title, tall=tall))
            continue
        if t == "block":
            inner = render_spans(b.get("children"), b.get("markDefs"))
            if not inner.strip():
                continue
            style = b.get("style") or "normal"
            tag = {"h1": "h2", "h2": "h2", "h3": "h3", "h4": "h4", "h5": "h4", "h6": "h4", "blockquote": "blockquote"}.get(style, "p")
            out.append("<%s>%s</%s>" % (tag, inner, tag))
        elif t == "image" and (b.get("asset") or {}).get("_ref"):
            ref = b["asset"]["_ref"]
            out.append('<figure>%s</figure>' % simg(ref, b.get("alt") or "", 1000, sizes="(max-width: 820px) 100vw, 760px"))
    flush()
    return "\n".join(out)


def post_card(p):
    cat = (p.get("categories") or [None])[0]
    cover = simg(p["cover"], p["title"], 640, sizes="(max-width: 700px) 100vw, 30vw") if p.get("cover") else ""
    return '''<a class="post-card" href="/bucketlistliving/%s"><div class="photo">%s</div>%s<h3>%s</h3><time datetime="%s">%s</time></a>''' % (
        p["slug"], cover, '<span class="post-cat">%s</span>' % esc(cat) if cat else "", esc(clean(p["title"])),
        esc((p.get("publishDate") or "")[:10]), nice_date(p.get("publishDate")))


def story_card(p, sizes="(max-width: 860px) 100vw, 320px"):
    """Story card in the Live On 04 style: rounded photo, bold title, date."""
    cover = simg(p["cover"], p["title"], 700, sizes=sizes) if p.get("cover") else ""
    return '<a class="lon-post" href="/bucketlistliving/%s"><span class="lon-post-img">%s</span><strong>%s</strong><time datetime="%s">%s</time><span class="lon-post-more">Read more<span class="lon-post-arrow" aria-hidden="true"></span></span></a>' % (
        p["slug"], cover, esc(clean(p["title"])), esc((p.get("publishDate") or "")[:10]), nice_date(p.get("publishDate")))


def meta_desc(text, limit=155):
    """A search result description: one line of plain text (no stray spaces or leftover HTML codes), cut at a word,
    about as long as Google shows."""
    text = re.sub(r"\s+", " ", re.sub(r"&nbsp;|&#160;|&#xa0;", " ", text or "", flags=re.I)).strip()
    if len(text) <= limit:
        return text
    return text[:limit - 2].rsplit(" ", 1)[0].rstrip(" ,.;:-") + "..."


def blog_listing(posts, base, title_html, intro_html, page_title, description, cats, current_cat=None):
    """Bucketlist Living listing, in the Live In / Out / On style: hero, a lead intro and the latest story as a
    featured card on the main page, then category chips and the story cards on a cream band."""
    pages = max(1, math.ceil(len(posts) / float(PER_PAGE)))
    chips = '<nav class="cat-chips bl-chips" aria-label="Categories"><a href="/bucketlistliving"%s>All</a>%s</nav>' % (
        ' aria-current="page"' if not current_cat else "",
        "".join('<a href="/bucketlistliving/category/%s"%s>%s</a>' % (slugify(c), ' aria-current="page"' if c == current_cat else "", esc(c)) for c in cats))
    for n in range(1, pages + 1):
        chunk = posts[(n - 1) * PER_PAGE: n * PER_PAGE]
        lead = ""
        if n == 1 and not current_cat and chunk:
            top, chunk = chunk[0], chunk[1:]
            cat = (top.get("categories") or [None])[0]
            excerpt = clean(top.get("excerpt")) or clean(" ".join(
                "".join(c.get("text", "") for c in b.get("children", [])) for b in (top.get("body") or []) if b.get("_type") == "block"))
            if len(excerpt) > 190:
                excerpt = excerpt[:190].rsplit(" ", 1)[0].rstrip(",.;:") + "..."
            lead = '''
<section class="fl-promo-wrap bl-feature bl-feature-top">
  <div class="wrap li-in">
    <p class="li-eyebrow">Latest story</p>
    <a class="fl-promo" href="/bucketlistliving/%s" aria-label="Read %s">
      <span class="fl-promo-img">%s</span>
      <span class="fl-promo-text">
        <span class="li-eyebrow">%s</span>
        <span class="fl-promo-h">%s</span>
        <span class="fl-promo-p">%s</span>
        <span class="fl-promo-go" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M5 12h13M13 6l6 6-6 6"/></svg></span>
      </span>
    </a>
  </div>
</section>''' % (top["slug"], esc(clean(top["title"])),
                 simg(top["cover"], top["title"], 1200, sizes="(max-width: 860px) 100vw, 470px") if top.get("cover") else "",
                 esc(cat) if cat else nice_date(top.get("publishDate")), esc(clean(top["title"])), esc(excerpt))
        prev = '<a class="li-btn" href="%s">Newer stories</a>' % (base if n == 2 else "%s/page/%d" % (base, n - 1)) if n > 1 else ""
        nxt = '<a class="li-btn blue" href="%s/page/%d">Older stories</a>' % (base, n + 1) if n < pages else ""
        pager = '<nav class="li-btns center bl-pager" aria-label="Pages">%s%s</nav><p class="bl-page-of">Page %d of %d</p>' % (prev, nxt, n, pages) if pages > 1 else ""
        add(base if n == 1 else "%s/page/%d" % (base, n), page_title if n == 1 else "%s, page %d" % (page_title, n), description, "life", '''
%s%s
<section class="li-plans bl-list">
  <div class="wrap li-in">
    <p class="li-eyebrow">%s</p>
    <h2 class="li-title">%s</h2>
    %s
    <div class="lon-posts bl-grid">%s</div>
    %s
  </div>
</section>''' % (title_html + intro_html, lead, "All stories" if not current_cat else "Category",
                 "Every story, newest first." if not current_cat else esc(current_cat), chips, "".join(story_card(p) for p in chunk), pager))


def build_blog(posts):
    posts = sorted(posts, key=lambda p: p.get("publishDate") or "", reverse=True)
    cats = sorted(set(c for p in posts for c in (p.get("categories") or []) if c))
    # Clark, Nov 2026: no line under the wordmark; the banner keeps its height and the wordmark sits in the middle (fh-solo)
    banner = full_hero(img(V("bucketlist-wordmark.3qnr5_89a42b3.png"), "Bucketlist Living", "wordmark", "eager"),
                       src=V("bucketlist-banner.02if0nz4sgehw.webp"), cls="fh-blog fh-solo")
    blog_listing(posts, "/bucketlistliving", banner, "", "#bucketlistliving", "Bucketlist Living: stories, events and guides from SunRiver Firelight and Southern Utah.", cats)
    for c in cats:
        cp = [p for p in posts if c in (p.get("categories") or [])]
        blog_listing(cp, "/bucketlistliving/category/%s" % slugify(c), full_hero(esc(c), eyebrow="Category", src=V("bucketlist-banner.02if0nz4sgehw.webp"), cls="fh-blog"), "", "%s | #bucketlistliving" % c,
                     "%s stories from Bucketlist Living at SunRiver." % c, cats, c)

    for i, p in enumerate(posts):
        more = [q for q in posts[max(0, i - 2): i + 6] if q is not p][:4]
        chips = '<div class="post-chips"><a href="/bucketlistliving">#bucketlistliving</a>%s</div>' % "".join(
            '<a href="/bucketlistliving/category/%s">%s</a>' % (slugify(c), esc(c)) for c in (p.get("categories") or []) if c)
        # A post that opens with a video shows the video where the cover photo would be (the photo is its picture and
        # still fronts the story's cards), and ends with a button to schedule a visit.
        blocks = p.get("body") or []
        lead = yt_block_id(blocks[0]) if blocks else None
        cover_img = simg(p["cover"], p["title"], 1400, loading="eager", sizes="(max-width: 1100px) 100vw, 1040px", priority=True) if p.get("cover") else ""
        if lead:
            tall = yt_tall_id(blocks[1]) if len(blocks) > 1 and not yt_tall_id(blocks[0]) else None
            blocks = blocks[2:] if tall else blocks[1:]
            cover = yt_player(lead, clean(p["title"]), cover_img, tall=tall)
        else:
            cover = '<div class="post-cover">%s</div>' % cover_img if cover_img else ""
        cta = '<p class="post-cta"><a class="btn blue-btn" href="/contact-us">Schedule a visit</a></p>' if lead else ""
        desc = meta_desc(clean(p.get("excerpt")) or clean(" ".join(
            "".join(c.get("text", "") for c in b.get("children", [])) for b in p["body"] if b.get("_type") == "block" and not yt_block_id(b))))
        add("/bucketlistliving/%s" % p["slug"], clean(p["title"]), desc, "life", '''
<article class="section post">
  <div class="wrap post-wrap">
    %s
    %s
    <header class="post-head"><h1>%s</h1><time datetime="%s">%s</time></header>
    <div class="post-body">%s</div>
    %s
  </div>
</article>
<section class="li-plans bl-list">
  <div class="wrap li-in">
    <p class="li-eyebrow">#bucketlistliving</p>
    <h2 class="li-title">More stories.</h2>
    <div class="lon-posts bl-more">%s</div>
    <div class="li-btns bl-pager">%s</div>
  </div>
</section>''' % (chips, cover, esc(clean(p["title"])), esc((p.get("publishDate") or "")[:10]), nice_date(p.get("publishDate")),
                 portable_text(blocks, clean(p["title"])), cta, "".join(story_card(q) for q in more[:3]), '<a class="li-btn blue" href="/bucketlistliving">See all stories</a>'))


# ================================================================== LIVE IN (OFFICIAL Figma "Live In", work in progress)
# The three flip cards under 04 / The Design Center (1 Choose your plan and lot, 2 See full-size samples,
# 3 Know what it costs) are parked, not deleted: set this to True to bring them back.
SHOW_DC_FLIPS = False
SHOW_LON_HONEST = False  # Live On "the part nobody else will say out loud" card, not in the current Figma; parked


def plan_belt(plans):
    """All plans, smallest to largest (the Floor Plan Book order), as two staggered rows that bleed off the edges and
    drift slowly left on one continuous belt (Live In and SunRiver Firelight). Hover or focus pauses them."""
    ordered = sorted(plans, key=lambda q: q["squareFootage"])
    belt = "".join(plan_link_card(q) for q in ordered)
    quiet = belt.replace('<a class="po-card"', '<a class="po-card" tabindex="-1" aria-hidden="true"')
    return "".join('<div class="li-plan-track li-plan-track-%d"><div class="li-plan-belt">%s%s%s%s</div></div>' % (
        n, quiet, belt if n == 1 else quiet, quiet, quiet) for n in (1, 2))


def build_live_in(plans, listings):
    """Live In page from the OFFICIAL Figma "Live In" frame: photo hero, intro, the floor plans,
    a yellow visit band, homes ready now, and the available lots section (lot map to come)."""
    # All seven plans, smallest to largest (the Floor Plan Book order), as two staggered rows that bleed off the
    # edges like the Figma: row one opens on Hamlet, August, Tara; row two picks up at Evergreen. Both rows drift
    # slowly left on one continuous belt so every plan comes through; hover or focus pauses them.
    rows = plan_belt(plans)
    ready = sorted([l for l in listings if l.get("status") in ("Move in Ready", "For Sale")], key=listing_sort_key)[:6]
    sizes = sorted(p["squareFootage"] for p in plans)
    # 04 / The Design Center: three cards that flip on hover (or tap) to a photo
    steps = [("1", "Choose your plan and lot", "Start with the footprint and place you want to call home.",
              FG("hfs-hero"), "Aerial view of homesites at SunRiver Firelight"),
             ("2", "See full-size samples", "Cabinetry, countertops, flooring, tile, fixtures, lighting, and paint, with a designer beside you.",
              "/assets/img/design-center-samples.webp", "A SunRiver designer showing full-size countertop samples at the Design Center"),
             ("3", "Know what it costs", "Leave knowing what your home will look like and what each selection costs.",
              S("image-4002cc30c79b533f3eab3b908037c2757c646f0e-2000x1333-jpg", 900), "The finished kitchen in the Astoria model home")]
    flips = "".join('''<div class="li-flip" tabindex="0"><div class="li-flip-in">
      <div class="li-flip-front"><span class="li-flip-num">%s</span><h3>%s</h3><p>%s</p></div>
      <div class="li-flip-back" aria-hidden="true">%s<span>%s</span></div></div></div>''' % (n, t, d, img(src, alt), t) for n, t, d, src, alt in steps)
    add_with_firelight("/live-in", "Live In", "Live In at SunRiver Firelight: seven floor plans, homes ready now and homesites to choose from.", "life-overlay", '''
<section class="fah-hero li-hero keep-tall">
  %s
  <div class="wrap fah-hero-inner"><h1>Live In</h1></div>
</section>
<section class="li-intro li-lead">
  <div class="wrap li-in">
    <h2><span class="li-u">Live In</span> is the home itself.</h2>
    <p class="li-serif"><strong>A new home for exactly this stage.</strong> Not a smaller version of the house you are leaving. A better fit for the chapter you are starting. Open kitchens, hobby rooms, extended garages, customization throughout. Quality that refuses compromise. Twenty-five years and 2,600 homes taught us what holds up, and everything below is the result.</p>
    <div class="li-btns"><a class="li-btn solid" href="/floor-plans">See floor plans</a><a class="li-btn" href="/contact-us">Schedule a visit</a></div>
  </div>
</section>
<section class="li-plans">
  <div class="wrap li-in">
    <h2 class="li-title">Seven floor plans. Every one built<br> for how you actually live.</h2>
    <p class="li-copy">{:,} to {:,} square feet, two to three bedrooms. Custom cabinetry, Moen fixtures and GE appliances come standard, not as upgrades.</p>
  </div>
  <div class="li-plan-rows" aria-label="Floor plans">%s</div>
  <div class="wrap li-in">
    <div class="li-btns li-plans-more"><a class="li-btn solid" href="/floor-plans">See all floor plans</a></div>
  </div>
</section>
<section class="li-visit">
  <svg class="li-wave" viewBox="0 0 1440 360" preserveAspectRatio="none" aria-hidden="true"><path d="M0 250 C 260 120, 520 120, 760 210 S 1220 300, 1440 160 L1440 360 L0 360 Z" fill="#fff" fill-opacity=".07"/><path d="M0 110 C 300 30, 560 60, 820 140 S 1260 200, 1440 60 L1440 0 L0 0 Z" fill="#fff" fill-opacity=".05"/></svg>
  <div class="wrap li-visit-inner">
    <h2>Come see how it feels.</h2>
    <div class="li-btns center"><a class="li-btn light" href="/contact-us">Schedule a visit</a><a class="li-btn white" href="/homes-for-sale">See homes for sale</a></div>
  </div>
</section>
<section class="li-ready">
  <div class="wrap li-in">
    <h2 class="li-title">Homes ready now.</h2>
    <p class="li-copy">Some people want to choose every finish. Some people are ready to move. See the actual house instead of a rendering, and begin living here in weeks rather than months.</p>
    <div class="li-home-grid">%s</div>
    <div class="li-step">
      <h2>Step inside a real home.</h2>
      <p>Ask about availability and the estimated completion date.</p>
      <a class="li-btn solid" href="/contact-us">Schedule a visit</a>
    </div>
  </div>
</section>
<section class="li-lots" id="lots">
  <div class="wrap li-in">
    <h2 class="li-title">Pick your spot.</h2>
    <p class="li-copy">Some homesites back to open desert, some sit higher for the view, and others put you closer to the community center and trailheads. What you can build on each one varies.</p>
  </div>
  <div class="wrap li-in">%s
    <div class="li-walk"><div><h3>Walk the ground.</h3><p>The right location makes more sense in person.</p></div><div class="li-walk-btns"><a class="li-btn solid" href="/contact-us">Meet with an agent</a><a class="li-btn" href="/homes-for-sale">See all homes for sale</a></div></div>
  </div>
</section>
<section class="li-dc" id="design-center">
  <div class="wrap li-in">
    <h2 class="li-title">You are not buying the home.<br> You are building it.</h2>
    <p class="li-copy">Most builders hand you three packages and call it a choice. We hand you a room.</p>
    <div class="li-dc-feature">
      <button type="button" class="li-dc-img li-dc-video" data-yt="IjkJNOvhLtE" data-yt-loop aria-label="Watch with sound: Build it the way you always said you would">%s<span class="li-dc-loop" aria-hidden="true"></span><span class="li-dc-sound" aria-hidden="true"><svg viewBox="0 0 20 20"><path d="M3 8v4h3l4 3V5L6 8H3z"/><path d="M13 7.5a3.5 3.5 0 0 1 0 5M15 5a7 7 0 0 1 0 10"/></svg>Watch with sound</span></button>
      <div class="li-dc-text"><h3>Choices with real life in mind.</h3>
        <p>Where the light lands in the morning. Whether the hobby room is for pottery or a workbench. We are not here to upsell you, just to fit the house to how you live.</p></div>
    </div>
    %s
    <div class="li-btns"><a class="li-btn solid" href="/design">Explore the Design Center</a></div>
  </div>
</section>'''.format(sizes[0], sizes[-1]).replace("{{", "{").replace("}}", "}") % (
        img(FG("li-hero"), "SunRiver members visiting in a SunRiver Firelight living room", "fah-hero-img", "eager"),
        rows, "".join(listing_card(l) for l in ready), lotmap.svg(plans, listings),
        img(FG("li-bedroom"), "A finished bedroom in a SunRiver Firelight home"),
        '<div class="li-flips" data-anim="fade">%s</div>' % flips if SHOW_DC_FLIPS else ""))


def build_live_out():
    """Live Out page, built from the Figma "LIVE OUT" frame (OFFICIAL file, node 255:900). Copy from Adam's Live Out doc.
    Drive times marked as estimates in that doc still need verifying."""
    far = [("Zion National Park", "31 min", "/assets/img/lo-zion.webp"),
           ("Shakespeare Festival", "Cedar City, 35 min", "/assets/img/lo-shakespeare.webp"),
           ("Bryce Canyon", "about 2 hrs", "/assets/img/lo-bryce.webp")]
    cards = "".join('<div class="lo-card lo-photo">%s<div class="lo-photo-text"><strong>%s</strong><span>%s</span></div></div>' % (
        img(p, t), esc(t), d) for t, d, p in far)
    trails = [("Inside the community", "Trailheads within walking distance of most homesites, so a morning hike starts at your front door."),
              ("Ten minutes out", "Toquerville Falls. Confluence Park. The Virgin River. Quail Creek, where the water is warm by April."),
              ("Twenty minutes out", "Sand Hollow for boating and side-by-sides. Zion National Park, 31 minutes from your front door.")]
    trail_cols = "".join('<div class="lo-col"><h3>%s</h3><p>%s</p></div>' % (a, b) for a, b in trails)
    nearby = [("Groceries", [("Lin's Marketplace, Hurricane", "15 min"), ("Walmart Supercenter, Hurricane", "15 min"), ("Costco, Washington", "25 min")]),
              ("Healthcare", [("Intermountain Hurricane Valley Clinic", "15 min"), ("St. George Regional Hospital", "32 min"), ("Indie + Med", "15 min")]),
              ("Dining", [("River Rock Roasting Company, La Verkin", "4 min"), ("Pigs Ear American Bistro", "10 min"), ("The Hurricane restaurant strip", "15 min")]),
              ("Fun", [("Coral Cliffs Cinema", "15 min"), ("Rush Funplex Bowling", "15 min"), ("Sky Mountain Golf Course", "25 min")])]
    near_html = "".join('<div class="lo-near"><h3>%s</h3><ul>%s</ul></div>' % (
        c, "".join('<li><span>%s</span><strong>%s</strong></li>' % (esc(a), b) for a, b in items)) for c, items in nearby)
    add_with_firelight("/live-out", "Live Out", "Live Out at SunRiver Firelight: Zion 31 minutes away, 22 miles of trails, and everything you need close by.", "life-overlay", '''
<section class="fah-hero li-hero lo-hero keep-tall">
  %s
  <div class="wrap fah-hero-inner"><h1>Live Out</h1></div>
</section>
<section class="li-intro li-lead">
  <div class="wrap li-in">
    <h2><span class="li-u">Live Out</span> is everything past the front door.</h2>
    <p class="li-serif"><strong>Zion is 31 minutes away. That is the point.</strong> We built on the Zion side of Southern Utah so the parks, the trails, and the reservoirs are the daily backdrop, not the weekend plan. Three hundred days of sun, a few degrees cooler than St. George, and the trailheads start where the driveway ends. Everything below is within a half hour.</p>
    <div class="li-btns"><a class="li-btn solid" href="#map">See what is nearby</a><a class="li-btn" href="/contact-us">Schedule a visit</a></div>
  </div>
</section>
<section class="lo-map-sec" id="map">
  <div class="wrap li-in">%s</div>
</section>
<section class="li-plans lo-region">
  <div class="wrap li-in">
    <h2 class="li-title">The landscape is the daily backdrop,<br> not the weekend plan.</h2>
    <p class="li-copy">That is the reason to be on this side of Southern Utah. SunRiver Firelight sits on the Zion side, north of Hurricane, where red rock and open desert are part of every day instead of an occasional outing.</p>
    <div class="lo-photos">%s</div>
    <div class="lo-weather">
      <h3>The weather is the quiet reason<br> people move here.</h3>
      <div class="lo-stats">
        <div><strong>300</strong><span>Days of sunshine, give or take</span></div>
        <div><strong>500ft</strong><span>Higher than St. George, so summer runs a few degrees cooler</span></div>
        <div><strong>50s</strong><span>Winter afternoons</span></div>
      </div>
    </div>
  </div>
</section>
<section class="lo-visit">
  <svg class="lo-visit-wave" viewBox="0 0 1440 450" preserveAspectRatio="none" aria-hidden="true"><path d="M0 330 C 300 210, 620 230, 900 320 S 1260 400, 1440 300 L1440 450 L0 450 Z" fill="#fff" fill-opacity=".06"/><path d="M0 140 C 280 60, 560 90, 840 170 S 1250 230, 1440 110 L1440 0 L0 0 Z" fill="#fff" fill-opacity=".04"/></svg>
  <div class="wrap lo-visit-inner">
    <div class="lo-visit-text">
      <h2>Come see it<br> for yourself.</h2>
      <div class="li-btns"><a class="li-btn solid lo-btn-blue" href="/contact-us">Schedule a visit</a><a class="li-btn light" href="/discovery-villas">Stay a few nights</a></div>
    </div>
    <div class="lo-visit-couple">%s</div>
  </div>
</section>
<section class="li-ready lo-trails" id="trails">
  <div class="wrap li-in">
    <h2 class="li-title">The trails start where<br> the driveway ends.</h2>
    <div class="lo-cols">%s</div>
  </div>
  <div class="lo-trail-img">%s</div>
</section>
<section class="li-lots lo-nearby" id="nearby">
  <div class="wrap li-in">
    <h2 class="li-title">Live a little closer.</h2>
    <p class="li-copy">Groceries, healthcare and a good cup of coffee are a short drive from your front door.</p>
    <div class="lo-near-grid">%s</div>
  </div>
</section>''' % (img(FG("lo-hero"), "A SunRiver couple outdoors on a sunny Southern Utah day", "fah-hero-img", "eager"),
                 nearmap.section(), cards, img(FG("lo-couple"), "A SunRiver couple out on their bikes"), trail_cols,
                 img(FG("fl-trails"), "Trails and red rock mountains around SunRiver Firelight"), near_html))


# ================================================================== LIVE ON (patterned on the Figma "Live In" page, like Live Out)
def build_live_on(posts):
    """Live On page. Copy from Adam's Live On doc, in the brand language from the sales playbook: Members, the Clubhouse,
    future tense for anything not built. Clubs and the calendar schedule live in data/live_on.json (placeholders for now)."""
    import json
    from pathlib import Path
    d = json.loads((Path(__file__).resolve().parent.parent / "data" / "live_on.json").read_text())
    now = "".join('<li><span>%s</span><strong>%s</strong></li>' % (esc(c["name"]), esc(c["when"])) for c in d["running_now"])
    tiles = [("Pottery", "lon-pottery", "pottery"), ("Pilates", "lon-pilates", "pilates"), ("Paddleboard", "lon-paddle", "paddle"),
             ("Pickleball", "lon-pickleball", "pickleball"), ("Hiking", "lon-hiking", "hiking")]
    shot_html = "".join('<div class="lon-tile lon-t-%s">%s<span>%s</span></div>' % (
        k, img(FG(f), "SunRiver members, %s" % t.lower()), t) for t, f, k in tiles)
    cal = {"recurring": d["recurring"], "events": [e for e in d["events"] if e.get("date")]}
    cal_json = json.dumps(cal, separators=(",", ":")).replace("</", "<\\/")
    built = [("5 model homes", "lon-models", "Model homes at SunRiver Firelight"), ("22 miles of trails", "lon-trails", "SunRiver members riding the trails"),
             ("1st pickleball courts", "lon-courts", "SunRiver members at the first pickleball courts"), ("Sales Center", "lon-sales", "The SunRiver Firelight Sales Center")]
    tiles_b = ['<div class="lon-built-tile lon-b%d">%s<span>%s</span></div>' % (i + 1, img(FG(f), alt), t) for i, (t, f, alt) in enumerate(built)]
    built_html = '<div class="lon-built-row">%s</div><div class="lon-built-row">%s</div>' % ("".join(tiles_b[:2]), "".join(tiles_b[2:]))
    slides = [("The 4,000 sq ft pool", "lon-pool", "Rendering of the future 4,000 square foot pool at the Clubhouse"),
              ("Pickleball complex", "lon-complex", "Rendering of the future pickleball complex"),
              ("Clubhouse", "lon-clubhouse", "The Clubhouse under construction"),
              ("Additional phases", "/assets/img/lon-additional-phases.webp", "New homes going up in the next phases at SunRiver Firelight")]
    slide_html = "".join('<div class="lon-slide lon-s%d" role="group" aria-roledescription="slide" aria-label="%d of %d">%s<span>%s</span></div>' % (
        i + 1, i + 1, len(slides), img(f if f.startswith("/") else FG(f), alt), t) for i, (t, f, alt) in enumerate(slides))
    honest = '''
    <div class="lon-honest">
      <div class="lon-honest-img">%s</div>
      <div class="lon-honest-text">
        <h3>Here is the part nobody else will say out loud.</h3>
        <p>Buy now and you will live through some of the building: equipment noise, a few closed streets. That is the honest tradeoff.</p>
        <p>The other half: across twenty-five years and 2,500 homes, early buyers become the connectors. By the time the amenities open, they already have their people.</p>
        <p class="lon-kicker">Early is harder. It is also better.</p>
        <a class="li-btn solid" href="/contact-us">Walk the site with the developer</a>
      </div>
    </div>''' % simg("00a771c4786df837151167618e14dcacac89a759-2048x1506.webp", "Rendering of the SunRiver Firelight Clubhouse", 1200, sizes="(max-width: 860px) 100vw, 45vw") if SHOW_LON_HONEST else ""
    recent = sorted(posts, key=lambda p: p.get("publishDate") or "", reverse=True)[:3]
    posts_html = '<div class="lon-posts">%s</div>' % "".join(
        '<a class="lon-post" href="/bucketlistliving/%s"><span class="lon-post-img">%s</span><strong>%s</strong><time datetime="%s">%s</time></a>' % (
            p["slug"], simg(p["cover"], p["title"], 700, sizes="(max-width: 860px) 100vw, 320px") if p.get("cover") else "",
            esc(clean(p["title"])), esc((p.get("publishDate") or "")[:10]), nice_date(p.get("publishDate"))) for p in recent) if recent else ""
    add_with_firelight("/live-on", "Live On", "Live On at SunRiver Firelight: clubs and activities, the events calendar, what is coming and when, and Bucketlist Living.", "life-overlay", '''
<section class="fah-hero li-hero lon-hero keep-tall">
  %s
  <div class="wrap fah-hero-inner"><h1>Live On</h1></div>
</section>
<section class="li-intro li-lead">
  <div class="wrap li-in">
    <h2><span class="li-u">Live On</span> is everyone you have not met yet.</h2>
    <p class="li-serif"><strong>Nobody acts their age here.</strong> People move here for the hiking and end up running a club they never meant to join. That is not an accident. We build the calendar, the Clubhouse, and the trails so you keep running into the same people on purpose, until they are your people. Move, connect, grow. The home gets you here. This is why you stay.</p>
    <div class="li-btns"><a class="li-btn solid" href="#calendar">See the calendar</a><a class="li-btn" href="/contact-us">Schedule a visit</a></div>
  </div>
</section>
<section class="li-plans lon-clubs" id="clubs">
  <div class="wrap li-in">
    <h2 class="li-title">Real friendships do not<br> happen by accident.</h2>
    <p class="li-copy">They happen when people keep bumping into each other on purpose, which is what a good calendar is actually for.</p>
    <svg class="lon-defs" width="0" height="0" aria-hidden="true" focusable="false"><clipPath id="lon-paddle-clip" clipPathUnits="objectBoundingBox"><path d="M.04566 0H.43836A.04566 .10989 0 0 1 .48402 .10989V.52015H.95434A.04566 .10989 0 0 1 1 .63004V.89011A.04566 .10989 0 0 1 .95434 1H.04566A.04566 .10989 0 0 1 0 .89011V.10989A.04566 .10989 0 0 1 .04566 0Z"/></clipPath></svg>
    <div class="lon-mosaic">%s</div>
    <div class="lon-start">
      <h3>And what you<br> start yourself</h3>
      <p>Every club here began because a Member wanted it to exist and asked. There is no committee to petition. Tell a Steward what you want to run and they will help you find your people.</p>
    </div>
    <div class="lon-running">
      <div class="lon-running-list">
        <h3><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3.5" y="5" width="17" height="15.5" rx="2.5"/><path d="M3.5 10h17M8 3v4M16 3v4"/></svg>What&rsquo;s running now</h3>
        <ul>%s</ul>
      </div>
      <div class="lon-running-couple">%s</div>
    </div>
  </div>
</section>
<section class="li-ready lon-cal" id="calendar">
  <div class="wrap li-in">
    <h2 class="li-title">What is happening this month.</h2>
    <div class="lon-calendar" data-cal>
      <div class="lon-cal-bar">
        <div class="lon-cal-nav"><button type="button" data-cal-prev aria-label="Previous month"><svg viewBox="0 0 10 16" aria-hidden="true"><path d="M8 2L2 8l6 6"/></svg></button><h3 data-cal-title aria-live="polite"></h3><button type="button" data-cal-next aria-label="Next month"><svg viewBox="0 0 10 16" aria-hidden="true"><path d="M2 2l6 6-6 6"/></svg></button></div>
        <div class="lon-cal-tools">
          <div class="lon-cal-filter" role="group" aria-label="Show"><button type="button" data-f="all" aria-pressed="true">All</button><button type="button" data-f="Clubs" aria-pressed="false">Clubs</button><button type="button" data-f="Events" aria-pressed="false">Events</button><button type="button" data-f="Around town" aria-pressed="false">Around town</button></div>
          <button type="button" class="lon-cal-print" data-cal-print>Print this month</button>
        </div>
      </div>
      <div class="lon-cal-grid" data-cal-grid></div>
      <script type="application/json" class="lon-cal-data">%s</script>
    </div>
  </div>
</section>
<section class="li-visit">
  <svg class="li-wave" viewBox="0 0 1440 360" preserveAspectRatio="none" aria-hidden="true"><path d="M0 250 C 260 120, 520 120, 760 210 S 1220 300, 1440 160 L1440 360 L0 360 Z" fill="#fff" fill-opacity=".07"/><path d="M0 110 C 300 30, 560 60, 820 140 S 1260 200, 1440 60 L1440 0 L0 0 Z" fill="#fff" fill-opacity=".05"/></svg>
  <div class="wrap li-visit-inner">
    <h2>Come see what a Tuesday looks like.</h2>
    <div class="li-btns center"><a class="li-btn light" href="/contact-us">Schedule a visit</a><a class="li-btn white" href="/discovery-villas">Stay a few nights</a></div>
  </div>
</section>
<section class="li-lots lon-coming" id="coming">
  <div class="wrap li-in">
    <h2 class="li-title">What is built, what is under construction,<br> and when the rest arrives.</h2>
    <div class="lon-built">
      <h3 class="lon-sub">Built and open<br> today</h3>
      <div class="lon-built-grid">%s</div>
    </div>
    <div class="lon-uc">
      <h3 class="lon-sub">Under construction now</h3>
      <div class="lon-carousel" data-carousel aria-roledescription="carousel" aria-label="Under construction now">
        <div class="lon-car-track" data-car-track>%s</div>
        <div class="lon-car-nav"><button type="button" data-car-prev aria-label="Previous photo"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14.5 6l-6 6 6 6"/></svg></button><button type="button" data-car-next aria-label="Next photo"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9.5 6l6 6-6 6"/></svg></button></div>
      </div>
    </div>%s
  </div>
</section>
<section class="li-ready lon-blog" id="bucketlist">
  <div class="wrap li-in">
    <h2 class="li-title">Stories from the people<br> who live here.</h2>
    %s
    <div class="li-btns center lon-blog-more"><a class="li-btn blue" href="/bucketlistliving">Read Bucketlist Living</a></div>
  </div>
</section>''' % (img(FG("lon-hero"), "A SunRiver couple riding bikes on a red rock trail", "fah-hero-img", "eager"),
                 shot_html, now, img(FG("lon-couple"), "A SunRiver couple out on their bikes"), cal_json, built_html, slide_html, honest,
                 posts_html))


# ================================================================== SUNRIVER FIRELIGHT (the live sunriver.com page, rebuilt in the Live In style)
def build_firelight(plans):
    """SunRiver Firelight overview, from the live sunriver.com/sunriver-firelight page with the copy brought in line:
    Members, the Clubhouse, future tense for what is not built, drive times matching Live Out, no golf, and the
    dated items (reservations, summer/fall updates, the invented week of activities) dropped."""
    mix = [("Brand New Homes", "Choose your homesite, then design the home that goes on it."),
           ("Outdoor Living", "Red rock, open desert and 22 miles of trail run through and around the community."),
           ("Prime Location", "On the Zion side of Southern Utah, north of Hurricane, with St. George 24 minutes away."),
           ("Designed for You", "Hobby rooms, open kitchens and garages up to an extended three-car, with room for the gear you love."),
           ("Mild Seasons", "About 500 feet higher than St. George, so summers run a few degrees cooler, without the snow."),
           ("Community", "SunRiver is more than a place to live. It is a community of people who refuse to slow down.")]
    # 01 carousel (Figma "SunRiver Firelight" frame): one photo per item, title and line bottom left, arrows bottom right
    mix_pics = [(FG("fl-living"), "A SunRiver couple at home with their dog", "50% 40%"),
                (FG("lon-hero"), "SunRiver members riding bikes on a red rock trail", "50% 78%"),
                (FG("hfs-hero"), "Aerial view of SunRiver Firelight with Pine Valley Mountain behind it", "50% 50%"),
                (S("image-4002cc30c79b533f3eab3b908037c2757c646f0e-2000x1333-jpg", 1600), "The finished kitchen in the Astoria model home", "50% 50%"),
                (FG("fl-trails"), "Red rock mountains and desert trail near SunRiver Firelight", "50% 30%"),
                (FG("lon-pickleball"), "SunRiver members on the pickleball courts", "50% 35%")]
    mix_html = "".join('<div class="lon-slide fl-slide" role="group" aria-roledescription="slide" aria-label="%d of %d">%s<span class="fl-slide-text"><strong>%s</strong><em>%s</em></span></div>' % (
        i + 1, len(mix), img(src, alt, attrs='style="object-position:%s"' % pos), t, d)
        for i, ((t, d), (src, alt, pos)) in enumerate(zip(mix, mix_pics)))
    amen = [("The Clubhouse", "The hub for social, recreational and wellness life at SunRiver Firelight, with fitness rooms, event spaces and dedicated rooms for hobbies and clubs.", V("amenity-clubhouse.1s09xtqihpiiw.jpg")),
            ("The pool", "A 4,000 square foot pool for laps, sunning on the deck or a poolside evening with neighbors.", V("amenity-pool.3xoam7a_jzu33.jpg")),
            ("Pickleball", "Courts for players of every level, for daily play, friendly competition and the conversation after the game.", V("amenity-pickleball.2602yc92h05vt.jpg"))]
    amen_html = "".join('<div class="fl-amen-card"><div class="fl-amen-img">%s</div><h3>%s</h3><p>%s</p></div>' % (img(p, "%s at SunRiver Firelight" % t), t, d) for t, d, p in amen)
    clubs = [("Hiking", "Trails from the front door", V("club-hiking.3s1-w8hg6a1nh.jpg")),
             ("Pilates and yoga", "Workshops and classes", V("club-yoga.0jzome1ix55zy.jpg")),
             ("Pickleball", "Play, then stay and talk", V("club-pickleball.3iqae91xix18y.jpg"))]
    club_html = "".join('<div class="lo-card">%s<div class="lo-card-text"><strong>%s</strong><span>%s</span></div></div>' % (
        img(p, "SunRiver members, %s" % t.lower()), t, w) for t, w, p in clubs)
    rows = plan_belt(plans)
    add("/sunriver-firelight", "SunRiver Firelight | 55+ Homes in Toquerville, Utah near Zion",
        "SunRiver Firelight is SunRiver's newest 55+ community in Toquerville, Utah, 31 minutes from Zion. See floor plans, homes for sale and model homes.", "life-overlay", '''
<section class="fah-hero li-hero fl-hero no-wash dz-hero">
  %s
  <div class="wrap fah-hero-inner"><h1>SunRiver Firelight</h1><p class="fl-hero-sub">Toquerville, UT</p></div>
</section>
<section class="li-intro fl-intro">
  <div class="wrap li-in">
    <h2>Zion in your<br> backyard</h2>
    <p class="li-serif">SunRiver Firelight is the newest community from SunRiver: single-family homes in Toquerville, with Springdale and Zion National Park close enough for a morning trip. Live a little closer.</p>
    <div class="li-btns"><a class="li-btn solid" href="/contact-us">Talk with an agent</a><a class="li-btn" href="/floor-plans">Explore floor plans</a></div>
  </div>
</section>
<section class="li-plans fl-mix">
  <div class="wrap li-in">
    <h2 class="li-title">Everything you came to<br> Southern Utah for.</h2>
    <div class="lon-carousel fl-carousel" data-carousel aria-roledescription="carousel" aria-label="Just the right mix">
      <div class="lon-car-track" data-car-track>%s</div>
      <div class="lon-car-nav"><button type="button" data-car-prev aria-label="Previous photo"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14.5 6l-6 6 6 6"/></svg></button><button type="button" data-car-next aria-label="Next photo"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9.5 6l6 6-6 6"/></svg></button></div>
    </div>
    <div class="lo-weather">
      <h3>Live a little closer.</h3>
      <div class="lo-stats">
        <div><strong>31 min</strong><span>To Zion National Park</span></div>
        <div><strong>24 min</strong><span>To St. George</span></div>
        <div><strong>35 min</strong><span>To Cedar City and the Utah Shakespeare Festival</span></div>
      </div>
      <p class="li-copy">Toquerville Parkway, the new bypass now under construction, will run right past SunRiver Firelight with direct access to I-15 and Zion National Park.</p>
    </div>
  </div>
</section>
<section class="li-visit">
  <svg class="li-wave" viewBox="0 0 1440 360" preserveAspectRatio="none" aria-hidden="true"><path d="M0 250 C 260 120, 520 120, 760 210 S 1220 300, 1440 160 L1440 360 L0 360 Z" fill="#fff" fill-opacity=".07"/><path d="M0 110 C 300 30, 560 60, 820 140 S 1260 200, 1440 60 L1440 0 L0 0 Z" fill="#fff" fill-opacity=".05"/></svg>
  <div class="wrap li-visit-inner">
    <h2>Come see it for yourself.</h2>
    <div class="li-btns center"><a class="li-btn light" href="/contact-us">Schedule a visit</a><a class="li-btn white" href="/discovery-villas">Stay a few nights</a></div>
  </div>
</section>
<section class="li-ready fl-amen" id="clubhouse">
  <div class="wrap li-in">
    <h2 class="li-title">The future heart of<br> SunRiver Firelight.</h2>
    <p class="li-copy">Phase 1 of the Clubhouse is under construction now. When it opens, this is where SunRiver members will work out, gather, take a class and start the next club.</p>
    <div class="fl-amen-grid">%s</div>
    <div class="li-btns"><a class="li-btn solid" href="/live-on#coming">See what is coming and when</a><a class="li-btn" href="/amenities-video">Watch the flythrough</a></div>
  </div>
</section>
<section class="li-plans fl-clubs">
  <div class="wrap li-in">
    <h2 class="li-title">So much time.<br> So much to do.</h2>
    <p class="li-copy">Clubs are already meeting at SunRiver Firelight, from the Breakfast Social to Pilates workshops and drop-in games, and every new club starts because a Member asks for it.</p>
    <div class="lo-cards lon-shots">%s</div>
    <div class="li-btns"><a class="li-btn solid" href="/live-on#calendar">See this month&rsquo;s calendar</a><a class="li-btn" href="/live-on">Explore Live On</a></div>
  </div>
</section>
<section class="li-ready fl-homes">
  <div class="wrap li-in">
    <h2 class="li-title">Seven floor plans.<br> Your choice of homesite.</h2>
    <p class="li-copy">Pick the plan, pick the lot, then finish it your way at the Design Center. Looking for something sooner? Move-in ready homes are available now.</p>
  </div>
  <div class="li-plan-rows" aria-label="Floor plans">%s</div>
  <div class="wrap li-in">
    <div class="li-btns li-plans-more"><a class="li-btn solid" href="/floor-plans">See all floor plans</a><a class="li-btn" href="/live-in#lots">Pick your homesite</a><a class="li-btn" href="/homes-for-sale">Homes for sale</a></div>
  </div>
</section>''' % (img(FG("fl-hero"), "SunRiver Firelight members hiking among red rock and sage near Toquerville", "fah-hero-img", "eager"),
                   mix_html, amen_html, club_html, rows))

    # Ad landing page (Microsoft Ads send people to /firelight-bing). Clark, Nov 30 2026: the same idea as the Meta
    # page, in this page's look. No site menu or footer, "Get Pricing & Floor Plans" on the first screen and again at
    # the bottom, and three of the sections above between them (what the community is, the Clubhouse, the floor
    # plans). The floor plan cards are for looking, not links, so the only thing to do is ask for pricing. It feeds
    # its own HubSpot form ("firelight-bing") and stays out of search (seo.NOINDEX).
    lp_sub = "A SunRiver agent will send current availability and pricing within one business day."

    def price_form(uid):
        return '''<form class="chat-form light lpb-form" %s novalidate aria-label="Get pricing and floor plans">
        <div class="row">
          <div><label for="%s-first">First name</label><input id="%s-first" name="firstname" type="text" autocomplete="given-name" required></div>
          <div><label for="%s-last">Last name</label><input id="%s-last" name="lastname" type="text" autocomplete="family-name" required></div>
        </div>
        <div><label for="%s-email">Email</label><input id="%s-email" name="email" type="email" autocomplete="email" required></div>
        <div><label for="%s-phone">Mobile phone</label><input id="%s-phone" name="mobilephone" type="tel" autocomplete="tel" required></div>
        %s
        <p class="consent">By clicking "Send me pricing", I authorize SunRiver to contact me about this request via the contact information I provide. I understand calls or texts may use automated technology. I can opt out at any time on the SunRiver website or by unsubscribing. This consent is not required to complete my request.</p>
        <button class="btn" type="submit">Send me pricing</button>
        <p class="form-note" role="status" hidden style="color:var(--sunriver-blue)"></p>
      </form>''' % ((hs_attrs("firelight-bing"),) + (uid,) * 8 + (HONEYPOT,))
    look = re.sub(r'<a class="po-card"((?: tabindex="-1" aria-hidden="true")?) href="[^"]*">', r'<div class="po-card"\1>', rows).replace("</a>", "</div>")
    add("/firelight-bing", "SunRiver Firelight in Toquerville: Premier 55+ Living", "Welcome to SunRiver Firelight in Toquerville, Utah. Explore a vibrant 55+ community with stunning homes and an active lifestyle near Zion National Park.", "life", '''
<section class="lpv-hero">
  <div class="wrap lpv-hero-grid">
    <div class="lpv-pitch">
      <p class="dvn-eyebrow">SunRiver Firelight</p>
      <h1>SunRiver's <span>newest</span> community puts Zion in your backyard.</h1>
      <div class="lpv-photo">
        %s
        <div class="lpv-offer"><p class="dvn-nights">31 min</p><p class="lpb-to">to Zion National Park</p></div>
      </div>
      <p class="lpv-blurb">SunRiver Firelight is the newest community from SunRiver: single-family homes in Toquerville, with Springdale and Zion National Park close enough for a morning trip. Live a little closer.</p>
      <p class="dvn-call">Rather talk it through? Call <a href="%s">%s</a></p>
    </div>
    <div class="lpv-card" id="pricing">
      <h2>Get Pricing &amp; Floor Plans</h2>
      <p class="lpv-card-sub">%s</p>
      %s
    </div>
  </div>
</section>
<section class="li-plans fl-mix">
  <div class="wrap li-in">
    <h2 class="li-title">Everything you came to<br> Southern Utah for.</h2>
    <div class="lon-carousel fl-carousel" data-carousel aria-roledescription="carousel" aria-label="Just the right mix">
      <div class="lon-car-track" data-car-track>%s</div>
      <div class="lon-car-nav"><button type="button" data-car-prev aria-label="Previous photo"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14.5 6l-6 6 6 6"/></svg></button><button type="button" data-car-next aria-label="Next photo"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9.5 6l6 6-6 6"/></svg></button></div>
    </div>
    <div class="lo-weather">
      <h3>Live a little closer.</h3>
      <div class="lo-stats">
        <div><strong>31 min</strong><span>To Zion National Park</span></div>
        <div><strong>24 min</strong><span>To St. George</span></div>
        <div><strong>35 min</strong><span>To Cedar City and the Utah Shakespeare Festival</span></div>
      </div>
      <p class="li-copy">Toquerville Parkway, the new bypass now under construction, will run right past SunRiver Firelight with direct access to I-15 and Zion National Park.</p>
    </div>
  </div>
</section>
<section class="li-ready fl-amen" id="clubhouse">
  <div class="wrap li-in">
    <h2 class="li-title">The future heart of<br> SunRiver Firelight.</h2>
    <p class="li-copy">Phase 1 of the Clubhouse is under construction now. When it opens, this is where SunRiver members will work out, gather, take a class and start the next club.</p>
    <div class="fl-amen-grid">%s</div>
    <div class="li-btns"><a class="li-btn solid" href="#pricing">Send me pricing</a></div>
  </div>
</section>
<section class="li-plans fl-homes lpb-plans">
  <div class="wrap li-in">
    <h2 class="li-title">Seven floor plans.<br> Your choice of homesite.</h2>
    <p class="li-copy">Pick the plan, pick the lot, then finish it your way at the Design Center.</p>
  </div>
  <div class="li-plan-rows" aria-label="Floor plans">%s</div>
  <div class="wrap li-in">
    <div class="li-btns li-plans-more"><a class="li-btn solid" href="#pricing">Get pricing and floor plans</a></div>
  </div>
</section>
<section class="dvn-book" id="book">
  <div class="dvn-book-bg" aria-hidden="true">%s</div>
  <div class="wrap dvn-book-grid">
    <div class="dvn-summary">
      <p class="dvn-eyebrow">SunRiver Firelight</p>
      <h2>Get pricing<br> and <span>floor plans.</span></h2>
      <p>%s</p>
      <ul class="dvn-list">
        <li>Seven floor plans and your choice of homesite</li>
        <li>Phase 1 of the Clubhouse will be completed in spring 2027</li>
        <li>Zion National Park 31 minutes away</li>
      </ul>
      <p class="dvn-call">Rather talk it through? Call <a href="%s">%s</a></p>
    </div>
    %s
  </div>
</section>''' % (img(FG("fl-hero"), "SunRiver Firelight members hiking among red rock and sage near Toquerville", loading="eager", sizes="(max-width: 860px) 100vw, 58vw", priority=True),
                 PHONE_TEL, PHONE, lp_sub, price_form("lpb"), mix_html, amen_html, look,
                 img(FG("fl-trails"), "", sizes="100vw"), lp_sub, PHONE_TEL, PHONE, price_form("lpbb")),
        body_class="overlay-page lpv-page lpb-page", chrome=lp_chrome("Send me pricing", "#pricing"))


# A card on each Live In / Out / On page pointing to the SunRiver Firelight overview
FL_PROMO = {
    "/live-in": ("Every home here is part of something bigger.",
                 "The plans, the lots and the Design Center all belong to SunRiver Firelight, SunRiver's newest 55+ community in Toquerville, with the Clubhouse on the way and Zion 31 minutes from your front door.",
                 V("homesites-aerial.0o-k9ic3-z5oy.jpg"), "Aerial view of homesites at SunRiver Firelight"),
    "/live-out": ("Home Base for all of it",
                  "SunRiver Firelight sits on the Zion side of Southern Utah, in Toquerville. See the whole community: the homes, the Clubhouse, and why we built here.",
                  FG("lo-promo"), "SunRiver members out for a bike ride near SunRiver Firelight"),
    "/live-on": ("Where all of this happens.",
                 "The clubs, the calendar and the future Clubhouse are all part of SunRiver Firelight, SunRiver's newest 55+ community in Toquerville. See the whole picture.",
                 FG("lon-promo"), "SunRiver members riding bikes on a tree-lined trail"),
}


def add_with_firelight(path, title, description, active, body, body_class=""):
    h, t, src, alt = FL_PROMO[path]
    promo = """
<section class="fl-promo-wrap">
  <div class="wrap li-in">
    <a class="fl-promo" href="/sunriver-firelight" aria-label="Explore SunRiver Firelight: %s">
      <span class="fl-promo-img">%s</span>
      <span class="fl-promo-text">
        <span class="li-eyebrow">SunRiver Firelight</span>
        <span class="fl-promo-h">%s</span>
        <span class="fl-promo-p">%s</span>
        <span class="fl-promo-go" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M5 12h13M13 6l6 6-6 6"/></svg></span>
      </span>
    </a>
  </div>
</section>""" % (esc(h), img(src, alt), h, t)
    add(path, title, description, active, body + promo, body_class)


# ================================================================== DESIGN CENTER (patterned on tripointehomes.com/design-studio, in SunRiver style)
def build_design():
    """The Design Center page, linked from Live In 04. Layout follows Tri Pointe's Design Studio page: photo hero,
    a centered intro, a step-by-step timeline that fills in as you scroll, a dark band, finish categories with tabs,
    what comes standard, questions, and a closing photo band. Copy stays with facts already on the site."""
    K = lambda ref, w=1600: S(ref, w)
    kitchen = "image-4002cc30c79b533f3eab3b908037c2757c646f0e-2000x1333-jpg"
    living = "image-312860ee44f51f22356dcb88f7516b1e9c385b8b-2000x1335-jpg"
    dining = "image-6a1e318870d5ce3c3d850bca703c8a60ca608e64-1334x2000-jpg"
    bedroom = "image-50a51a4be0e76165502af30a2ded5523cc7bee18-2000x1334-jpg"
    exterior = "image-e4478eff78151d8dd145c3ac5fe16468329ce8ff-2000x1334-jpg"
    samples = "/assets/img/design-center-samples.webp"
    steps = [("Choose your plan and homesite", "Start with the footprint and the place you want to call home. Once your plan and lot are set, your Design Center journey begins.", None),
             ("Come prepared", "Bring photos of rooms you love, measurements of the furniture you are keeping, and a sense of how you actually live. Where the light lands in the morning. Whether the hobby room is for pottery or a workbench, because those need different outlets.", None),
             ("Sit down with a designer", "At the Design Center, a SunRiver designer sits beside you with full-size samples of cabinetry, countertops, flooring, tile, fixtures, lighting and paint.", None),
             ("Narrow it down", "See real combinations side by side, compare, and make confident choices about the rooms you will use every day.", None),
             ("Know what it costs", "Leave knowing what your home will look like and what each selection costs. No guesswork, no surprises at closing.", samples)]
    tl = []
    for i, (t, d, pic) in enumerate(steps, 1):
        if pic:
            tl.append('<li class="dz-step dz-step-card"><div class="dz-card">%s<div class="dz-card-text"><span class="dz-num">%d</span><h3>%s</h3><p>%s</p></div></div></li>' % (
                img(pic, "A SunRiver designer showing full-size countertop samples at the Design Center"), i, t, d))
        else:
            tl.append('<li class="dz-step%s"><span class="dz-num">%d</span><div class="dz-step-text"><h3>%s</h3><p>%s</p></div></li>' % (" is-left" if i % 2 == 0 else "", i, t, d))
    cats = [("Cabinetry", "Door styles, finishes and hardware for the kitchen, baths and the hobby room.", K(kitchen), "The kitchen in the Astoria model home"),
            ("Countertops", "Full-size slabs and samples, so you see the real pattern and not a two-inch chip.", FG("nav-kitchen"), "A couple cooking together in a SunRiver Firelight kitchen"),
            ("Flooring", "Wood-look, carpet and tile, chosen room by room for how each space gets used.", K(living), "The living room in the Astoria model home"),
            ("Tile and fixtures", "Backsplashes, shower tile and the fixtures that go with them.", samples, "Full-size samples at the SunRiver Design Center"),
            ("Lighting", "Pendants, chandeliers and the fixtures that set the mood of a room.", K(dining, 1200), "The dining room in the Astoria model home"),
            ("Paint", "Wall colors and trim that tie every room together.", K(bedroom), "A bedroom in the Astoria model home")]
    tabs = "".join('<button type="button" role="tab" aria-selected="%s" data-i="%d">%s</button>' % ("true" if i == 0 else "false", i, t) for i, (t, _, _, _) in enumerate(cats))
    panes = "".join('<figure class="dz-pane%s dz-pane-%d" data-i="%d">%s<figcaption><strong>%s</strong>%s</figcaption></figure>' % (
        " is-on" if i == 0 else "", i, i, img(src, alt), t, d) for i, (t, d, src, alt) in enumerate(cats))
    standard = ["Custom-crafted cabinetry", "Solid-surface countertops", "Moen fixtures", "GE appliances", "Structured wiring",
                "Hybrid gas and electric heating and cooling", "Low-E windows", "Concrete roof tile"]
    std = "".join("<li>%s</li>" % x for x in standard)
    qa = [("What comes standard in my home?", "Every plan includes custom-crafted cabinetry, solid-surface countertops, Moen fixtures, GE appliances, structured wiring, hybrid gas and electric heating and cooling, low-E windows and concrete roof tile. Standard, not upgrades."),
          ("When does the design process start?", "Once you have chosen your floor plan and homesite. Your agent will help you set up time at the Design Center."),
          ("Can I prepare ahead of time?", "Yes, and it helps. Bring photos of rooms you love, measurements of furniture you are keeping, and notes on how you use each space."),
          ("Will someone try to upsell me?", "No. The point of the appointment is not to upsell you. It is to make the house match the way you live."),
          ("How much do options cost?", "It depends on the plan and the selections you make. You leave knowing what each selection costs, before anything is final."),
          ("Can I see finished homes first?", "Yes. Five of the seven floor plans are open as model homes, and move-in ready homes are available to walk through. Come see for yourself!")]
    faq_html = "".join('<details class="faq dz-faq"><summary>%s</summary><div class="answer"><p>%s</p></div></details>' % x for x in qa)
    add("/design", "The Design Center", "The SunRiver Design Center: choose finishes with a designer beside you, see full-size samples, and leave knowing what each selection costs.", "life-overlay", """
<section class="fah-hero li-hero dz-hero no-wash">
  %s
  <div class="wrap fah-hero-inner"><h1>The Design Center</h1></div>
</section>
<section class="dz-intro">
  <div class="wrap">
    <h2>Where your home<br> becomes yours.</h2>
    <p>You are not buying the home. You are building it. Most builders hand you three packages and call it a choice. We hand you a room, full-size samples, and a designer who wants to know how you actually live. This is where the floor plan you picked turns into the home you will come back to every day.</p>
  </div>
</section>
<section class="dz-process" id="process">
  <div class="wrap">
    <h2 class="dz-h2">Five steps from floor plan<br> to finished home.</h2>
    <ol class="dz-timeline" data-timeline><li class="dz-line" aria-hidden="true"><span class="dz-line-fill"></span></li>%s</ol>
  </div>
</section>
<section class="dz-band">
  <div class="wrap">
    <h2>Clarity, not a sales pitch.</h2>
    <p>Feeling clear and confident matters more than any single finish. Your designer will show you what comes standard, what each option adds, and how every choice fits your life and your budget. The point of the appointment is not to upsell you. It is to make the house match the way you live.</p>
  </div>
</section>
<div class="dz-wide">%s</div>
<section class="dz-style">
  <div class="wrap">
    <h2 class="dz-h2 light">Every finish, full size.</h2>
    <p class="dz-sub">Browse the categories you will choose from at the Design Center, then come in and see them in person.</p>
    <div class="dz-tabs" role="tablist" aria-label="Finish categories">%s</div>
    <div class="dz-panes" data-dz-panes>%s</div>
  </div>
</section>
<section class="dz-standard">
  <div class="wrap dz-split">
    <div class="dz-split-text">
      <h2 class="dz-h2 left">The good stuff<br> comes included.</h2>
      <p>Every SunRiver Firelight plan starts with a list most builders call upgrades. Your Design Center appointment builds from there.</p>
      <ul class="dz-std">%s</ul>
      <a class="text-link" href="/floor-plans">See the floor plans<svg viewBox="0 0 30 14" aria-hidden="true"><path d="M0 7h28M22 1l6 6-6 6"/></svg></a>
    </div>
    <div class="dz-split-img">%s</div>
  </div>
</section>
<section class="dz-faqs">
  <div class="wrap">
    <h2 class="dz-h2">Your questions, answered.</h2>
    <div class="dz-faq-list">%s</div>
  </div>
</section>
<section class="dz-cta">
  %s
  <div class="wrap dz-cta-inner">
    <h2>Your home is waiting.</h2>
    <div class="li-btns center"><a class="li-btn white" href="/contact-us">Schedule a visit</a><a class="li-btn light" href="/homes-for-sale">See homes for sale</a></div>
  </div>
</section>
<section class="dz-note"><div class="wrap"><p>Availability and selections vary by floor plan and construction stage. Your designer will guide you to the options that fit.</p></div></section>""" % (
        img(K(kitchen, 2400), "The kitchen in the Astoria model home at SunRiver Firelight", "fah-hero-img", "eager"),
        "".join(tl), img(K(living, 2400), "The living room in the Astoria model home"), tabs, panes, std,
        img(K(bedroom), "A bedroom in the Astoria model home"), faq_html,
        img(K(exterior, 2400), "The Astoria model home at SunRiver Firelight", "dz-cta-img")))


# ================================================================== DISCOVERY VILLAS V2 (draft beside the current page)
def build_dv_v2():
    """Discovery Villas v2, in the Live In / Out / On style. Copy adapted from the Discovery Home print flier
    (Google Doc "Discovery Villas"): residents became Members, Zion is 31 minutes, and the flier-only bits
    (panel layout, the seasonal shuttle placeholder) are dropped. Lives at /discovery-villas-v2 until approved."""
    K = lambda ref, w=1600: S(ref, w)
    kitchen = "image-4002cc30c79b533f3eab3b908037c2757c646f0e-2000x1333-jpg"
    exterior = "image-e4478eff78151d8dd145c3ac5fe16468329ce8ff-2000x1334-jpg"
    days = [
        ("The night you arrive", "Check in at three", None,
         "The grocery store is five minutes down in La Verkin, so stock the kitchen like it is yours. Eat on the patio. Watch the light come off the cliffs.", []),
        ("Day one", "The house", FG("dv-living"),
         "Coffee on the patio, and the sunrise you would be waking up to in your next chapter.",
         [("10:00", "Walk the model homes. All of them. Open the closets, run the faucets, stand in the garage and think about where the kayaks go."),
          ("12:00", "The Design Center, where a house stops being a floor plan. Flooring, cabinets, and the hobby room you did not know you wanted."),
          ("1:30", "Lunch at River Rock Roasting in La Verkin, just downhill, out on the deck above the Virgin River gorge."),
          ("Afternoon", "Quail Creek, or doing nothing at all. Your call.")]),
        ("Day two", "Life", FG("lon-hero"),
         "A day for the rest of it.",
         [("8:00", "Zion. Thirty-one minutes to the Springdale entrance. In shuttle season, park in Springdale and ride in."),
          ("Midday", "Springdale. Galleries, the bookstore, lunch at Oscar's Café."),
          ("4:00", "Back before the heat breaks. The drive home is the good part."),
          ("6:00", "Find a SunRiver Firelight event, or set up dinner with a few of our Members.")]),
        ("The morning you go", "Check out at eleven", None,
         "Leave the opener on the counter. Go write your next chapter.", []),
    ]
    day_html = []
    for i, (when, what, pic, lead, items) in enumerate(days):
        sched = "".join('<li><span>%s</span><p>%s</p></li>' % (t, esc(d)) for t, d in items)
        day_html.append('<li class="dv2-day%s"><span class="dv2-dot" aria-hidden="true">%d</span><div class="dv2-day-card">%s<div class="dv2-day-text"><p class="li-eyebrow">%s</p><h3>%s</h3><p class="dv2-lead">%s</p>%s</div></div></li>' % (
            " has-pic" if pic else "", i + 1,
            '<div class="dv2-day-img">%s</div>' % img(pic, "A day at SunRiver Firelight: %s" % what.lower()) if pic else "",
            when, what, esc(lead), '<ul class="dv2-sched">%s</ul>' % sched if sched else ""))
    qa = [("What does the stay cost?", "$399 for the stay. Three nights and two days in a furnished SunRiver Firelight home."),
          ("When is check-in and checkout?", "Check in at 3:00 p.m. Checkout is 11:00 a.m. on the morning you go."),
          ("Is it a model home?", "No. It is a real SunRiver Firelight home on a real street, fully furnished. No rope across the hallway."),
          ("Do I have to follow a schedule?", "No. The days are yours. Tour the model homes and the Design Center whenever it suits you, or spend the whole afternoon on the patio."),
          ("Can I meet the people who live here?", "Yes. Ask us about SunRiver Firelight events during your stay, or we can set up dinner with a few of our Members."),
          ("How do I book?", "Request your dates online or call us at %s. We will confirm your stay and answer any questions." % PHONE)]
    faq_html = "".join('<details class="faq dz-faq"><summary>%s</summary><div class="answer"><p>%s</p></div></details>' % (q, esc(a)) for q, a in qa)
    add("/discovery-villas-v2", "Discovery Villas", "Test drive your next chapter: three nights in a furnished SunRiver Firelight home, with Zion 31 minutes away, for $399.", "visit", """
<section class="fah-hero li-hero dv2-hero">
  %s
  <div class="wrap fah-hero-inner"><h1>Discovery Villas</h1></div>
</section>
<section class="li-intro li-lead dv2-intro">
  <div class="wrap li-in dv2-intro-grid">
   <div class="dv2-intro-text">
    <p class="li-eyebrow">Three nights at SunRiver Firelight</p>
    <h2>Test drive your<br> next chapter.</h2>
    <p class="li-serif"><strong><mark>Somebody decided this was the slowing-down part.</mark> They did not ask you.</strong> Retirement is supposed to mean quiet mornings and an empty calendar. Then you see who is out on the trail early on a Tuesday. We built a place for people who are not finished, and we want you to test drive it.</p>
    <div class="li-btns"><a class="li-btn solid" href="/discovery-villas?book=1">Request your stay</a><a class="li-btn" href="%s">Call %s</a></div>
   </div>
   <div class="dv2-collage">
     <div class="dv2-col-main">%s</div>
     <div class="dv2-col-small">%s</div>
     <div class="dv2-badge"><strong>$399</strong><span>for the stay</span></div>
     <ul class="dv2-chips"><li>Fully furnished</li><li>A real street</li><li>Zion in 31 min</li></ul>
   </div>
  </div>
</section>
<section class="li-plans dv2-stay" id="stay">
  <div class="wrap li-in">
    <p class="li-eyebrow">01 / The stay</p>
    <h2 class="li-title">Not a model with a rope<br> across the hallway.</h2>
    <div class="dv2-split">
      <div class="dv2-split-img">%s</div>
      <div class="dv2-card">
        <p class="dv2-price"><strong>$399</strong><span>for the stay</span></p>
        <ul class="dv2-facts">
          <li><strong>Three nights, two days</strong>A real SunRiver Firelight home on a real street, fully furnished.</li>
          <li><strong>Your own front door</strong>With Zion in the backyard and the trails a short walk away.</li>
          <li><strong>Check in 3:00 p.m.</strong>Checkout 11:00 a.m. on the morning you go.</li>
          <li><strong>No one scheduling your days</strong>Tour the model homes and the Design Center on your own time.</li>
        </ul>
        <div class="li-btns"><a class="li-btn solid" href="/discovery-villas?book=1">Request your stay</a></div>
      </div>
    </div>
    <div class="lo-weather dv2-near">
      <h3>Everything close by.</h3>
      <div class="lo-stats dv2-stats">
        <div><strong>5 min</strong><span>To groceries in La Verkin</span></div>
        <div><strong>13 min</strong><span>To urgent care</span></div>
        <div><strong>24 min</strong><span>To St. George</span></div>
        <div><strong>31 min</strong><span>To Zion National Park</span></div>
      </div>
    </div>
  </div>
</section>
<section class="li-visit">
  <svg class="li-wave" viewBox="0 0 1440 360" preserveAspectRatio="none" aria-hidden="true"><path d="M0 250 C 260 120, 520 120, 760 210 S 1220 300, 1440 160 L1440 360 L0 360 Z" fill="#fff" fill-opacity=".07"/><path d="M0 110 C 300 30, 560 60, 820 140 S 1260 200, 1440 60 L1440 0 L0 0 Z" fill="#fff" fill-opacity=".05"/></svg>
  <div class="wrap li-visit-inner">
    <h2>Two days. Nobody scheduling them.</h2>
    <div class="li-btns center"><a class="li-btn light" href="/discovery-villas?book=1">Request your stay</a><a class="li-btn white" href="%s">Call %s</a></div>
  </div>
</section>
<section class="li-ready dv2-days" id="itinerary">
  <div class="wrap li-in">
    <p class="li-eyebrow">02 / Your stay, day by day</p>
    <h2 class="li-title">Here is what those two days<br> might look like.</h2>
    <p class="li-copy">A suggestion, not a schedule. The patio is also a legitimate plan.</p>
    <ol class="dv2-timeline">%s</ol>
  </div>
</section>
<section class="li-plans dv2-explore">
  <div class="wrap li-in">
    <p class="li-eyebrow">03 / While you are here</p>
    <h2 class="li-title">See the homes.<br> Then see the rest of it.</h2>
    <div class="dv2-cards">
      <a class="dv2-link" href="/floor-plans"><span class="dv2-link-img">%s</span><strong>The model homes</strong><span>Five of the seven floor plans are open to walk through.</span></a>
      <a class="dv2-link" href="/design"><span class="dv2-link-img">%s</span><strong>The Design Center</strong><span>Full-size samples and a designer who wants to know how you live.</span></a>
      <a class="dv2-link" href="/live-out"><span class="dv2-link-img">%s</span><strong>Zion and beyond</strong><span>Trails, reservoirs and Springdale, all within a short drive.</span></a>
    </div>
  </div>
</section>
<section class="dz-faqs">
  <div class="wrap">
    <h2 class="dz-h2">Your questions, answered.</h2>
    <div class="dz-faq-list">%s</div>
  </div>
</section>
<section class="dz-cta">
  %s
  <div class="wrap dz-cta-inner">
    <h2>Go write your next chapter.</h2>
    <div class="li-btns center"><a class="li-btn white" href="/discovery-villas?book=1">Request your stay</a><a class="li-btn light" href="%s">Call %s</a></div>
  </div>
</section>""" % (
        img(FG("dv-living"), "Inside a furnished Discovery Villa at SunRiver Firelight", "fah-hero-img", "eager"),
        PHONE_TEL, PHONE,
        img(FG("lon-hero"), "SunRiver Members out on a red rock trail on a weekday morning", attrs='style="object-position:50% 70%"'),
        img(FG("fl-living"), "A SunRiver couple at home with their dog", attrs='style="object-position:50% 40%"'),
        img(FG("dv-firepit"), "SunRiver Members around the fire pit at the Discovery Villas"),
        PHONE_TEL, PHONE, "".join(day_html),
        img(K(exterior), "The Astoria model home at SunRiver Firelight"),
        img(K(kitchen), "The kitchen in the Astoria model home"),
        img("/assets/img/lo-zion.webp", "Red rock cliffs in Zion National Park"),
        faq_html,
        img(FG("fl-hero"), "SunRiver Firelight members hiking among red rock and sage near Toquerville", "dz-cta-img"),
        PHONE_TEL, PHONE))
