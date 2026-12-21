"""Files for AI assistants, built from the same data as the pages so they can never disagree with the site.

  - /llms.txt: a plain-text guide to the site (what it is, the homes available now with prices, the main pages)
  - /homes.json: the homes for sale and the floor plans as data
  - /.well-known/openapi.json: a description of /homes.json, so an agent can find and read it

Nothing here is written by hand: page lines are each page's own title and search description, and homes and
floor plans come from the listings and plans the pages are built from. Hidden pages (seo.NOINDEX) are left out.
Sold homes are left out, so an assistant never quotes a price for a home nobody can buy.
"""
import html
import json
import re

from . import lib, seo

GROUPS = [
    ("Community", ["/", "/sunriver-firelight", "/why-sunriver", "/live-in", "/live-out", "/live-on", "/amenities-video",
                   "/southern-utah", "/faq"]),
    ("Buying a home", ["/find-a-home", "/homes-for-sale", "/floor-plans", "/incentives", "/founders-club", "/mortgage",
                       "/design", "/energy", "/discovery-villas", "/contact-us"]),
    ("About SunRiver", ["/about", "/history", "/previous-communities", "/realtor-benefits"]),
]
OPTIONAL = ["/bucketlistliving", "/privacy-policy"]


def _meta(doc):
    t = re.search(r"<title>(.*?)</title>", doc, re.S)
    d = re.search(r'<meta name="description" content="(.*?)"', doc, re.S)
    title = html.unescape(t.group(1)).strip() if t else ""
    title = re.sub(r"\s*\|\s*%s$" % re.escape(lib.SITE_NAME), "", title) or lib.SITE_NAME
    return title, (html.unescape(d.group(1)).strip() if d else "")


def _url(path):
    return seo.SITE_URL + ("/" if path == "/" else path)


def _available(listings):
    return [l for l in listings if l.get("status") != "Sold"]


def _price(l):
    return None if (l.get("askForPricing") or not l.get("price")) else int(l["price"])


def _home_line(l):
    name = ("Homesite %d, %s floor plan" % (l["lot"], l["title"])) if l.get("lot") else l["title"]
    street = re.sub(r"^Home \d+, ", "", l.get("address") or "")
    facts = ["$%s" % format(_price(l), ",") if _price(l) else "Ask for pricing"]
    if l.get("squareFootage"):
        facts.append("%s sq ft" % format(int(l["squareFootage"]), ","))
    for key, word in (("beds", "bed"), ("baths", "bath")):
        if l.get(key):
            facts.append("%s %s" % (("%g" % l[key]), word))
    if l.get("garageSpaces"):
        facts.append("%d car garage" % l["garageSpaces"])
    return "- [%s%s](%s): %s. %s. %s." % (name, ", " + street if street else "", _url("/homes-for-sale/" + l["slug"]),
                                          ", ".join(facts), l.get("status") or "", l.get("community") or "")


def llms_txt(pages, plans, listings):
    public = {p: doc for p, doc in pages.items() if p not in seo.NOINDEX and p != "/404"}
    a = seo.ADDRESS
    out = ["# %s" % lib.SITE_NAME, "", "> %s" % _meta(public["/"])[1], "",
           "Sales Center: %s, %s, %s, %s %s. To ask a question or schedule a visit, call or use %s."
           % (lib.PHONE, a["streetAddress"], a["addressLocality"], a["addressRegion"], a["postalCode"], _url("/contact-us")), ""]

    homes = _available(listings)
    if homes:
        dates = sorted({l["asOf"] for l in homes if l.get("asOf")})
        out += ["## Homes available now", "",
                "Prices change. The current list is always at %s%s" % (_url("/homes-for-sale"),
                " (this list was built from the %s inventory)." % dates[-1] if dates else "."), ""]
        out += [_home_line(l) for l in homes] + [""]

    shown = [p for p in plans if p.get("slug") and "/floor-plans/" + p["slug"] in public]
    if shown:
        out += ["## Floor plans", ""]
        out += ["- [%s](%s): %s" % (p["name"], _url("/floor-plans/" + p["slug"]), _meta(public["/floor-plans/" + p["slug"]])[1]) for p in shown]
        out.append("")

    for heading, paths in GROUPS:
        rows = ["- [%s](%s): %s" % (_meta(public[p])[0], _url(p), _meta(public[p])[1]) for p in paths if p in public]
        if rows:
            out += ["## " + heading, ""] + rows + [""]

    out += ["## Data", "", "- [Homes for sale and floor plans as JSON](%s): the same homes and prices as the pages above." % _url("/homes.json"),
            "- [Sitemap](%s): every public page, including Bucketlist Living posts." % _url("/sitemap.xml"), ""]
    rows = ["- [%s](%s): %s" % (_meta(public[p])[0], _url(p), _meta(public[p])[1]) for p in OPTIONAL if p in public]
    if rows:
        out += ["## Optional", ""] + rows + [""]
    text = "\n".join(out)
    assert "\u2014" not in text, "em dash in llms.txt"
    return text


def homes_json(plans, listings):
    a = seo.ADDRESS
    homes = []
    for l in _available(listings):
        photo = l.get("photo")
        homes.append({"community": l.get("community"), "homesite": l.get("lot"), "floorPlan": l["title"] if l.get("lot") else None,
                      "address": re.sub(r"^Home \d+, ", "", l.get("address") or "") or None, "status": l.get("status"),
                      "price": _price(l), "currency": "USD", "squareFeet": l.get("squareFootage"), "bedrooms": l.get("beds"),
                      "bathrooms": l.get("baths"), "garageSpaces": l.get("garageSpaces"),
                      "url": _url("/homes-for-sale/" + l["slug"]),
                      "photo": (photo if photo.startswith("http") else seo.SITE_URL + photo) if photo else None})
    floor_plans = [{"name": p["name"], "squareFeet": p.get("squareFootage"), "bedrooms": p.get("bedrooms"),
                    "bathrooms": p.get("bathrooms"), "summary": p.get("specLine"), "price": p.get("priceRange"),
                    "url": _url("/floor-plans/" + p["slug"])} for p in plans if p.get("slug")]
    dates = sorted({l["asOf"] for l in listings if l.get("asOf")})
    return {"name": lib.SITE_NAME, "url": _url("/"), "homesForSaleUrl": _url("/homes-for-sale"),
            "inventoryDate": dates[-1] if dates else None,
            "contact": {"phone": lib.PHONE, "url": _url("/contact-us"),
                        "address": "%s, %s, %s %s" % (a["streetAddress"], a["addressLocality"], a["addressRegion"], a["postalCode"])},
            "homes": homes, "floorPlans": floor_plans}


def openapi():
    num, text = {"type": ["number", "null"]}, {"type": ["string", "null"]}
    home = {"type": "object", "properties": {
        "community": text, "homesite": {"type": ["integer", "null"], "description": "Homesite (lot) number"}, "floorPlan": text,
        "address": text, "status": {"type": "string", "description": "For example Move in Ready, Under Construction, Under Contract"},
        "price": {"type": ["integer", "null"], "description": "Total price in US dollars; null means ask the Sales Center"},
        "currency": {"type": "string"}, "squareFeet": num, "bedrooms": num, "bathrooms": num, "garageSpaces": num,
        "url": {"type": "string", "format": "uri"}, "photo": text}}
    plan = {"type": "object", "properties": {"name": {"type": "string"}, "squareFeet": num, "bedrooms": num, "bathrooms": num,
                                             "summary": text, "price": text, "url": {"type": "string", "format": "uri"}}}
    return {"openapi": "3.1.0",
            "info": {"title": "%s homes for sale" % lib.SITE_NAME, "version": "1.0.0",
                     "description": "Read-only list of the homes for sale and floor plans shown on %s. To ask about a home or schedule "
                                    "a visit, use the form at %s or call the Sales Center at %s."
                                    % (_url("/homes-for-sale"), _url("/contact-us"), lib.PHONE)},
            "servers": [{"url": seo.SITE_URL}],
            "paths": {"/homes.json": {"get": {
                "operationId": "listHomes", "summary": "Homes for sale and floor plans",
                "responses": {"200": {"description": "Homes available now, floor plans and Sales Center contact details",
                                      "content": {"application/json": {"schema": {"type": "object", "properties": {
                                          "name": {"type": "string"}, "url": {"type": "string", "format": "uri"},
                                          "homesForSaleUrl": {"type": "string", "format": "uri"}, "inventoryDate": text,
                                          "contact": {"type": "object", "properties": {"phone": {"type": "string"},
                                                                                       "url": {"type": "string", "format": "uri"},
                                                                                       "address": {"type": "string"}}},
                                          "homes": {"type": "array", "items": home},
                                          "floorPlans": {"type": "array", "items": plan}}}}}}}}}}}


def write(dist, pages, plans, listings):
    (dist / "llms.txt").write_text(llms_txt(pages, plans, listings), encoding="utf-8")
    (dist / "homes.json").write_text(json.dumps(homes_json(plans, listings), indent=1), encoding="utf-8")
    (dist / ".well-known").mkdir(exist_ok=True)
    (dist / ".well-known" / "openapi.json").write_text(json.dumps(openapi(), indent=1), encoding="utf-8")
