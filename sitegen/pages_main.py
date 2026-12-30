from datetime import date, datetime
from zoneinfo import ZoneInfo
from pathlib import Path
"""Hand-built pages, matched to the developers' Vercel build (section order, imagery, URLs)
with SunRiver brand rules applied to the copy (SunRiver members, Zion 31 minutes from
SunRiver Firelight, no golf at Firelight, no rates or percentages, no em dashes)."""
from .lib import (visit_map, about_tabs, dv_book_form, dv_special, FOUNDERS_BADGE, HONEYPOT, PHONE, PHONE_TEL, S, SQ, V, VP, add, banner, band, btn, chat_section, esc, faq, hs_attrs, img, lp_chrome,
                  full_hero, photo, photo_hero, sand_hero, simg, star_list, ul, yellow_hero)
from .figma_assets import FG
from .pages_cms import fp_card, min_price, plan_card
from .pages_home import build_home


def split(left, right, cls=""):
    return '<div class="split %s">%s%s</div>' % (cls, left, right)


def build_main(plans, listings):
    by_slug = {p["slug"]: p for p in plans}
    start_price = min_price(plans)
    available = sum(1 for l in listings if l.get("community") == "SunRiver Firelight" and l.get("status") in ("Move in Ready", "For Sale"))

    # ============================================================== HOME (Figma "Home Clark Life NAV 4")
    build_home(plans)


    # ============================================================== WHY SUNRIVER
    # Clark, Nov 6 2026: far less on this page. A white title with the three communities as blurred photos and logos
    # (St. George and Villas are a short blurb only, no links), clubs as a slide-through, amenity icons, no golf,
    # a taller attractions map, no Adventure Storage.
    communities = [
        ("SunRiver St. George", V("logo-stgeorge.1u9p9bnhl698p.png"), V("card-stgeorge.0a1o_5i7v8oqz.png"),
         "Where it started in 1998. Thousands of members, more than 60 clubs and a community center at the heart of it all.", None),
        ("SunRiver Villas", V("logo-villas.29yst90kwcult.png"), V("card-villas.16rkj-wtqpn-t.jpg"),
         "Our second community: luxury patio homes in a smaller, more exclusive neighborhood with its own community center.", None),
        ("SunRiver Firelight", V("logo-firelight.06pprl9ewa1sb.png"), V("card-firelight.3g4iz_6s823i2.jpg"),
         "Our newest community, in Toquerville. New single family homes, red rock all around and Zion 31 minutes away.", "/sunriver-firelight"),
    ]
    comm_html = "".join(
        '<%s class="ws-comm"%s><span class="ws-comm-photo">%s</span><span class="ws-comm-logo">%s</span>'
        '<span class="ws-comm-text">%s%s</span></%s>' % (
            "a" if h else "div", ' href="%s"' % h if h else "", img(card, ""), img(logo, t), d,
            '<span class="ws-comm-cta">Explore our newest community</span>' if h else "", "a" if h else "div")
        for t, logo, card, d, h in communities)
    clubs = [("Pottery Club", V("club-pottery.3xzlhsr3zozdr.png")), ("Pickleball Club", V("club-pickleball.2qlhwsq_t2gxw.jpg")),
             ("Bicycle Club", V("club-bicycle.1i1btbq14b2z4.png")), ("Motorcycle Club", V("club-motorcycle.3fgfxbblc-re2.png")),
             ("Woodworking Club", V("club-woodworking.0nsogau55dg0-.png"))]
    club_slides = "".join('<div class="lon-slide fl-slide">%s<span class="fl-slide-text"><strong>%s</strong></span></div>' % (
        img(p, "Members at the SunRiver %s" % t, loading="lazy"), t) for t, p in clubs)
    more_clubs = ["French Conversation", "Ukulele Circle", "Dancin' to the Oldies", "Mahjong", "Gardening", "Creative Writing", "Bocce Ball", "Model Railroad"]
    more_html = "".join("<li>%s</li>" % c for c in more_clubs)
    ICON = {
        "clubhouse": '<path d="M4 11l8-6 8 6"/><path d="M6 10v9h12v-9"/><path d="M10 19v-5h4v5"/>',
        "pickleball": '<circle cx="9" cy="9" r="5"/><path d="M12.5 12.5l6.5 6.5"/><circle cx="17.5" cy="6.5" r="2"/>',
        "trails": '<path d="M5 20c2-4 4-5 7-5s5-1 7-5"/><path d="M8 7l3-3 3 3"/><path d="M11 4v6"/>',
        "theater": '<path d="M4 6h16v8a8 8 0 0 1-16 0z"/><path d="M9 10h.01M15 10h.01"/><path d="M9 14c1.5 1.3 4.5 1.3 6 0"/>',
        "activities": '<rect x="4" y="5" width="16" height="15" rx="2"/><path d="M4 10h16M9 3v4M15 3v4"/><path d="M9 14h2v2H9z"/>',
        "cooking": '<path d="M6 11h12v7a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2z"/><path d="M4 11h16"/><path d="M9 7c0-1 1-1 1-2M12 7c0-1 1-1 1-2M15 7c0-1 1-1 1-2"/>',
    }
    amen = [("clubhouse", "Clubhouse", "At the center of every SunRiver community, the Clubhouse is a meeting place for friends, neighbors and people you haven't met yet."),
            ("pickleball", "Pickleball", "SunRiver is at the forefront of the pickleball craze, with fully outfitted courts and a thriving club."),
            ("trails", "Trails", "Walking and biking trails run right outside your door, with red rock country beyond them."),
            ("theater", "Outdoor Theater", "Perfect for dramatic plays and sidesplitting comedies, the outdoor theater makes room for the performing arts."),
            ("activities", "Activities", "With countless clubs and social groups, there's always something happening at SunRiver."),
            ("cooking", "Cooking Classes", "Learn to cook your next favorite recipe with friends in the full-service test kitchen.")]
    amen_html = "".join('<div class="card ws-amen"><span class="ws-ico"><svg viewBox="0 0 24 24" aria-hidden="true">%s</svg></span><h3>%s</h3><hr class="rule short"><p>%s</p></div>' % (ICON[k], t, d) for k, t, d in amen)
    cities = [("Las Vegas", "1.5 hours"), ("Salt Lake", "4 hours"), ("Los Angeles", "6 hours"), ("Phoenix", "6 hours"), ("San Diego", "7 hours"), ("Denver", "8 hours")]
    parks = [("Snow Canyon", "15 min"), ("Zion", "45 min"), ("Lake Powell", "2.5 hours"), ("Grand Canyon", "3 hours"), ("Bryce Canyon", "3 hours"), ("W. Yellowstone", "9 hours")]
    dl = lambda rows: '<dl class="distances">%s</dl>' % "".join("<div><dt>%s</dt><dd>%s</dd></div>" % r for r in rows)
    quotes = [("St. George is a great town and SunRiver is wonderful. We absolutely love living here. It's got everything you could need, the weather is fantastic and the people here are very nice. We feel like we're living in a vacation resort!", "Susan L.", "SunRiver member since 2013"),
              ("When we first moved to SunRiver we had no idea just how wonderful it would be. We have made the best possible friends, and feel like we're in our forever home. What a great place to live!", "Margaret and Fred C.", "SunRiver members since 2018")]
    quotes_html = "".join('<figure class="quote"><blockquote>%s</blockquote><figcaption><strong>%s</strong><span>%s</span></figcaption></figure>' % q for q in quotes)
    add("/why-sunriver", "Why SunRiver", "Why choose SunRiver Communities: three 55+ communities in Southern Utah, over 60 clubs and groups, and an amenity for everyone.", "life", '''
%s
<section class="section deep-bg ws-why">
  <div class="wrap stack-lg">
    <h2 class="display ws-why-title">Why choose SunRiver Communities?</h2>
    <div class="ws-comms">%s</div>
  </div>
</section>
%s
<section class="section">
  <div class="wrap stack-lg">
    <div class="split"><h2 class="display">Clubs &amp; Groups <span class="yellow">at SunRiver</span></h2><p class="lede">SunRiver Communities is home to over 60 clubs and social groups, and new ones start all the time. Have an idea for a club that isn't listed? Start it.</p></div>
    <div class="lon-carousel fl-carousel ws-clubs" data-carousel aria-roledescription="carousel" aria-label="Clubs at SunRiver">
      <div class="lon-car-track" data-car-track>%s</div>
      <div class="lon-car-nav"><button type="button" data-car-prev aria-label="Previous club"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14.5 6l-6 6 6 6"/></svg></button><button type="button" data-car-next aria-label="Next club"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9.5 6l6 6-6 6"/></svg></button></div>
    </div>
    <div class="ws-more"><h3 class="h3">And many more</h3><ul>%s</ul></div>
  </div>
</section>
<section class="section sand">
  <div class="wrap stack-lg">
    <div class="center stack"><h2 class="display">An amenity <span class="yellow">for everyone!</span></h2><hr class="rule center"></div>
    <div class="grid cols-3 ws-amens">%s</div>
  </div>
</section>
%s
<section class="section">
  <div class="wrap split wide-text">
    <div class="stack"><h2 class="display">Energy <span class="yellow">efficiency</span></h2><hr class="rule">
      <p class="lede">A comfortable home is a high performing home, and today that means being energy efficient. Since the early 2000s, SunRiver has made energy efficiency a top priority in every new home it builds.</p></div>
    <p>Many homebuyers don't realize how much energy efficiency matters when choosing where to retire. Our energy page explains what makes a home efficient and why it matters to SunRiver members.</p>
  </div>
</section>
%s
<section class="section">
  <div class="wrap split ws-area">
    <div class="ws-map">%s</div>
    <div class="stack"><h2 class="display">Area <span class="yellow">attractions</span></h2><hr class="rule">
      <p>Southern Utah is a gateway to superb national parks and natural wonders, and it's close to several major cities. Beach, mountains or the big city: your weekend destination is nearby.</p>
      <div class="grid cols-2"><div class="stack"><h3 class="h3">Close-by cities</h3>%s</div><div class="stack"><h3 class="h3">Close-by parks</h3>%s</div></div>
      <p class="note">Drive times from St. George. Zion National Park is 31 minutes from SunRiver Firelight.</p>
    </div>
  </div>
</section>
%s
<section class="section sand">
  <div class="wrap stack-lg">
    <div class="center stack"><h2 class="display">Hear it from <span class="yellow">our members</span></h2><hr class="rule center"></div>
    <div class="grid cols-2">%s</div>
  </div>
</section>
%s''' % (photo_hero("Why SunRiver", "Three communities. One way of living.", "", V("hero.1zxyn0xsm69_i.jpg"), "SunRiver members enjoying the outdoors") + about_tabs("/why-sunriver"),
         comm_html,
         banner("Beautiful homes, <strong>beautiful life at SunRiver.</strong>", V("beautiful-homes.3nspyj3umtcic.jpg"), btn("See Our Home Designs", "/floor-plans"), True),
         club_slides, more_html, amen_html, band(V("cc-exterior.0ufveyw_xw2e8.jpg"), "A SunRiver community center"),
         banner("Save <strong>while you save</strong>", V("energy-band.2om6a87nh9cox.png"), btn("Learn About Our Energy Efficient Homes", "/energy"), True),
         img(V("area-attractions.27g-2mrv4a84e.png"), "Map of cities and national parks around Southern Utah"), dl(cities), dl(parks),
         banner("Beauty <strong>all around</strong>", V("beauty-band.1lup9pnv-v6wk.jpg"), btn("Learn About Southern Utah", "/southern-utah"), True),
         quotes_html, chat_section()))

    # ============================================================== FIND A HOME
    find_comm = [
        ("SunRiver Villas", None, V("logo-villas.2spd35ri4p34_.png"), V("card-villas.3ij3vmkyez9ep.png"), "Our second community: luxury patio homes in a smaller, more exclusive neighborhood.", "", None),
        ("SunRiver Firelight", "/sunriver-firelight", V("logo-firelight.3r9_zvrixrchn.png"), V("card-firelight.3s9-nzz50zfg3.jpg"), "Our newest community featuring new single family homes", start_price, ("Floor Plans", "/floor-plans")),
        ("SunRiver St. George", None, V("logo-stgeorge.06euqq55p6vjl.png"), V("card-stgeorge.3v7aeoytroq-i.jpg"), "Where SunRiver started in 1998, with thousands of members and more than 60 clubs.", "", None),
    ]
    fc_html = "".join('''<div class="community-card on-sand"><div class="community-img">%s</div><div class="community-body">%s<p>%s</p>%s<div class="btn-row">%s</div></div></div>''' % (
        img(card, "%s homes" % t), img(logo, t, "community-logo"), d, '<p class="starting">Starting at <strong>%s</strong></p>' % sp if sp else "",
        (btn("Explore Community", h, "small") + btn(l2[0], l2[1], "small blue-btn")) if h else "") for t, h, logo, card, d, sp, l2 in find_comm)
    # Figma OFFICIAL "Homes for Sale / Model Homes" (6:206): photo hero with the Founders tab, every floor plan as a
    # card, then the two big link cards. The sections after that are carried over from the Netlify build.
    hfs_pick = next((l for l in sorted(listings, key=lambda l: l.get("status") != "Move in Ready") if l.get("photo") and l.get("community") == "SunRiver Firelight"), None)
    hfs_img = simg(hfs_pick["photo"], "A SunRiver Firelight home for sale", 998, sizes="(max-width: 600px) 100vw, 499px") if hfs_pick else img(V("parade-home.05ayhbavvyl2k.jpg"), "A SunRiver Firelight home for sale")
    add("/find-a-home", "Find a Home", "Find your home at SunRiver Firelight: %d floor plans starting at %s and %d homes available now." % (len(plans), start_price, available), "homes-overlay", '''
<section class="fah-hero">
  %s
  <div class="wrap fah-hero-inner">
    <h1>Find your home at SunRiver Firelight</h1>
    <p>New home sales are focused at<br> SunRiver Firelight in Toquerville.<br> Jump straight to what you&rsquo;re looking for.</p>
  </div>
</section>
<section class="fah-plans">
  <div class="wrap">
    <h2 class="visually-hidden">SunRiver Firelight floor plans</h2>
    <div class="fp-grid">%s</div>
  </div>
</section>
<section class="fah-links">
  <div class="wrap fah-links-grid">
    <a class="fl-card" href="/floor-plans"><span class="fl-img">%s</span><span class="fl-bar"><span class="fl-kicker">%d unique</span><span class="fl-title">Floor Plans</span><span class="fl-arrow" aria-hidden="true"></span></span></a>
    <a class="fl-card tall" href="/homes-for-sale"><span class="fl-img">%s</span><span class="fl-bar"><span class="fl-kicker">%d available now</span><span class="fl-title">Homes for Sale</span><span class="fl-btn">View all homes for sale</span></span></a>
  </div>
</section>
''' % (img(FG("fah-hero"), "SunRiver Firelight homes with red rock mesas behind them", "fah-hero-img", "eager"),
         "".join(fp_card(p) for p in plans), img(FG("fah-card"), "A SunRiver Firelight model home"), len(plans), hfs_img, available) + '''
<section class="section sand">
  <div class="wrap stack-lg">
    <div class="center stack"><h2 class="display">Find the community <span class="yellow">that fits you</span></h2><hr class="rule center"></div>
    <div class="grid cols-3">%s</div>
  </div>
</section>
<section class="founders-band">%s
  <div class="wrap split">
    <div class="stack"><p class="eyebrow">SunRiver Firelight Founders Club</p><h2 class="display">Be part of history at SunRiver Firelight</h2>
      <p class="lede">Become a member of the SunRiver Firelight Founders Club and be among the first 74 homeowners to help shape this new community.</p><div class="btn-row">%s</div></div>
    <div class="badge-wrap">%s</div>
  </div>
</section>
<section class="section sand">
  <div class="wrap split">
    <div class="stack"><h2 class="display">No mortgage payments <span class="yellow">for life!*</span></h2><hr class="rule">
      <p class="lede">See how you could qualify to own a brand new SunRiver home and never make another mortgage payment.</p>
      <p class="note">*HECM FHA insured mortgage. Must be 62 or older to qualify. Program details are provided by Brandon Hansen of Guild Mortgage.</p>
      <div class="btn-row">%s</div></div>
    <div class="photo ratio-43 shadow">%s</div>
  </div>
</section>
%s
<section class="section">
  <div class="wrap stack-lg">
    <div class="center stack"><h2 class="h2">View our latest SunRiver Villas community commercial</h2><hr class="rule center"></div>
    <div class="embed narrow-embed"><iframe src="https://player.vimeo.com/video/350204945" title="SunRiver Villas community commercial" allow="autoplay; fullscreen; picture-in-picture" allowfullscreen loading="lazy"></iframe></div>
  </div>
</section>
%s''' % (fc_html,
         img(V("founders-band.41tlj-oascbvv.jpg"), "", "founders-bg"), btn("Learn more", "/founders-club"), img(FOUNDERS_BADGE, "SunRiver Firelight Founders Club badge"),
         btn("Learn More", "/mortgage"),
         img(V("no-mortgage.1br4wnm6v72gl.jpg"), "Brandon Hansen with SunRiver members"),
         banner("The grass is <strong>greener!</strong>", V("golf-band.3n4euz5zc69-k.jpg"), '<a class="btn" href="https://www.sunrivergolf.com/">Explore SunRiver Golf Course</a>', True),
         chat_section()))

    # ============================================================== ABOUT
    add("/about", "About", "SunRiver Communities is Utah's premier 55+ active adult community builder, established in 1998.", "about", '''
%s
<section class="section">
  <div class="wrap narrow stack center">
    <h2 class="display">SunRiver is Utah's premier 55+ active adult <span class="yellow">community builder</span></h2>
    <hr class="rule center">
    <p class="lede">Established in 1998, SunRiver Communities has become a focal point for resort-style living in the greater St. George area. For more than twenty years, wide open spaces and easy breezes have made SunRiver home for thousands of members. Today there are three communities, the original SunRiver St. George, SunRiver Villas and the new SunRiver Firelight in Toquerville, with an amenity and a lifestyle for everyone ready to live young.</p>
  </div>
</section>
<section class="section sand tight">
  <div class="wrap stats">
    <div class="stat"><strong>1998</strong><span>SunRiver was founded with a vision of an active adult community.</span></div>
    <div class="stat"><strong>2,600+</strong><span>Homes built for SunRiver members.</span></div>
    <div class="stat"><strong>60+</strong><span>Clubs and groups, and growing.</span></div>
  </div>
</section>
<section class="section">
  <div class="wrap stack-lg center">
    <div class="photo shadow team-photo">%s</div>
    <div>%s</div>
  </div>
</section>
%s
%s''' % (yellow_hero("A team with <strong>vision</strong>", "/about", V("hero.1zxyn0xsm69_i.jpg"), "SunRiver members enjoying the outdoors"), img(V("team.1kwlwm69zlbnz.png"), "The SunRiver Communities team"),
         btn("Contact Us", "/contact-us"), band(V("aerial.3dl3zwtjejebp.jpg"), "Aerial view of SunRiver and the surrounding red rock country"), chat_section()))

    # ============================================================== HISTORY
    tl = [("1998", "Construction Begins", "Construction begins on the first homes, and eight new model homes and the Sales Center are completed.", V("1998-construction.14k7dqwbgy9yi.jpg")),
          ("1999", "Community Center", "The Community Center celebrates its Grand Opening.", V("1999-community-center.0eeg3p_lul9-e.jpg")),
          ("2002", "Golf Course", "The SunRiver golf course opens and is ready for play.", V("2002-golf-course.2_gj2x6dp904b.jpg")),
          ("2005", "Community Center Expansion", "The Community Center expansion opens with a ballroom, outdoor pool, library, and game and multi-purpose rooms.", None),
          ("2006", "1000th Home", "SunRiver sells its 1000th home to Craig and Deanna Hall, and the Reflections gated community opens.", V("2006-1000th-home.4258sbh8qzwn8.jpg")),
          ("2016", "SunRiver Villas", "SunRiver Villas begins: a new active adult resort community with its own community center.", V("2016-villas.0gwincf_04c2m.jpg")),
          ("2018", "Hampton Inn &amp; Suites", "Hampton Inn &amp; Suites at SunRiver opens with a well-attended Grand Opening.", V("2018-hampton-inn.16s935p4q0_01.jpg")),
          ("2022", "SunRiver Firelight", "SunRiver announces plans for a 1,200+ home community in Toquerville, Utah, the gateway to Zion National Park.", V("2022-firelight.3c2h6miza7eiz.png")),
          ("Mar 2026", "First Homeowners Move In", "The first members move into their new homes at SunRiver Firelight in Toquerville.", None),
          ("Jul 2026", "Clubhouse Construction Begins", "Construction begins on the SunRiver Firelight Clubhouse, the future heart of our newest community.", None)]
    # A centered line that fills with yellow as you scroll; each year gets a round photo on the line, and its card
    # slides in from alternating sides as the line reaches it (same scroll logic as the Design Center timeline)
    tl_html = "".join('''<li class="ht-item %s%s">
      <div class="ht-node%s">%s</div>
      <div class="ht-card"><span class="ht-year">%s</span><h3>%s</h3><p>%s</p></div>
    </li>''' % ("ht-left" if i % 2 == 0 else "ht-right", " ht-fl" if y >= "2022" else "", "" if p else " ht-node-year",
                img(p, "%s, %s" % (t, y)) if p else "<span>%s</span>" % ("<small>%s</small>%s" % tuple(y.split(" ")) if " " in y else y), y, t, d) for i, (y, t, d, p) in enumerate(tl))
    add("/history", "History", "The history of SunRiver Communities, from the first homes in 1998 to SunRiver Firelight in Toquerville.", "about", '''
%s
<section class="section">
  <div class="wrap split wide-text">
    <div class="stack"><h2 class="display">20 years young <span class="yellow">and counting</span></h2><hr class="rule"></div>
    <div class="stack">
      <p class="lede">The vision for SunRiver St. George began when some of Las Vegas stockbroker Darcy Stewart's clients invited him to a play at Sun City, Nevada. He noticed the people there were having fun and actually enjoying retirement.</p>
      <p>Seeing happy, active retirees sparked a dream: an active adult golf course community his father would enjoy living in. Instead of placing it in a metropolitan area of millions, he pictured a small city with every amenity members would want within reach and none of the traffic. With that vision, and 690 acres of dusty desert just south of Bloomington, SunRiver St. George was born.</p>
    </div>
  </div>
</section>
<section class="section sand">
  <div class="wrap stack-lg">
    <div class="center stack"><h2 class="display">Our <span class="yellow">History</span></h2><hr class="rule center"></div>
    <ol class="ht" data-htl><span class="ht-line" aria-hidden="true"><span class="ht-fill"></span></span>%s</ol>
    <a class="ht-next" href="/sunriver-firelight"><span class="ht-next-eyebrow">The next chapter</span><strong>SunRiver Firelight</strong><span class="ht-next-text">Our newest community, in Toquerville. New homes, the Clubhouse on the way and Zion 31 minutes from your front door.</span><span class="ht-next-cta">Explore our newest community</span></a>
  </div>
</section>
%s''' % (yellow_hero("A team with <strong>experience</strong>", "/history", V("cc-exterior.0ufveyw_xw2e8.jpg"), "The SunRiver St. George community center"), tl_html, chat_section()))

    # ============================================================== SOUTHERN UTAH
    dest = [("Zion National Park", "The most majestic national park in Utah, just 31 minutes from SunRiver Firelight.", V("zion.3lmfdu4qx4jcf.png")),
            ("Las Vegas", "Shows, dining and a weekend away, about 90 minutes from SunRiver.", V("las-vegas.3na-wjrysew92.png")),
            ("Bryce Canyon", "Crimson hoodoos, the spire-shaped rock formations you won't see anywhere else.", V("bryce.3wvrrj9gm1xpt.png")),
            ("Tuacahn", "Broadway in the desert, in a stunning amphitheater set inside a red rock canyon.", V("tuacahn.0kqgs0dzsldk7.png")),
            ("Moab", "Home to Arches National Park, Delicate Arch, Balanced Rock and Devils Garden.", V("moab.0znw55-q9vii6.png")),
            ("Snow Canyon", "Right in St. George's backyard, the area's most popular state park and a perfect place to hike.", V("snow-canyon.0klzvey5gqkxa.png")),
            ("Lake Powell", "Rent a houseboat with friends on the border of Utah and Arizona and unwind.", V("lake-powell.010uva9_3k1ge.png")),
            ("Shakespeare Festival", "Every summer in Cedar City, the Tony Award-winning festival stages world-class theater.", V("shakespeare.1kcokbih9lyah.png")),
            ("Grand Canyon", "One of the Seven Natural Wonders of the World, a few hours from St. George.", V("grand-canyon.0h96i5x02d6f4.png"))]
    dest_html = "".join('<div class="photo-card">%s<h3>%s</h3><p>%s</p></div>' % (photo(p, t), t, d) for t, d, p in dest)
    add("/southern-utah", "Southern Utah", "Southern Utah around SunRiver: Zion, Snow Canyon, Tuacahn, Bryce Canyon and more, all within reach.", "about", '''
%s
<section class="section">
  <div class="wrap split wide-text">
    <h2 class="display">North of the border, south of heaven, <span class="yellow">right where you belong.</span></h2>
    <p class="lede">Known for near year-round sunshine, Washington County sits in the heart of Southern Utah's Color Country. Red rock vistas, warm desert temperatures and open space make SunRiver an ideal basecamp. The area hosts art festivals, concerts under the cliffs and portions of the Huntsman World Senior Games.</p>
  </div>
</section>
<section class="section sand" id="destinations">
  <div class="wrap stack-lg">
    <div class="center stack"><h2 class="display">Beauty as far as <span class="yellow">the eye can see.</span></h2><hr class="rule center"></div>
    <div class="grid cols-3 su-tiles">%s</div>
  </div>
</section>
%s
%s''' % (yellow_hero("Explore <strong>Southern Utah</strong>", "/southern-utah", FG("lo-hero"), "Red rock country in Southern Utah", "50% 60%"), dest_html,
         banner("Have more questions? <strong>Let's talk!</strong>", V("aerial.3dl3zwtjejebp.jpg"), btn("Contact Us", "/contact-us")), chat_section()))

    # ============================================================== FAQ
    local = [
        ("What is the weather like in Southern Utah?", "<p>Washington County has mild, low humidity winters and over 300 sunny days a year. The desert climate supports year-round recreation, including pickleball, fishing, water sports, hiking and bicycling.</p>"),
        ("What is the population of Washington County?", "<p>Washington County, including St. George, Hurricane, Santa Clara and Ivins, had a population of 197,680 in 2022.</p>"),
        ("What is the cost of living in Washington County?", "<p>The cost of living in Washington County is generally lower than the national average, with housing, utilities and health care standing out.</p>"),
        ("What outdoor activities are there in Washington County?", "<p>Washington County is a gateway to Arches, Bryce Canyon, Capitol Reef, Canyonlands, Grand Canyon, Zion and Lake Powell, plus many state parks. Red rock trails, reservoirs, parks, sports complexes and pools make it easy to stay active all year.</p>"),
        ("What is the predominant religion in Washington County?", "<p>The Church of Jesus Christ of Latter-day Saints is the predominant religion in Washington County, and other faiths are well represented.</p>"),
        ("What is the crime rate in Washington County?", "<p>Crime is generally very low in St. George, with violent and property crime rates in Washington County well below the national average.</p>"),
        ("What is there to do for evening entertainment?", "<p>St. George offers more entertainment than many larger cities. Tuacahn Center for the Arts stages Broadway in the Desert each summer and concerts year-round. The Tony Award-winning Utah Shakespeare Festival runs June into October in Cedar City. The O.C. Tanner Amphitheater hosts a summer concert series against red canyon walls, and local theater companies, Utah Tech University's fine arts center and area high schools stage strong productions.</p><p>St. George also has multi-screen movie theaters, bowling and miniature golf. Las Vegas is about 90 minutes away and Mesquite, Nevada about 30.</p>"),
    ]
    toq = [
        ("Where is Toquerville?", "<p>Toquerville is a small town in Washington County, about 24 minutes north of St. George on the way to Zion National Park. SunRiver Firelight sits right where the red rock starts, with Zion 31 minutes away.</p>"),
        ("Is there shopping nearby?", "<p>Groceries are about 5 minutes away in La Verkin, and the shopping and dining of St. George are about 24 minutes south.</p>"),
        ("Is there a hospital nearby?", "<p>Urgent care is about 13 minutes from SunRiver Firelight, and St. George Regional Hospital is a short drive south in St. George.</p>"),
        ("What is the weather like in Toquerville?", "<p>Toquerville sits a little higher than St. George, so summers run a few degrees cooler, without the hassle of snow in the winter.</p>"),
    ]
    fl_faq = [
        ("Is SunRiver Firelight a 55+ community?", "<p>Yes. SunRiver Firelight is an active adult community for people 55 and better, built by SunRiver Communities, Utah's 55+ community builder since 1998.</p>"),
        ("What homes can I buy at SunRiver Firelight?", "<p>There are seven floor plans to choose from, and move-in ready homes are available now. See the <a href=\"/floor-plans\">floor plans</a> and the <a href=\"/homes-for-sale\">homes for sale</a>.</p>"),
        ("When will the Clubhouse open?", "<p>Construction on the SunRiver Firelight Clubhouse began in July 2026. It will be the heart of the community, with space for fitness, events, clubs and hobbies.</p>"),
        ("Can I try living there before I buy?", "<p>Yes. Stay a few nights in a furnished home at the <a href=\"/discovery-villas\">Discovery Villas</a> and see what life at SunRiver Firelight is like.</p>"),
        ("How do I visit?", "<p>Stop by the Sales Center at SunRiver Firelight or call (435) 688-1000 to set up a tour of the model homes.</p>"),
    ]
    add("/faq", "FAQ", "Answers about Southern Utah, Toquerville and SunRiver Firelight.", "about", '''
%s
<section class="section">
  <div class="wrap split wide-text">
    <h2 class="display">You've got questions? <span class="yellow">We've got answers.</span></h2>
    <p class="lede">Everything you want to know about Southern Utah, the town of Toquerville and life at SunRiver Firelight. Don't see your question? Give us a call at (435) 688-1000.</p>
  </div>
</section>
<section class="section sand">
  <div class="wrap narrow stack-lg">
    <div class="faq-group"><h2 class="h2">Southern Utah</h2>%s</div>
    <div class="faq-group"><h2 class="h2">Toquerville</h2>%s</div>
    <div class="faq-group"><h2 class="h2">SunRiver Firelight</h2>%s</div>
  </div>
</section>
%s''' % (yellow_hero("A team with <strong>answers</strong>", "/faq", V("neighborhood-walk.2u4xr239zlka_.jpg"), "SunRiver members walking through the neighborhood"), "".join(faq(q, a) for q, a in local), "".join(faq(q, a) for q, a in toq), "".join(faq(q, a) for q, a in fl_faq), chat_section()))

    # ============================================================== SUNRIVER FIRELIGHT
    mix = [("Brand New Homes", "Customize the location and design of your dream home."),
           ("Outdoor Living", "In the heart of Southwest Utah, SunRiver Firelight puts the region's natural wonders at your doorstep."),
           ("Prime Location", "About 24 minutes from St. George, with easy access to the city when you want it."),
           ("Designed For You", "Spacious homes with two and three car garages, with room for the bikes, kayaks and gear you love."),
           ("Mild Seasons", "Cooler temperatures than St. George, without the hassle of snow."),
           ("Community", "SunRiver is more than a place to live. It's a community of people who refuse to slow down.")]
    mix_html = "".join('<div class="star-item"><h3>%s</h3><p>%s</p></div>' % x for x in mix)
    fl_clubs = [("Hiking Club", V("club-hiking.3s1-w8hg6a1nh.jpg")), ("Yoga Club", V("club-yoga.0jzome1ix55zy.jpg")),
                ("Bicycle Club", V("club-bicycle.1i1btbq14b2z4.png")), ("Pickleball Club", V("club-pickleball.3iqae91xix18y.jpg"))]
    fl_clubs_html = "".join('<div class="photo-card">%s<h3>%s</h3></div>' % (photo(p, "SunRiver members, %s" % t, "ratio-34"), t) for t, p in fl_clubs)
    week = [("Monday", "Chair Yoga", V("week-yoga.2bdtfft43esgw.jpg")), ("Tuesday", "Outdoor Concert", V("week-concert.2_hct2pei-rk2.jpg")),
            ("Wednesday", "Pickleball Club", V("week-pickleball.3iqae91xix18y.jpg")), ("Thursday", "Social Hour", V("week-pool.405xnpp6542w2.jpg")),
            ("Friday", "Zion Tour", V("week-hike.13z6azl5t3od2.jpg"))]
    week_html = "".join('<div class="day">%s<span class="dname">%s</span><span class="act">%s</span></div>' % (photo(p, t, ""), d, t) for d, t, p in week)
    fl_amen = [("The Clubhouse", "At the heart of SunRiver Firelight will be the 17,000+ sq ft Clubhouse, the hub for social, recreational and wellness activities. Fitness rooms, event spaces and dedicated areas for hobbies and clubs give members a place to stay active, meet new friends and join community events.", V("amenity-clubhouse.1s09xtqihpiiw.jpg")),
               ("Swimming Pool", "SunRiver Firelight members will enjoy a 4,000 sq ft swimming pool for laps, sunning on the deck or a poolside gathering with neighbors.", V("amenity-pool.3xoam7a_jzu33.jpg")),
               ("Pickleball Arena", "Designed for players of every level, the Pickleball Arena will have dedicated courts for daily play, friendly competition and conversation after the game.", V("amenity-pickleball.2602yc92h05vt.jpg"))]
    fl_amen_html = "".join('<div class="split amen-row%s"><div class="photo ratio-32 shadow">%s</div><div class="stack"><h3 class="h2">%s</h3><hr class="rule short"><p class="serif big-serif">%s</p></div></div>' % (
        " flip" if i % 2 else "", img(p, t), t, d) for i, (t, d, p) in enumerate(fl_amen))
    ev = by_slug.get("evergreen") or plans[0]
    # Version 2 (Clark, Nov 2026): the live sunriver.com Firelight page, cleaned up, to compare with the prototype
    fl_tpl = '''
%s
<section class="section">
  <div class="wrap split wide-text">
    <div class="stack">
      <p class="eyebrow">Live A Little Closer</p>
      <h2 class="display">SunRiver Firelight</h2>
      <hr class="rule">
      <p class="lede">As the newest development of SunRiver Communities, SunRiver Firelight is an exciting new frontier: luxury single family homes and the perfect landing for all things adventure. With Springdale and Zion National Park nearby, you'll wonder how you ever lived anywhere else.</p>
      <p>With the new 17,000+ sq ft Clubhouse on the way and miles of outdoor trails, you'll never want to leave. #liveyoung</p>
    </div>
    <div class="badge-wrap">%s</div>
  </div>
</section>
%s
<section class="section sand">
  <div class="wrap stack-lg">
    <div class="center stack"><h2 class="serif-display">Just the right <span class="yellow">mix</span></h2></div>
    <div class="star-grid">%s</div>
    <div class="center">%s</div>
  </div>
</section>
%s
<section class="section tight">
  <div class="wrap stack-lg">
    <div class="center stack"><h2 class="h2">Live a little closer</h2><hr class="rule center"></div>
    <div class="drive-times">
      <div><strong>5</strong><span>Minutes to groceries</span></div>
      <div><strong>24</strong><span>Minutes to St. George</span></div>
      <div><strong>31</strong><span>Minutes to Zion National Park</span></div>
    </div>
    <p class="center lede" style="margin-inline:auto">Flowing through SunRiver Firelight is the new Toquerville Parkway, with direct access to I-15 and Zion National Park, and a beautiful new Clubhouse just for SunRiver members.</p>
  </div>
</section>
<section class="section deep-bg">
  <div class="wrap stack-lg">
    <div class="split"><div class="stack"><p class="eyebrow">So much time, so much to do!</p><h2 class="display">Lifestyle</h2></div><p class="lede">Come join one of our many clubs.</p></div>
    <div class="grid cols-4">%s</div>
  </div>
</section>
<section class="section">
  <div class="wrap stack-lg">
    <div class="center stack"><p class="eyebrow">Over 60 clubs &amp; groups</p><h2 class="h2">A week at SunRiver Firelight</h2><hr class="rule center"></div>
    <div class="week">%s</div>
  </div>
</section>
<section class="section sand">
  <div class="wrap stack-lg">
    <div class="center stack"><h2 class="display">Amenities</h2><hr class="rule center"></div>
    %s
  </div>
</section>
%s
<section class="section">
  <div class="wrap split">
    <div class="stack"><p class="eyebrow">Phase 1 &amp; 2</p><h2 class="display">Phase 1 &amp; 2 homesites</h2><hr class="rule">
      <p class="lede">Choose your homesite and build the home instead of just buying it. A sales agent can walk you through what is available today.</p>
      <div class="btn-row">%s</div></div>
    <a class="photo shadow" href="%s" data-lightbox>%s</a>
  </div>
</section>
<section class="section sand">
  <div class="wrap stack-lg">
    <div class="center stack"><h2 class="display">Homes</h2><hr class="rule center"></div>
    <div class="grid cols-3 homes-trio">
      <div class="photo ratio-34 shadow">%s</div>
      <div class="photo ratio-34 shadow">%s</div>
      <div class="stack"><p class="eyebrow">Featured floor plan</p>%s<div class="btn-row">%s</div></div>
    </div>
  </div>
</section>
%s
%s'''
    fl_args = (img(V("badge.3uv840yemxfy7.png"), "SunRiver Firelight badge"),
         band(V("clubhouse-rendering.1ka003naw87xl.jpg"), "Rendering of the SunRiver Firelight Clubhouse"), mix_html, btn("Contact Sales Today", "/contact-us"),
         band(V("grand-view.0qm1t8yvr616g.png"), "Grand view of SunRiver Firelight and the surrounding red rock country"),
         fl_clubs_html, week_html, fl_amen_html,
         banner("Phase 1 &amp; 2 homesites, <strong>March 2026</strong>", V("homesites-aerial.0o-k9ic3-z5oy.jpg"), tall=True),
         btn("Contact a Sales Agent Today", "/contact-us"), V("site-map.0x3u4v7ysjd38.jpg"), img(V("site-map.0x3u4v7ysjd38.jpg"), "Site map of SunRiver Firelight Phase 1 and 2 homesites, model homes and Clubhouse"),
         img(V("couple-couch.00eu4vj9i0gdx.jpg"), "SunRiver members relaxing at home"), img(V("couple-front.24z3-z26uive0.jpg"), "SunRiver members in front of their SunRiver Firelight home"),
         plan_card(ev), btn("Explore More Plans", "/floor-plans", "blue-btn"),
         banner("Looking for something <strong>more immediate?</strong>", V("parade-home.05ayhbavvyl2k.jpg"), btn("Explore Homes For Sale", "/homes-for-sale"), True))
    add("/sunriver-firelight-v2", "SunRiver Firelight", "SunRiver Firelight in Toquerville, Utah: SunRiver's newest 55+ community puts Zion National Park in your backyard.", "life",
        fl_tpl % ((photo_hero("Explore our newest community", "SunRiver's newest community puts Zion in your backyard.", "", V("hero.2h_vl62bxoy8t.jpg"), "SunRiver Firelight homes with red rock mountains behind", btn("Talk with an Agent", "/contact-us")),)
                  + fl_args + (chat_section(),)))

    # The Microsoft Ads landing page, /firelight-bing, is built with the live SunRiver Firelight page (pages_cms.build_firelight).

    # ============================================================== ST. GEORGE
    stg_amen = [("Golf Course", "Our 18-hole championship course is just a golf cart ride away."), ("Fitness", "A fully stocked fitness center and fitness classes free to members."),
                ("Swimming", "An indoor lap pool plus an outdoor swimming pool and spa."), ("Pickleball", "14 pickleball courts and a thriving club. Come play with us."),
                ("Restaurant", "Guru's Sports Bar and Grill, one of St. George's best dining options."), ("Dog Park", "A place for your four-legged friends to play. SunRiver loves pets."),
                ("Lawn Bowling", "A large lawn bowling field for enthusiasts and first-timers."), ("Trailhead", "A trail that runs from SunRiver throughout sunny St. George."),
                ("Pottery", "A big pottery and lapidary studio next to the woodworking shop."), ("Woodworking", "A full service woodworking studio. Come get your hands dirty."),
                ("Tennis", "Multiple tennis courts next to the pickleball courts."), ("Walking Paths", "Convenient walking loops scattered throughout the community."),
                ("Horseshoes", "Plenty of space for a friendly game of horseshoes."), ("Pool Room", "Play a few rounds in the community center pool room."),
                ("Basketball", "A half court for when you're ready to work up a sweat.")]
    stg_amen_html = "".join('<div class="star-item"><h3>%s</h3><p>%s</p></div>' % x for x in stg_amen)
    peek = [(V("cc-exterior.0ufveyw_xw2e8.jpg"), "Community center exterior"), (V("cc-hallway.1q5jw6mq4fj0s.jpg"), "Community center hallway"),
            (V("cc-dining.3xb8l1r1bvj23.jpg"), "Community center dining area"), (V("cc-billiards.1qmjemn1vq503.jpg"), "Community center billiards room")]
    peek_html = "".join(photo(p, a, "") for p, a in peek)
    stg_clubs = [("Pottery Club", "Have you ever tried pottery? You need the tools, we've got them.", V("club-pottery.3b4_sjk07gaqp.jpg")),
                 ("Bicycle Club", "Get that helmet on and hit the road. Our bicycle club rides all over Southern Utah.", V("club-bicycle.1zgkikb7b_8hu.jpg")),
                 ("Motorcycle Club", "Rev the engine and hit the highway with riders who know every back road.", V("club-motorcycle.41yxh2688w-4s.jpg")),
                 ("Woodworking Club", "There's something calming about turning organic wood into something you made.", V("club-woodworking.0nsogau55dg0-.jpg")),
                 ("Golf Club", "For gentlemen and ladies alike, golf is best as a social game. Hit the links with us.", V("club-golf.0mu0lz830f8ds.jpg"))]
    stg_clubs_html = "".join('<div class="photo-card">%s<h3>%s</h3><p>%s</p></div>' % (photo(p, t), t, d) for t, d, p in stg_clubs)
    resale = lambda name: '''<section class="section">
  <div class="wrap narrow center stack">
    <h2 class="display">Looking for a new <span class="yellow">SunRiver home?</span></h2><hr class="rule center">
    <p class="lede">New home sales are now focused at SunRiver Firelight in Toquerville. Member resales in %s appear on our Homes for Sale page as they become available.</p>
    <div class="btn-row" style="justify-content:center">%s%s</div>
  </div>
</section>''' % (name, btn("Explore SunRiver Firelight", "/sunriver-firelight"), btn("Homes for Sale", "/homes-for-sale", "blue-btn"))
    add("/st-george", "SunRiver St. George", "SunRiver St. George, the original 55+ active adult community from SunRiver Communities, established in 1998.", "life", '''
%s
<section class="section">
  <div class="wrap narrow center stack">
    <p class="eyebrow">Our First Community</p>
    <h2 class="display">SunRiver St. George</h2>
    <hr class="rule center">
    <p class="lede">Established in 1998 and nearing completion, SunRiver St. George is the original SunRiver community. With a 35,000+ sq ft community center, an 18-hole championship golf course, a restaurant and over 60 clubs and social groups, it has become a thriving community that embodies resort-style, active adult living. SunRiver members have access to all of it, along with the friendships and quality of life that come with it.</p>
  </div>
</section>
<section class="section sand">
  <div class="wrap stack-lg">
    <div class="center stack"><h2 class="display">An amenity <span class="yellow">for everyone</span></h2><hr class="rule center"></div>
    <div class="star-grid">%s</div>
  </div>
</section>
<section class="section">
  <div class="wrap stack-lg">
    <div class="center stack"><h2 class="h2">A peek inside the Community Center</h2><hr class="rule center"></div>
    <div class="gallery">%s</div>
  </div>
</section>
<section class="section sand">
  <div class="wrap stack-lg">
    <div class="center stack"><h2 class="display">The right club <span class="yellow">for you!</span></h2><hr class="rule center"></div>
    <div class="grid cols-3">%s</div>
  </div>
</section>
%s
%s''' % (photo_hero("SunRiver St. George", "Where it all started.", "The original SunRiver community, established in 1998.", V("cc-exterior.0ufveyw_xw2e8.jpg"), "The SunRiver St. George community center"),
         stg_amen_html, peek_html, stg_clubs_html, resale("SunRiver St. George"), chat_section()))

    # ============================================================== VILLAS
    vil_amen = [("Club House", "Separate from SunRiver St. George, the 5,000 sq ft clubhouse is the private center of the SunRiver Villas community."),
                ("Lap Pool", "Just outside the clubhouse, the lap pool is ideal for staying active, cooling off and relaxing in the St. George sun."),
                ("Fitness Center", "The clubhouse includes an exclusive, state-of-the-art fitness center."),
                ("Pickleball", "SunRiver Villas has two pickleball courts of its own, right next to the clubhouse."),
                ("Golf Course", "SunRiver's 18-hole championship golf course is a short cart ride away."),
                ("Test Kitchen", "Host large meals, cooking demonstrations, classes and other culinary get-togethers.")]
    vil_amen_html = "".join('<div class="star-item"><h3>%s</h3><p>%s</p></div>' % x for x in vil_amen)
    vil_clubs = ["<strong>Bike Club.</strong> Ready to get back on the bike and enjoy the scenery? Join the bike club.",
                 "<strong>Horseshoes.</strong> A horseshoe area to play with your friends.",
                 "<strong>Bocce Ball.</strong> Haven't tried bocce? Come learn the sport first played in ancient Rome.",
                 "<strong>Dog Park.</strong> A place for your four-legged friends to play.",
                 "<strong>Yoga Club.</strong> Find your practice with the help of the yoga club."]
    add("/villas", "SunRiver Villas", "SunRiver Villas: luxury patio homes with a private clubhouse, lap pool, fitness center and test kitchen in St. George, Utah.", "life", '''
%s
<section class="section">
  <div class="wrap narrow center stack">
    <p class="eyebrow">The Simple Life</p>
    <h2 class="display">SunRiver Villas</h2>
    <hr class="rule center">
    <p class="lede">The second development of SunRiver Communities, SunRiver Villas is luxury simplified. This community of luxury patio homes is smaller and more exclusive, with a modern community center, a lap pool, fitness center, test kitchen and computer center, plus access to SunRiver's 18-hole championship golf course. Just turn the key and you're home.</p>
  </div>
</section>
<section class="section sand">
  <div class="wrap stack-lg">
    <div class="center stack"><h2 class="display">An amenity <span class="yellow">for everyone</span></h2><hr class="rule center"></div>
    <div class="star-grid">%s</div>
    <div class="grid cols-3">%s%s%s</div>
  </div>
</section>
<section class="section">
  <div class="wrap split">
    <div class="stack">
      <h2 class="display">A community that loves to <span class="yellow">get together</span></h2><hr class="rule">
      <p class="lede">From live concerts at the community center to clubs for nearly every interest, the SunRiver Villas keep the calendar full.</p>
      %s
    </div>
    <div class="grid cols-2"><div class="photo ratio-34 shadow">%s</div><div class="photo ratio-34 shadow">%s</div></div>
  </div>
</section>
%s
%s''' % (photo_hero("SunRiver Villas", "The simple life, done well.", "Luxury patio homes with a private clubhouse in St. George.", V("hero-golf-cart.0rtq3isd-80lt.jpg"), "A smiling couple riding in a golf cart at SunRiver Villas"),
         vil_amen_html, photo(V("cc-1.1p47nj6_u330q.jpg"), "SunRiver Villas clubhouse"), photo(V("cc-2.0j4sw-9f5al96.jpg"), "SunRiver Villas clubhouse"), photo(V("cc-3.14i3w90tvu8ut.jpg"), "SunRiver Villas clubhouse"),
         star_list(vil_clubs), img(V("concert.3jd7d6v9e7cyc.jpg"), "Live concert at SunRiver Villas"), img(V("yoga-sunset.43efwz95kg7zl.jpg"), "SunRiver members practicing yoga at sunset"),
         resale("the SunRiver Villas").replace('class="section"', 'class="section sand"', 1), chat_section()))

    # ============================================================== CONTACT
    team = [("Dalan Madsen", "Broker / Sales Manager", "dalan@sunriver.com", "(435) 229-5023", V("dalan.0fx0mplw8vyem.jpg")),
            ("Andrea Nicely", "REALTOR&reg;", "andrea@sunriver.com", "(435) 668-8212", V("andrea.36c3xzauk54-3.jpg")),
            ("Marlo Rossner", "REALTOR&reg;", "leimomir@hotmail.com", "(435) 669-2667", V("marlo.2iuy1abjtkppc.jpg")),
            ("Paul Warburton", "REALTOR&reg;", "paulw@sunriver.com", "(435) 669-5939", V("paul.2wxmecg-jx8o7.jpg"))]
    tel = lambda t: "tel:+1" + "".join(ch for ch in t if ch.isdigit())
    team_html = "".join('<div class="person">%s<p class="role">%s</p><h3>%s</h3><p><a href="mailto:%s">%s</a><br>M: <a href="%s">%s</a></p></div>' % (
        photo(p, "Portrait of %s" % n, ""), r, n, e, e, tel(t), t) for n, r, e, t, p in team)
    add("/contact-us", "Contact Us", "Contact the SunRiver Firelight sales team in Toquerville, Utah. Sales Center (435) 688-1000.", "visit", ('''
%s
<section class="section">
  <div class="wrap split" style="align-items:start">
    <div class="stack-lg">
      <div class="stack"><h2 class="display">Let's <span class="yellow">talk.</span></h2><hr class="rule"><p class="lede">Fill out the form and a representative from SunRiver Communities will respond as soon as possible. Or email us at <a href="mailto:info@sunriver.com">info@sunriver.com</a>.</p></div>
      <div class="office"><h3>SunRiver Firelight Sales Center</h3><p>182 Cottonwood Dr<br>Toquerville, UT 84774<br><a href="%s">%s</a></p><p>Mon to Fri 9am to 5pm<br>Sat 10am to 5pm<br>Sun 11am to 5pm</p>
        <div class="office-map"><iframe src="https://www.google.com/maps?q=SunRiver+Firelight,+182+Cottonwood+Dr,+Toquerville,+UT&amp;output=embed" title="Map of the SunRiver Firelight Sales Center, 182 Cottonwood Dr, Toquerville, UT" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe></div>
        <p><a href="https://maps.app.goo.gl/8CTnfVZXjMTns7vCA" target="_blank" rel="noopener">View on Google Maps</a></p></div>
    </div>
    <form class="chat-form light" %s novalidate aria-label="Contact form">
      <div class="row">
        <div><label for="c-first">First Name</label><input id="c-first" name="firstname" type="text" autocomplete="given-name" required></div>
        <div><label for="c-last">Last Name</label><input id="c-last" name="lastname" type="text" autocomplete="family-name" required></div>
      </div>
      <div><label for="c-phone">Phone Number</label><input id="c-phone" name="phone" type="tel" autocomplete="tel" required></div>
      <div class="text-consent">
        <label class="one-check"><input type="checkbox" name="text_consent" value="true" data-hs-bool>Can we text you?</label>
        <p class="consent">By submitting this form and checking this box, you consent to receive property updates, appointment reminders, and customer care text messages from SunRiver Communities at the number provided, including messages sent by autodialer. Consent is not a condition of purchase. Msg &amp; data rates may apply. Message frequency varies. Reply STOP to unsubscribe or HELP for assistance. <a href="/privacy-policy">Privacy Policy &amp; SMS Terms</a></p>
      </div>
      <div><label for="c-email">Email Address</label><input id="c-email" name="email" type="email" autocomplete="email" required></div>
      <fieldset><legend>What are you interested in?</legend><div class="checks">
        <label><input type="checkbox" name="interested_in_form___website" value="Living In A SunRiver Community">Living In A SunRiver Community</label>
        <label><input type="checkbox" name="interested_in_form___website" value="Learning more about the SunRiver lifestyle">Learning more about the SunRiver lifestyle</label>
        <label><input type="checkbox" name="interested_in_form___website" value="Business Inquiries">Business Inquiries</label>
        <label><input type="checkbox" name="interested_in_form___website" value="Working At SunRiver">Working At SunRiver</label>
        <label><input type="checkbox" name="interested_in_form___website" value="Learning more about lending">Learning more about lending</label>
        <label><input type="checkbox" name="interested_in_form___website" value="Talking to an agent about a home">Talking to an agent about a home</label>
        <label><input type="checkbox" name="interested_in_form___website" value="SunRiver Firelight | Toquerville, UT">SunRiver Firelight | Toquerville, UT</label>
        <label><input type="checkbox" name="interested_in_form___website" value="Something Else">Something Else</label>
      </div></fieldset>
      <div><label for="c-msg">Message</label><textarea id="c-msg" name="message"></textarea></div>
      <input type="hidden" name="lead_source" value="Website">
      %s
      <p class="consent">By clicking "Submit", I authorize SunRiver to contact me about this request via the contact information I provide. I understand calls or texts may use automated technology. I can opt out at any time on the SunRiver website or by unsubscribing. This consent is not required to complete my request.</p>
      <button class="btn" type="submit">Submit</button>
      <p class="form-note" role="status" hidden style="color:var(--sunriver-blue)"></p>
    </form>
  </div>
</section>
<!--visit-map-->
<section class="section sand" id="team">
  <div class="wrap stack-lg">
    <div class="center stack"><h2 class="display">Meet the <span class="yellow">team</span></h2><hr class="rule center"></div>
    <div class="team-grid">%s</div>
  </div>
</section>''' % (full_hero("Contact Us", "", src=V("hero.2wct_5z-9ksc6.jpg"), alt="",
                   cta='<a class="hero-phone" href="%s">Sales Center %s</a>' % (PHONE_TEL, PHONE)), PHONE_TEL, PHONE, hs_attrs("contact"), HONEYPOT, team_html)).replace("<!--visit-map-->", visit_map()))

    # ============================================================== PREVIOUS COMMUNITIES
    # Clark, Nov 2026: Contact Us shows only the SunRiver Firelight sales office. The St. George sales office and the two
    # HOA contacts that used to sit beside it live here, linked from the footer as "Previous Community Information".
    # Each community is a card with its own logo (Clark's files, Nov 2026); the St. George sales office sits below them.
    add("/previous-communities", "Previous Community Information", "Contact information for SunRiver St. George and SunRiver Villas in St. George, Utah.", "", '''
%s
<section class="section">
  <div class="wrap stack-lg">
    <div class="stack"><h2 class="display">SunRiver St. George and <span class="yellow">SunRiver Villas</span></h2><hr class="rule"><p class="lede">Contact information for our previous communities in St. George, Utah. Looking for SunRiver Firelight? <a href="/contact-us">Contact the sales office</a>.</p></div>
    <div class="prev-offices">
      <article class="prev-card">
        <div class="prev-logo">%s</div>
        <div class="office"><h3>SunRiver St. George HOA</h3><p>4275 Country Club Drive<br>St. George, UT 84790<br>(435) 287-3061<br><a href="https://pmprollc.com">pmprollc.com</a></p></div>
      </article>
      <article class="prev-card">
        <div class="prev-logo">%s</div>
        <div class="office"><h3>SunRiver Villas HOA</h3><p>1404 W Sun River Pkwy, Suite #250<br>St. George, UT 84790<br>(435) 773-6456<br><a href="http://www.swmlife.com">swmlife.com</a></p></div>
      </article>
    </div>
    <div class="office prev-sales"><h3>SunRiver Communities Sales Office</h3><p>1404 W Sun River Pkwy, Suite #200<br>St. George, UT 84790</p><p>Mon to Fri 9am to 5pm<br>Sat and Sun closed</p></div>
  </div>
</section>''' % (full_hero("Previous Community Information", src="/assets/img/previous-communities-hero.webp", alt="", pos="50% 38%"),
                   img("/assets/img/prev/sunriver-st-george.webp", "SunRiver St. George logo", sizes="(max-width: 700px) 60vw, 300px"),
                   img("/assets/img/prev/sunriver-villas.webp", "SunRiver Villas logo", sizes="(max-width: 700px) 60vw, 300px")))

    # ============================================================== FOUNDERS CLUB
    add("/founders-club", "Founders Club", "Join the SunRiver Firelight Founders Club: two years of HOA dues paid by SunRiver and first pick of premium homesites for the first 74 homeowners.", "visit", '''
%s
<section class="section">
  <div class="wrap narrow center stack">
    <p class="lede">As a Founder, you're not just buying a home, you're becoming part of SunRiver Firelight's future. Your energy and community spirit will make this an amazing place to live.</p>
  </div>
</section>
<section class="section sand">
  <div class="wrap stack-lg">
    <div class="center stack"><h2 class="display">Founders Club <span class="yellow">exclusives</span></h2><hr class="rule center"><p class="lede">Be among the first 74 founding families to start the community.</p></div>
    <div class="star-grid cols-3">
      <div class="star-item"><h3>SunRiver pays your HOA dues for 2 full years</h3><p>An exclusive benefit for those who help launch the SunRiver Firelight community.</p></div>
      <div class="star-item"><h3>First pick of premium homesites</h3><p>The best locations, close to where the future community amenities will be.</p></div>
      <div class="star-item"><h3>Largest homesites available</h3><p>Secure the most desirable properties in the community.</p></div>
    </div>
  </div>
</section>
<section class="section deep-bg">
  <div class="wrap narrow center stack">
    <h2 class="display">Be a Founding Member and enjoy <span class="yellow">two years of no HOA payments</span></h2><hr class="rule center">
    <p class="lede">Two full years of HOA dues paid by SunRiver is our way of thanking you for being part of the beginning.</p>
    <div class="btn-row" style="justify-content:center">%s</div>
  </div>
</section>
<section class="section">
  <div class="wrap split">
    <div class="grid cols-2"><div class="photo ratio-34 shadow">%s</div><div class="photo ratio-34 shadow">%s</div></div>
    <div class="stack">
      <h2 class="display">Shape the <span class="yellow">community</span></h2><hr class="rule">
      <p class="lede">As a founding member, you'll help define the clubs and groups that matter to you, influence community programming and the social calendar, build lasting friendships with fellow SunRiver members, and shape the culture of SunRiver Firelight from day one.</p>
      <h3 class="h3">Why SunRiver Firelight? Why now?</h3>
      %s
      <div class="btn-row">%s</div>
    </div>
  </div>
</section>
%s
<section class="section tight"><div class="wrap"><p class="note center">Founders Club benefits apply to the first 74 lots within the SunRiver Firelight community. Ask a sales agent for full details.</p></div></section>
%s''' % (full_hero("Be part of history at SunRiver Firelight", "Your exclusive invitation to shape Southern Utah's newest 55+ community.", "SunRiver Firelight Founders Club",
                   V("hero-biking.2u6pg0mr8v0zj.jpg"), "SunRiver members biking near SunRiver Firelight", btn("Contact a Sales Agent", "/contact-us"),
                   extra='<div class="fh-badge">%s</div>' % img(FOUNDERS_BADGE, "SunRiver Firelight Founders Club badge", loading="eager")), btn("Contact a Sales Agent Today", "/contact-us"),
         img(V("pickleball.2djjcxkbj1i0d.jpg"), "Two SunRiver members playing pickleball"), img(V("hike.07ka4q1elcjrm.jpg"), "Two SunRiver members resting on red rocks"),
         star_list(["<strong>A track record since 1998.</strong> SunRiver has built and sold over 2,500 homes across Southern Utah.",
                    "<strong>A growing 55+ destination.</strong> Southern Utah is one of the most sought-after places to live your greatest chapter.",
                    "<strong>Near Zion National Park.</strong> World-class recreation 31 minutes from home."]),
         btn("Let's Talk", "/contact-us"), band(V("neighborhood-walk.2u4xr239zlka_.jpg"), "SunRiver members walking through the neighborhood"), chat_section(hs="founders")))

    # ============================================================== DISCOVERY VILLAS
    dv_logo = '<img class="dv-logo" src="/assets/img/dv-logo.svg" alt="Discovery Villas" width="285" height="112">'

    # The three places and what to do there are the old page's. The drive times are the ones this site already states
    # (Zion's Springdale entrance 31 min, St. George 24 min, Cedar City 35 min per Clark), not the old page's "25 min" for all three.
    dests = [("Cedar City", "35 min", "dv-cedar-city", "A forest lake in the mountains near Cedar City", " dark",
              ["Ski at Brian Head Resort", "Catch a show at Utah Shakespeare Festival", "Take a hike at Cedar Breaks National Monument"]),
             ("Springdale", "31 min", "dv-springdale", "The sun over the cliffs above Springdale", "",
              ["Explore Zion Canyon", "Walk the Art and Shop Corridor", "Relax at George Barker River Park"]),
             ("St. George", "24 min", "dv-st-george", "Red rock cliffs near St. George", "",
              ["Experience Broadway at Tuacahn Amphitheatre", "Explore Snow Canyon State Park", "Play in the water at Sand Hollow State Park"])]

    # Clark's redesign, Nov 2026 (his own mockup): a dark band with the headline, the photo with the offer and logo
    # cards on it, six villa photos, "a day in the life" as a strip of shaped photos with a guest quote, the Clubhouse
    # rendering with a link to the progress photos, and the request form on a blurred photo at the bottom. Every
    # "Request your stay" button opens that same form in a popup (site.js "Discovery Villas popup"); there is no
    # separate booking page any more.
    X = '<svg viewBox="0 0 16 16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M3.5 3.5l9 9M12.5 3.5l-9 9"/></svg>'
    dvn_offer = "Stay in a designer-furnished villa at SunRiver Firelight and make the community your basecamp. Tour the model homes, walk the neighborhood and see what a regular Tuesday looks like."
    dvn_shots = [("/assets/img/dv/villas-street.webp", "The Discovery Villas street at SunRiver Firelight from the air, with the mesas beyond"),
                 ("/assets/img/lp/dv-exterior.webp", "A Discovery Villa at SunRiver Firelight from the street"),
                 ("/assets/img/lp/dv-great-room.webp", "The great room and kitchen of a Discovery Villa"),
                 ("/assets/img/lp/dv-kitchen.webp", "The kitchen and dining area of a Discovery Villa"),
                 ("/assets/img/lp/dv-bedroom.webp", "A bedroom in a Discovery Villa"),
                 (FG("dv-firepit"), "SunRiver members around the fire pit at the Discovery Villas")]
    dvn_grid = "".join('<a class="dvn-shot" href="%s" data-lightbox>%s</a>' % (src, img(src, alt, sizes="(max-width: 700px) 50vw, 340px")) for src, alt in dvn_shots)

    def tile(shape, src, alt, caption, pos=""):
        pic = img(src, alt, attrs='style="object-position:%s"' % pos if pos else "", sizes="440px") if src else '<span class="dvn-need">[PENDING]<br>photo needed</span>'
        return '<figure class="dvn-tile dvn-%s%s">%s<figcaption>%s</figcaption></figure>' % (shape, "" if src else " is-empty", pic, caption)
    quote = '''<div class="dvn-stack">
      <figure class="dvn-tile dvn-oval">%s</figure>
      <blockquote class="dvn-quote"><p>The Discovery Villas were a great way for us to get to know SunRiver's newest community in Toquerville, UT.</p>
        <footer><img class="dvn-face" src="/assets/img/dv/guest.webp" alt="" width="40" height="40" loading="lazy" decoding="async"><span><strong>Rob L.</strong>Stayed at a Discovery Villa</span></footer></blockquote>
    </div>''' % img("/assets/img/dv/pickleball.webp", "Four SunRiver members talking and laughing beside the pickleball courts", sizes="320px")
    dvn_reel = (tile("round", "/assets/img/dv/fitness.webp", "Two SunRiver members at the exercise machines in a fitness center", "Fitness center<small>Coming spring 2027</small>", "18% 50%")
                + tile("tall", "/assets/img/dv/walk.webp", "A couple walking their dog along a tree-lined sidewalk", "A walk down main street")
                + tile("tall", FG("lo-couple"), "SunRiver members on a mountain bike ride", "Mountain bike ride")
                + quote
                + tile("tall", "/assets/img/dv/sxs.webp", "A side-by-side crossing a stream on a red dirt trail near Toquerville", "SXS ride in Toquerville", "45% 40%"))
    # progress photos: the button opens the first, the rest follow in the same popup (site.js lightbox sets)
    progress = [("/assets/img/dv/progress-1.webp", "Drone view of the Clubhouse under construction, with the pickleball courts beside it and the mountains behind"),
                ("/assets/img/dv/progress-2.webp", "Drone view from directly above the Clubhouse site and its four pickleball courts")]
    dvn_progress = '<a class="btn" href="%s" data-lightbox data-alt="%s">See progress photos</a>' % progress[0] + "".join(
        '<a href="%s" data-lightbox data-alt="%s" hidden></a>' % p for p in progress[1:])
    order = {"Springdale": 0, "St. George": 1, "Cedar City": 2}
    dvn_near = "".join('''<article class="dvn-place"><div class="dvn-place-photo">%s<span class="dvn-mins"><b>%s</b> drive</span></div><h3>%s</h3><ul>%s</ul></article>''' % (
        img("/assets/img/lp/%s.webp" % f, alt, sizes="(max-width: 860px) 100vw, 330px"), mins, name, "".join("<li>%s</li>" % x for x in todo))
        for name, mins, f, alt, tone, todo in sorted(dests, key=lambda d: order[d[0]]))
    # Pets: the Discovery Villas are not pet friendly (Clark, Nov 30 2026; for one day before that the answer said pets were
    # welcome on request). The fine print under each form says so too.
    # Questions and answers are Clark's (Nov 29 2026). The drive times are the ones the rest of the site uses, which he
    # confirmed (groceries about 5 min, St. George 24, Zion 31), and the $399 rate is for two guests ("dual occupancy").
    # The booking link opens the popup on this page.
    # Who can stay (Clark, Dec 22 2026): one guest must be 55 or older and nobody under 18 can stay. It is said in
    # three places on each page: this question, the line under the Guests field (lib.dv_book_form) and the fine print.
    DV_AGES = "At least one guest must be 55 or older, and all guests must be 18 or older."
    dvn_faqs = [("Does the home come fully furnished?", "Yes. Every Discovery Villa is fully furnished, and the kitchen is stocked with everything you need to cook. Just bring your personal belongings and a spirit of adventure."),
                ("Which floor plan is the Discovery Villa?", 'Every Discovery Villa is our Hamlet floor plan, so your stay doubles as a test drive of a home you can buy. <a href="/floor-plans/hamlet">See the Hamlet floor plan</a>.'),
                ("Can I use the garage?", "Yes. The one-car garage is yours during your stay. The two-car garage is reserved for SunRiver Firelight use."),
                ("How far are groceries and restaurants?", "Davis Food and Drug is about 5 minutes away for groceries. Hurricane has plenty of restaurants about 12 minutes out, and St. George has even more just 24 minutes away."),
                ("What does a stay cost?", "$399 covers your full stay for two guests, tax included: three days and two nights in a furnished SunRiver Firelight home."),
                ("Who can stay?", DV_AGES),
                ("How many guests can stay?", "Up to four guests. The $399 rate is based on two guests."),
                ("Are pets allowed?", "No. The Discovery Villas are not pet friendly."),
                ("When are check-in and check-out?", "Check-in is 3 p.m. Check-out is 11 a.m."),
                ("How do I book?", 'Call <a href="%s">%s</a> or <a href="/discovery-villas?book=1" data-dv-book>request your stay here</a>.' % (PHONE_TEL, PHONE)),
                ("Will I have to sit through a sales pitch?", "No. There is no sales pitch. This is your time to live here, not listen to us."),
                ("What if I need to cancel?", 'Just call us at <a href="%s">%s</a> at least 48 hours before check-in.' % (PHONE_TEL, PHONE)),
                ("What is there to do nearby?", "Zion National Park is 31 minutes away, with trails, reservoirs, and golf even closer.")]
    # End of Year Special (Clark, Dec 2 2026, from the sales email): three days and two nights for $149 instead of $399
    # when the stay is requested by December 31st 2026; the regular price is back on January 1st. It shows on the main
    # Discovery Villas page only: the Meta landing page keeps the regular price until its ads change.
    # How it switches back: every piece of the special carries data-dv-sp and sits beside its regular twin, which
    # carries data-dv-reg and starts hidden. A short script at the foot of the page swaps them from midnight on
    # January 1st, Utah time, so the page is right even if the site has not been rebuilt. Any build from that day on
    # leaves the special out altogether. To end it early, set DV_SPECIAL to None. Requests sent while it runs are
    # tagged for the sales agents (the hidden data-hs-flag field in the form; see the Forms block in site.js).
    sp = dv_special()   # defined in lib.py, shared with the homepage banner

    def either(special, regular, tag="p", cls=""):
        """A piece of the page in both versions: the special shows now, the regular one takes over on January 1st."""
        c = ' class="%s"' % cls if cls else ""
        if not sp:
            return "<%s%s>%s</%s>" % (tag, c, regular, tag)
        return "<%s%s data-dv-sp>%s</%s><%s%s data-dv-reg hidden>%s</%s>" % (tag, c, special, tag, tag, c, regular, tag)

    dvn_special_answers = {
        "What does a stay cost?": "$149 with our End of Year Special when you book before December 31st 2026 (regularly $399). It covers your full stay for two guests, tax included: three days and two nights in a furnished SunRiver Firelight home.",
        "How many guests can stay?": "Up to four guests. The $149 End of Year Special rate is based on two guests.",
    } if sp else {}
    dvn_faq = "".join(faq(q, either(dvn_special_answers[q], a) if q in dvn_special_answers else "<p>%s</p>" % a) for q, a in dvn_faqs)
    DVN_FINE_REGULAR = "Introductory rate of $399 includes state and local taxes for dual occupancy. " + DV_AGES + " No pets allowed."
    dvn_fine = either("%(name)s rate of %(price)s includes state and local taxes for dual occupancy. %(deadline)s. " % sp + DV_AGES + " No pets allowed." if sp else "",
                      DVN_FINE_REGULAR, cls="dvn-fine")

    def dv_summary(deal):
        """The pitch beside the booking form. deal is the special offer to show, or None for the regular $399."""
        one = lambda special, regular, tag="p", cls="": either(special, regular, tag, cls) if deal else "<%s%s>%s</%s>" % (tag, ' class="%s"' % cls if cls else "", regular, tag)
        return '''%s
      <h2>Three days.<br> Two nights.<br> %s</h2>%s
      <p>%s</p>
      <ul class="dvn-list">
        <li>A designer-furnished villa, right in the community</li>
        <li>Time to tour the model homes at your own pace</li>
        <li>Zion National Park 31 minutes away</li>
      </ul>
      <p class="dvn-call">Rather talk it through? Call <a href="%s">%s</a></p>
      %s''' % (
            one(deal["name"] if deal else "", "Discovery Villas", cls="dvn-eyebrow"),
            ('<span class="dvn-deal" data-dv-sp><s>%(was)s</s> <span>%(price)s.</span></span><span data-dv-reg hidden>$399.</span>' % deal) if deal else "<span>$399.</span>",
            '\n      <p class="dvn-deadline" data-dv-sp>%s</p>' % deal["deadline"] if deal else "",
            dvn_offer, PHONE_TEL, PHONE, dvn_fine if deal else '<p class="dvn-fine">%s</p>' % DVN_FINE_REGULAR)

    dvn_summary = dv_summary(sp)
    dv_modal_tail = "Tell us when you would like to come and we will be in touch to confirm."

    add("/discovery-villas", "Discovery Villas", ("Spend three days and two nights in a designer-furnished villa at SunRiver Firelight. End of Year Special: $149 when you book before December 31st 2026." if sp
         else "Spend three days and two nights in a designer-furnished villa at SunRiver Firelight. Tour the homes for $399."), "visit-overlay", '''
<section class="dvn-top">
  <div class="wrap"><div class="dvn-title"><h1>Consider it <span>Undercover</span> Research</h1><p>Discovery Villas</p></div>%s</div>
</section>
<section class="dvn-hero">
  %s
  <div class="wrap dvn-cards">
    <div class="dvn-card dvn-offer%s">%s
      <p class="dvn-nights">3 Days<br>2 Nights</p>
      %s%s
      <p class="dvn-blurb">%s</p>
      <button type="button" class="btn" data-dv-book>Request your stay today!</button>
    </div>
    <div class="dvn-card dvn-brand">
      %s
      <a class="dvn-phone" href="%s">Call us at %s</a>
    </div>
  </div>
</section>
<section class="dvn-gallery">
  <div class="wrap">
    <h2>Explore your new home for the weekend!</h2>
    <div class="dvn-grid">%s</div>
  </div>
</section>
<section class="dvn-day">
  <div class="wrap dvn-day-head">
    <div><p class="dvn-eyebrow">Discovery Villas</p><h2>A day in the life at SunRiver Firelight</h2></div>
    <button type="button" class="btn" data-dv-book>Reserve your stay today!</button>
  </div>
  <div class="dvn-reel" tabindex="0" aria-label="A day in the life at SunRiver Firelight, in photos"><div class="dvn-track">%s</div></div>
</section>
<section class="dvn-near">
  <div class="wrap">
    <div class="dvn-near-head"><p class="dvn-eyebrow">From your basecamp</p><h2>Close to everything that makes Southern Utah special</h2></div>
    <div class="dvn-near-grid">%s</div>
  </div>
</section>
<section class="dvn-faq" id="faq">
  <div class="wrap dvn-faq-grid">
    <div class="dvn-faq-head">
      <p class="dvn-eyebrow">Good to know</p>
      <h2>Your questions, answered</h2>
      <button type="button" class="btn" data-dv-book>Request your stay today!</button>
    </div>
    <div class="dvn-faq-list">%s</div>
  </div>
</section>
<section class="dvn-club">
  %s
  <div class="wrap"><div class="dvn-club-card"><p><strong>Phase 1 of the Clubhouse will be completed in spring 2027.</strong> It will bring a fitness center, social gathering rooms, auxiliary fitness rooms, a lap pool and four pickleball courts.</p><div class="dvn-progress">%s</div></div></div>
</section>
<section class="dvn-book" id="book">
  <div class="dvn-book-bg" aria-hidden="true">%s</div>
  <div class="wrap dvn-book-grid">
    <div class="dvn-summary">%s</div>
    %s
  </div>
</section>
<div class="dvn-modal" id="dv-book-modal" role="dialog" aria-modal="true" aria-labelledby="dv-book-title" hidden>
  <div class="dvn-modal-box">
    <button type="button" class="dvn-modal-x" aria-label="Close">%s</button>
    <p class="dvn-eyebrow">Discovery Villas</p>
    <h2 id="dv-book-title">Request your stay</h2>
    %s
    %s
    %s
  </div>
</div>%s''' % ('\n    <p class="dvn-special" data-dv-sp><button type="button" data-dv-book><b>%(name)s</b><span>3 days, 2 nights for <s>%(was)s</s> <strong>%(price)s</strong></span><i>%(deadline)s</i></button></p>' % sp if sp else "",
         img("/assets/img/dv/hero.webp", "A couple relaxing on the sofa with their dog in a designer-furnished living room", "dvn-hero-img", "eager", priority=True),
         " has-deal" if sp else "", '\n      <p class="dvn-tag" data-dv-sp>%s</p>' % sp["name"] if sp else "",
         either('<s>%(was)s</s> <b>%(price)s</b>' % sp if sp else "", "$399", cls="dvn-price"),
         '\n      <p class="dvn-deadline" data-dv-sp>%s</p>' % sp["deadline"] if sp else "",
         dvn_offer, dv_logo, PHONE_TEL, PHONE, dvn_grid, dvn_reel, dvn_near, dvn_faq,
         img(V("clubhouse-rendering.1ka003naw87xl.jpg"), "Rendering of the future Clubhouse at SunRiver Firelight", "dvn-club-img"),
         dvn_progress, img(FG("fl-trails"), "", sizes="100vw"), dvn_summary, dv_book_form("villas", flag=sp["flag"] if sp else ""),
         X, either(("%(name)s: three days, two nights, %(price)s (regularly %(was)s). " % sp if sp else "") + dv_modal_tail, "Three days, two nights, $399. " + dv_modal_tail, cls="dvn-modal-sub"),
         dv_book_form("villas", uid="dvm", flag=sp["flag"] if sp else ""), dvn_fine,
         # from midnight on January 1st (Utah time) the regular price takes over, whether or not the site was rebuilt
         ("""
<script>(function () {
  if (Date.now() < %s) return;
  document.querySelectorAll("[data-dv-sp]").forEach(function (el) { el.remove(); });
  document.querySelectorAll("[data-dv-reg]").forEach(function (el) { el.hidden = false; });
  document.querySelectorAll(".dvn-offer.has-deal").forEach(function (el) { el.classList.remove("has-deal"); });
})();</script>""" % sp["ends_utc"]) if sp else ""), body_class="dv-yellow dvn-page")

    # Ad landing page (Meta ads send people to /discovery-villas-meta). Clark, Nov 30 2026: it takes the look of the
    # Discovery Villas page but is built for one thing, the stay request. No site menu or footer (just the logo and
    # the phone number), the form on the first screen and again at the bottom, and a short run of sections between:
    # the villa photos, the guest quote, the drive times and four of the questions. It feeds its own HubSpot form
    # ("villas-meta") and stays out of search (seo.NOINDEX).
    lpv_keep = ("What does a stay cost?", "Who can stay?", "How many guests can stay?", "Will I have to sit through a sales pitch?", "What if I need to cancel?")
    # While the special runs both ad pages carry it (Clark, Dec 20 2026), the same way the Discovery Villas page does:
    # each piece sits beside its regular twin and the script at the foot swaps them at midnight on January 1st.
    lpv_faq = "".join(faq(q, either(dvn_special_answers[q], a) if q in dvn_special_answers else "<p>%s</p>" % a) for q, a in dvn_faqs if q in lpv_keep)
    lpv_tail = "Tell us when you would like to come and we will be in touch to confirm."
    lpv_sub = either(("%(name)s: three days, two nights, %(price)s (regularly %(was)s). " % sp if sp else "") + lpv_tail,
                     "Three days, two nights, $399. " + lpv_tail, cls="lpv-card-sub")
    lpv_swap = ("""
<script>(function () {
  if (Date.now() < %s) return;
  document.querySelectorAll("[data-dv-sp]").forEach(function (el) { el.remove(); });
  document.querySelectorAll("[data-dv-reg]").forEach(function (el) { el.hidden = false; });
  document.querySelectorAll(".lpv-offer.has-deal").forEach(function (el) { el.classList.remove("has-deal"); });
})();</script>""" % sp["ends_utc"]) if sp else ""

    def dv_landing(path, key, uid):
        """A Discovery Villas ad landing page: no site menu, the request form on the first screen and again at the
        foot. key is its entry in HS_FORMS (which HubSpot form it feeds and which ad conversion it reports). The form
        is the full one, with the "Questions or notes" box, the same as on the Discovery Villas page (Clark, Dec 20 2026)."""
        flag = sp["flag"] if sp else ""
        add(path, "Discovery Villas | Stay at SunRiver Firelight 55+",
            ("Spend three days and two nights in a designer-furnished villa at SunRiver Firelight, a 55+ community near St. George, UT. End of Year Special: $149 when you book before December 31st 2026." if sp
             else "Spend three days and two nights in a designer-furnished villa at SunRiver Firelight, a 55+ community near St. George, UT. Tour the homes for $399."), "visit", '''
<section class="lpv-hero">
  <div class="wrap lpv-hero-grid">
    <div class="lpv-pitch">
      <p class="dvn-eyebrow">Discovery Villas</p>
      <h1>Consider it <span>Undercover</span> Research</h1>
      <div class="lpv-photo">
        %s
        <div class="lpv-offer%s">%s<p class="dvn-nights">3 Days<br>2 Nights</p>%s%s</div>
      </div>
      <p class="lpv-blurb">%s</p>
      <p class="dvn-call">Rather talk it through? Call <a href="%s">%s</a></p>
    </div>
    <div class="lpv-card" id="stay">
      <h2>Request your stay</h2>
      %s
      %s
      %s
    </div>
  </div>
</section>
<section class="dvn-gallery">
  <div class="wrap">
    <h2>Explore your new home for the weekend!</h2>
    <div class="dvn-grid">%s</div>
    <p class="lpv-cta"><a class="btn lpv-go" href="#stay">Request your stay</a></p>
  </div>
</section>
<section class="lpv-quote">
  <div class="wrap lpv-quote-grid">
    <figure class="lpv-quote-photo">%s</figure>
    <blockquote>
      <p>The Discovery Villas were a great way for us to get to know SunRiver's newest community in Toquerville, UT.</p>
      <footer><img class="dvn-face" src="/assets/img/dv/guest.webp" alt="" width="60" height="60" loading="lazy" decoding="async"><span><strong>Rob L.</strong>Stayed at a Discovery Villa</span></footer>
    </blockquote>
  </div>
</section>
<section class="dvn-near">
  <div class="wrap">
    <div class="dvn-near-head"><p class="dvn-eyebrow">From your basecamp</p><h2>Close to everything that makes Southern Utah special</h2></div>
    <div class="dvn-near-grid">%s</div>
  </div>
</section>
<section class="dvn-faq" id="faq">
  <div class="wrap dvn-faq-grid">
    <div class="dvn-faq-head">
      <p class="dvn-eyebrow">Good to know</p>
      <h2>Your questions, answered</h2>
      <a class="btn lpv-go" href="#stay">Request your stay</a>
    </div>
    <div class="dvn-faq-list">%s</div>
  </div>
</section>
<section class="dvn-book" id="book">
  <div class="dvn-book-bg" aria-hidden="true">%s</div>
  <div class="wrap dvn-book-grid">
    <div class="dvn-summary">%s</div>
    %s
  </div>
</section>%s''' % (img("/assets/img/dv/hero.webp", "A couple relaxing on the sofa with their dog in a designer-furnished living room", loading="eager", sizes="(max-width: 860px) 100vw, 58vw", priority=True),
            " has-deal" if sp else "", '<p class="dvn-tag" data-dv-sp>%s</p>' % sp["name"] if sp else "",
            either('<s>%(was)s</s> <b>%(price)s</b>' % sp if sp else "", "$399", cls="dvn-price"),
            '<p class="dvn-deadline" data-dv-sp>%s</p>' % sp["deadline"] if sp else "",
            dvn_offer, PHONE_TEL, PHONE, lpv_sub, dv_book_form(key, uid=uid, flag=flag), dvn_fine,
            dvn_grid, img("/assets/img/dv/pickleball.webp", "Four SunRiver members talking and laughing beside the pickleball courts", sizes="(max-width: 860px) 100vw, 480px"),
            dvn_near, lpv_faq,
            img(FG("fl-trails"), "", sizes="100vw"), dv_summary(sp), dv_book_form(key, uid=uid + "b", flag=flag), lpv_swap),
            body_class="dv-yellow dvn-page overlay-page lpv-page", chrome=lp_chrome("Request your stay", "#stay"))

    dv_landing("/discovery-villas-meta", "villas-meta", "lpv")
    # The same page for Google Ads (Dec 2026). It feeds its own HubSpot form ("Google Discovery Villas") and reports
    # a Google Ads conversion; see "villas-google" in lib.HS_FORMS and lib.HS_ADS.
    dv_landing("/discovery-villas-google", "villas-google", "lpg")

    # ============================================================== MORTGAGE
    loans = [("The HECM for Purchase", "The Home Equity Conversion Mortgage for Purchase uses a one-time down payment to buy a home, with no required monthly mortgage payments for as long as you live in the home. HUD insured."),
             ("The Bridge Loan", "A short term option for buying a new home before selling your current one, without spending money on unnecessary fees."),
             ("The Senior Line of Credit", "For homeowners 62 and older, an FHA insured HECM line of credit on a new purchase or an existing home, with flexible payments or no payments and access to funds over your lifetime."),
             ("The Retirement Loan", "A low down payment loan built for seniors, with a payment that can be fixed for life and the security of owning your home."),
             ("The Recasting Loan", "Buy now, then pay down the principal with a lump sum when your previous home sells and reset your monthly payment to where you want it, without new loan paperwork.")]

    # The page lives at /mortgage (Clark, Nov 2026). It replaced "Mortgage Options" at /no-mortgage-payments-for-life,
    # which now redirects here (vercel.json).
    # Brandon Hansen of Guild Mortgage is SunRiver's in-house lender. His details (title, NMLS ID, phone, address,
    # background) are from his Guild page; the loan descriptions are the ones already on this site plus the Asset
    # Depletion loan from his brochure. The calculator compares a conventional loan with a HECM for Purchase: the
    # HECM side uses HUD's published principal limit factors (sitegen/hecm_plf.json, from hud.gov's table for case
    # numbers on or after October 2, 2017). SunRiver does not publish rates: the rate is the visitor's own example.
    GUILD = "https://branches.guildmortgage.com/ut/toquerville/brandon-hansen-817-chbh/"
    BH_SITE = "https://www.brandonhansenmortgage.com"
    BH_TEL, BH_PHONE = "tel:+14356749200", "(435) 674-9200"
    ext = ' target="_blank" rel="noopener"'
    mg_loans = loans[:1] + [("The Asset Depletion Loan", "For buyers who have savings but not a lot of income. A conventional, VA or FHA loan can use your savings, retirement accounts or brokerage accounts to make up for a lower income.")] + loans[1:]
    mg_shots = [("patio", "A couple on their patio looking out over the red rock at sunset", "50% 60%"), ("laugh", "A couple laughing together outdoors", "50% 30%"),
                ("bikes", "A couple riding bikes along a tree-lined path", "50% 50%"), ("paddle", "A man resting on a paddleboard on a lake", "50% 40%"),
                ("dunes", "A couple laughing arm in arm on a walk above the water", "60% 20%"), ("rider", "A man in a helmet and sunglasses beside his motorcycle", "50% 25%")]
    mg_loans_html = "".join('<article class="mg-loan"><div class="mg-loan-photo">%s</div><div class="mg-loan-text"><h3>%s</h3><p>%s</p></div></article>' % (
        img("/assets/img/mortgage/%s.webp" % f, alt, attrs='style="object-position:%s"' % pos, sizes="(max-width: 860px) 100vw, 400px"), t, d) for (t, d), (f, alt, pos) in zip(mg_loans, mg_shots))
    plf = (Path(__file__).parent / "hecm_plf.json").read_text()
    add("/mortgage", "Mortgage", "Mortgage options for SunRiver buyers with Brandon Hansen of Guild Mortgage, with a calculator that compares a conventional loan and a HECM for Purchase.", "homes-overlay", '''
<section class="mg-hero">
  %s
  <div class="wrap mg-hero-inner">
    <p class="mg-hero-eyebrow">Mortgage</p>
    <h1>Loans built just for seniors</h1>
    <p class="mg-hero-sub">More time for the life you moved here for.</p>
    <div class="mg-btns"><a class="btn" href="#calculator">Try the calculator</a><a class="btn mg-ghost-light" href="%s"%s>Talk with Brandon</a></div>
  </div>
</section>
<section class="mg-meet">
  <div class="wrap mg-meet-grid">
    <div class="mg-photo">%s</div>
    <div class="mg-meet-copy">
      <p class="mg-eyebrow">SunRiver's in-house lender</p>
      <h2>Meet Brandon Hansen</h2>
      <p class="mg-role">Sales Manager, Guild Mortgage <span>NMLS ID #283559</span></p>
      <p>More than 25 years in the mortgage industry, with a specialty in loans for buyers 62 and older: HECM reverse mortgages, reverse mortgage for purchase, asset depletion and retirement mortgage planning.</p>
      <div class="mg-btns"><a class="btn" href="%s"%s>Visit Brandon's Guild Mortgage page</a><a class="btn mg-ghost" href="%s">Call %s</a></div>
      <div class="mg-logos">
        <a href="%s"%s aria-label="Guild Mortgage: Brandon Hansen's page">%s</a>
        <a href="%s"%s aria-label="Brandon Hansen and Associates website">%s</a>
      </div>
    </div>
  </div>
</section>
<section class="mg-band">
  %s
  <div class="wrap"><blockquote><p>Every borrower has a different story, and my job is to find the loan that fits that story.</p><footer>Brandon Hansen</footer></blockquote></div>
</section>
<section class="mg-calc" id="calculator">
  <div class="wrap">
    <div class="mg-calc-head">
      <p class="mg-eyebrow">Mortgage calculator</p>
      <h2>Two ways to buy the same home</h2>
      <p>Move the sliders to compare a conventional loan with a HECM for Purchase, a reverse mortgage for buyers 62 and older. These are estimates to start a conversation, not a loan offer.</p>
    </div>
    <div class="mg-calc-grid" data-mg-calc>
      <form class="mg-controls" onsubmit="return false" aria-label="Calculator settings">
        <div class="mg-field"><label for="mg-price">Home price</label><output id="mg-price-out" for="mg-price"></output>
          <input id="mg-price" type="range" min="300000" max="1000000" step="5000" value="550000"></div>
        <div class="mg-field"><label for="mg-rate">Example interest rate</label><output id="mg-rate-out" for="mg-rate"></output>
          <input id="mg-rate" type="range" min="4" max="9" step="0.25" value="6.5">
          <p class="mg-hint">Your own example. SunRiver does not publish rates; Brandon can quote today's.</p></div>
        <fieldset class="mg-group"><legend>Conventional loan</legend>
          <div class="mg-field"><label for="mg-down">Down payment</label><output id="mg-down-out" for="mg-down"></output>
            <input id="mg-down" type="range" min="3" max="80" step="1" value="20"></div>
          <div class="mg-field"><span class="mg-label" id="mg-term-label">Loan term</span>
            <div class="mg-seg" role="radiogroup" aria-labelledby="mg-term-label">
              <label><input type="radio" name="mg-term" value="30" checked><span>30 years</span></label>
              <label><input type="radio" name="mg-term" value="20"><span>20 years</span></label>
              <label><input type="radio" name="mg-term" value="15"><span>15 years</span></label>
            </div></div>
        </fieldset>
        <fieldset class="mg-group"><legend>HECM for Purchase</legend>
          <div class="mg-field"><label for="mg-age">Age of the youngest borrower</label><output id="mg-age-out" for="mg-age"></output>
            <input id="mg-age" type="range" min="62" max="95" step="1" value="70"></div>
        </fieldset>
      </form>
      <div class="mg-results" aria-live="polite">
        <div class="mg-cards">
          <article class="mg-card">
            <h3>Conventional loan</h3>
            <p class="mg-big" id="mg-conv-pay"></p>
            <p class="mg-big-label">a month, principal and interest</p>
            <dl><div><dt>Down payment</dt><dd id="mg-conv-down"></dd></div><div><dt>Loan amount</dt><dd id="mg-conv-loan"></dd></div><div><dt>Payments over 10 years</dt><dd id="mg-conv-ten"></dd></div></dl>
          </article>
          <article class="mg-card mg-card-hecm">
            <h3>HECM for Purchase</h3>
            <p class="mg-big">$0<sup>*</sup></p>
            <p class="mg-big-label">a month, no required mortgage payment</p>
            <dl><div><dt>Estimated down payment</dt><dd id="mg-hecm-down"></dd></div><div><dt>Estimated HECM loan</dt><dd id="mg-hecm-loan"></dd></div><div><dt>Payments over 10 years</dt><dd>$0<sup>*</sup></dd></div></dl>
          </article>
        </div>
        <div class="mg-bars">
          <p class="mg-bars-title">Where the purchase price comes from</p>
          <div class="mg-bar-row"><span>Conventional</span><div class="mg-bar"><i class="mg-bar-down" id="mg-bar-conv"></i></div></div>
          <div class="mg-bar-row"><span>HECM</span><div class="mg-bar"><i class="mg-bar-down" id="mg-bar-hecm"></i></div></div>
          <p class="mg-key"><span class="k-down">Your down payment</span><span class="k-loan">The loan</span></p>
        </div>
        <div class="mg-btns"><a class="btn" href="%s"%s>Get real numbers from Brandon</a><a class="btn mg-ghost" href="%s"%s>brandonhansenmortgage.com</a></div>
      </div>
    </div>
    <div class="mg-notes">
      <p><sup>*</sup>With a HECM you must be 62 or older and live in the home, and you still pay property taxes, homeowners insurance and HOA dues. Interest is added to the loan balance over time, so the balance grows; it is repaid when the home is sold or is no longer your primary residence.</p>
      <p>Estimates only, for illustration. This is not a loan offer or a commitment to lend. Conventional figures are principal and interest and leave out taxes, insurance, HOA dues and mortgage insurance. HECM figures use HUD's published principal limit factors for the age and example rate you choose, before mortgage insurance and closing costs, which change the cash you need. Your own numbers depend on your credit, income, assets and the home.</p>
    </div>
    <script type="application/json" id="mg-plf">%s</script>
  </div>
</section>
<section class="mg-loans">
  <div class="wrap">
    <div class="mg-loans-head"><p class="mg-eyebrow">The loans</p><h2>Six ways to arrive</h2></div>
    <div class="mg-loans-grid">%s</div>
  </div>
</section>
<section class="mg-cta">
  <div class="mg-cta-bg" aria-hidden="true">%s</div>
  <div class="wrap mg-cta-inner">
    <h2>Talk it through with Brandon</h2>
    <p>Every situation is different. Brandon and his team will walk you through the options and the real numbers for your home.</p>
    <div class="mg-btns"><a class="btn" href="%s"%s>Visit Brandon's Guild Mortgage page</a><a class="btn mg-ghost-light" href="%s">Call %s</a></div>
    <p class="mg-legal">Brandon Hansen, NMLS ID #283559. 182 S Cottonwood, Toquerville, UT 84774. Guild Mortgage Company; Equal Housing Opportunity; Company NMLS ID 3274 (<a href="https://www.nmlsconsumeraccess.org/"%s>www.nmlsconsumeraccess.org</a>). All loans subject to underwriter approval. Terms and conditions apply, subject to change without notice.</p>
  </div>
</section>''' % (img("/assets/img/mortgage/hands.webp", "A couple holding hands as they walk through tall grass above the water", "mg-hero-img", "eager", priority=True), GUILD, ext,
         img("/assets/img/mortgage/brandon.webp", "Portrait of Brandon Hansen", sizes="(max-width: 860px) 70vw, 380px"),
         GUILD, ext, BH_TEL, BH_PHONE,
         GUILD, ext, '<img src="/assets/img/mortgage/guild-mortgage.png" alt="Guild Mortgage" width="480" height="247" loading="lazy" decoding="async">',
         BH_SITE, ext, '<img src="/assets/img/mortgage/brandon-hansen-associates.png" alt="Brandon Hansen and Associates" width="657" height="274" loading="lazy" decoding="async">',
         img("/assets/img/mortgage/hikers.webp", "A couple hiking together through golden hills", sizes="100vw"),
         GUILD, ext, BH_SITE, ext, plf.replace("</", "<\\/"), mg_loans_html,
         img("/assets/img/mortgage/dunes.webp", "", sizes="100vw"),
         GUILD, ext, BH_TEL, BH_PHONE, ext), body_class="mg-page")

    # ============================================================== WARRANTY
    # The homeowner page for warranty and customer care (Clark, Dec 2026). Every fact here comes from four documents
    # he supplied: the SunRiver Firelight welcome letter and Customer Care Guide (who to contact for what, the trade
    # emergency numbers, how repairs are scheduled) and 2-10 Home Buyers Warranty's warranty booklet and New Home
    # Maintenance Manual, both hosted in assets/docs. The sign-up steps match 2-10's own screens as checked on
    # Dec 1, 2026 (2-10.com/homeowner, Homeowners: Sign In, then Create Account, then email and password).
    # This page is a summary: the booklet and each home's Certificate of Warranty Coverage define the coverage.
    # Straight to the homeowner sign in page, which has Create Account under the sign in box (team meeting, Dec 29 2026).
    # 2-10.com/homeowner only led to a page of four portals to pick from.
    P210 = "https://myaccount.2-10.com/"
    PORTAL = "2-10 NewHome Care portal"  # the one name for it everywhere (team meeting, Dec 29 2026); 2-10 spells NewHome as one word (Clark)
    IAM = "https://iamhoa.com/"  # the HOA's management company, as named in the welcome letter
    GAS = '<a class="wr-link wr-nowrap" href="tel:+18007671689">1-800-767-1689</a>'  # Enbridge Gas emergency line, from enbridgegas.com/utwyid/report-gas-emergency
    CARE = "customercare@sunriver.com"
    care_link = '<a href="mailto:%s">%s</a>' % (CARE, CARE)
    NHC = '<a href="tel:+17205316754">(720) 531-6754</a>'
    BOOKLET, MANUAL = "/assets/docs/2-10-warranty-booklet.pdf", "/assets/docs/2-10-new-home-maintenance-manual.pdf"
    pending = lambda t: '<p class="wr-pending"><strong>[PENDING]</strong> %s</p>' % t
    ico = {
        "wrench": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14.7 6.3a4 4 0 0 0-5.2 5.2L3 18l3 3 6.5-6.5a4 4 0 0 0 5.2-5.2l-2.6 2.6-2.4-.6-.6-2.4z"/></svg>',
        "mail": '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2.5"/><path d="m4 7 8 6 8-6"/></svg>',
        "phone": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 4h4l1.6 4.4-2.3 1.5a11 11 0 0 0 5.8 5.8l1.5-2.3L20 15v4a2 2 0 0 1-2 2A15 15 0 0 1 3 6a2 2 0 0 1 2-2z"/></svg>',
        "list": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 6h11M9 12h11M9 18h11"/><path d="m3.5 6 1 1 2-2M3.5 12l1 1 2-2M3.5 18l1 1 2-2"/></svg>',
        "cone": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M10 4h4l4.5 14h-13zM4 20h16M8.3 10h7.4M7 14h10"/></svg>',
        "tree": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3 6 11h3l-4 6h14l-4-6h3zM12 17v4"/></svg>',
        "drop": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3s6 6.3 6 11a6 6 0 0 1-12 0c0-4.700 6-11 6-11z"/></svg>',
        "bolt": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M13 2 5 13.500h6L10 22l9-12h-6z"/></svg>',
        "fan": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3v18M3 12h18M5.600 5.600l12.800 12.800M18.400 5.600 5.600 18.400"/></svg>',
        "doc": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 3h7l5 5v13H7zM14 3v5h5M10 13h6M10 17h6"/></svg>',
        "arrow": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>',
        "check": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m5 12.500 4.500 4.500L19 7.500"/></svg>',
        "flame": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3c.6 3.2 5 5 5 10a5 5 0 0 1-10 0c0-1.800.8-3.200 1.800-4.300.4 1.600 1.200 2.300 2.200 2.300 0-2.700-.4-5.300 1-8z"/></svg>',
        "home": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 11.500 12 4l8 7.500V20H4zM10 20v-6h4v6"/></svg>',
    }
    wr_steps = [
        ("Open the 2&#8209;10 sign in page", "The yellow button in this box opens it in a new tab.",
         '<div class="wr-screen"><span class="wr-url">myaccount.2-10.com</span></div>'),
        ("Choose Create Account", "You will find it under the sign in box.",
         '<div class="wr-screen"><span class="wr-s-note">Don\'t have an account yet?</span><span class="wr-s-btn wr-s-ghost">Create Account</span></div>'),
        ("Enter your email and create a password", "Use an email address you check often.",
         '<div class="wr-screen"><span class="wr-s-field">Email</span><span class="wr-s-field">Create Password</span><span class="wr-s-btn">Create Account</span></div>'),
    ]
    wr_steps_html = "".join('<li><div class="wr-step-copy"><h4>%s</h4><p>%s</p></div>%s</li>' % s for s in wr_steps)
    trades = [("drop", "Plumbing", "Larsen Plumbing", "(435) 688-2947", "+14356882947"),
              ("bolt", "Electrical", "Red Cliffs Electric", "(435) 313-1382", "+14353131382"),
              ("fan", "Heating and cooling", "Mt. River HVAC", "(435) 669-4537", "+14356694537"),
              ("flame", "Natural gas", "Enbridge Gas", "1-800-767-1689", "+18007671689")]
    trades_html = "".join('<a class="wr-trade" href="tel:%s"><span class="wr-ico">%s</span><span class="wr-trade-kind">%s</span><span class="wr-trade-name">%s</span><span class="wr-trade-num">%s</span></a>' % (
        tel, ico[i], kind, name, num) for i, kind, name, num, tel in trades)
    who = [
        ("wrench", "wr-who-main", "Something needs to be fixed", "Not an emergency. This is the main channel for your home.",
         '<p>Submit it in your %s. Choose <strong>Service Requests</strong>, then <strong>New Request</strong>. Every request is tracked. Our Customer Care team reviews every request and responds within 72 hours.</p>'
         '<p class="wr-who-foot"><a class="btn" href="%s" target="_blank" rel="noopener">Open the 2-10 portal</a><span>Portal trouble? Call 2-10 NewHome Care at %s.</span></p>' % (PORTAL, P210, NHC)),
        ("mail", "", "You have a question", "Still getting comfortable, or not sure what the next step is?",
         '<p>Email %s. This is our Customer Care team inbox. Use it while you are getting comfortable in your home and for questions about how the home works. After your first year, keep using it for anything that comes up.</p>'
         '<p>If you email us a new repair item, we will ask you to enter it in the <a href="%s" target="_blank" rel="noopener">%s</a> so it is tracked and nothing gets lost.</p>' % (care_link, P210, PORTAL)),
        ("list", "", "Your punch list", "The items we wrote down and signed together at your home demonstration.",
         '<p><strong>Nothing to do. We already have it.</strong> These are the unfinished or on order items we noted before you closed. The punch list is separate from warranty, and our construction team completes it without a request from you. A trade may call you directly to schedule.</p>'
         '<p>Please do not enter these in the %s. For a question about the status of an item, email %s. Anything you notice afterward is a new item and goes in the portal.</p>' % (PORTAL, care_link)),
        ("cone", "", "Construction near your home", "Noise, early starts, parking, trash, or a trade on your property.",
         '<p>Email %s and tell us what happened and when. This is not a warranty item, and you should not have to manage it. We will.</p>' % care_link),
        ("home", "", "Your HOA", "Intermountain Association Management (IAMHOA.com) is your community management company.",
         '<p>They manage the community, its landscaping and your HOA account. Start at <a href="%s" target="_blank" rel="noopener">IAMHOA.com</a>.</p>' % IAM
         + pending("The phone number and email to show for the HOA. Until now this box showed the Whitestone Community Management Office, (435) 773-6456 and admin@whitestoneut.com.")),
    ]
    who_html = "".join('<article class="wr-who %s"><span class="wr-ico">%s</span><h3>%s</h3><p class="wr-who-sub">%s</p>%s</article>' % (c, ico[i], t, s, b) for i, c, t, s, b in who)
    cover = [
        ("Workmanship", "The fit, finish and materials used in the construction of your home.",
         ["Cabinets and countertops", "Carpentry and framing", "Windows", "Flooring finishes", "Exterior finishes", "Paint", "Roof and flashing", "Doors", "Trim", "Tile"]),
        ("Distribution systems", "How electrical, plumbing and mechanical functions are delivered throughout your home.",
         ["Supply piping", "Waste piping", "Ductwork", "Electrical wiring"]),
        ("Structural", "The designated load-bearing elements of your home.",
         ["Truss systems", "Load-bearing walls and partitions", "Beams", "Columns", "Footings and foundation systems", "Girders"]),
    ]
    cover_html = "".join('<article class="wr-cover-card"><h3>%s</h3><p>%s</p>%s</article>' % (t, d, ul(items)) for t, d, items in cover)
    tips = [("HVAC filters", "Change them according to the manufacturer's recommended schedule."),
            ("HVAC system", "Have it inspected annually, either in spring or fall."),
            ("Windows and doors", "Inspect for cracks and gaps in summer and winter."),
            ("Grading", "Maintain the grading your builder established so water drains away from the foundation of the home."),
            ("Toilets, sinks, dishwashers and tubs", "Check for leaks. Caulk or repair as needed."),
            ("Wood floors and wall finishes", "Clean and preserve."),
            ("Irrigation systems", "In cold climates, drain, blow out and disconnect all hoses before the first freeze."),
            ("Landscape", "Plant trees and shrubs at the proper distance from your home.")]
    tips_html = "".join("<li><strong>%s</strong> %s</li>" % t for t in tips)
    wr_faqs = [
        ("How do I set up my 2-10 account?",
         '<p>Open the <a href="%s" target="_blank" rel="noopener">2-10 sign in page</a>, choose Create Account, and enter your email and a password. If you get stuck, call 2-10 NewHome Care at %s.</p>' % (P210, NHC)),
        ("How do I ask for a repair?",
         '<p>Sign in to your <a href="%s" target="_blank" rel="noopener">%s</a> and choose Service Requests, then New Request. Every request is tracked. Our Customer Care team reviews every request and responds within 72 hours.</p>' % (P210, PORTAL)),
        ("What counts as an emergency?",
         '<p>No water or hot water, total loss of power, no heating or cooling, or an active leak. In an emergency, use the <a href="#emergency">emergency numbers</a> on this page. If you smell natural gas, leave the house and call Enbridge Gas directly at %s. Afterward, please report it in your %s so there is a record of it.</p>' % (GAS, PORTAL)),
        ("How long does my warranty last?",
         '<p>Your home has a 1-year builder warranty. What it covers is summarized under <a href="#coverage">What your warranty covers</a>, and your <a href="%s" target="_blank" rel="noopener">2-10 warranty booklet</a> has the full terms.</p>' % BOOKLET),
        ("Is it ever too late to report something?",
         '<p>Nothing you report inside your first year is ever late. You can report anything at any time through our %s, and urgent items are handled when you report them. Your <a href="%s" target="_blank" rel="noopener">2-10 warranty booklet</a> asks that every item is reported before its warranty term ends, so if you notice something, put it in the portal.</p>' % (PORTAL, BOOKLET)),
        ("When will my repairs be done?",
         '<p>Our Customer Care team reviews every request and responds within 72 hours, and urgent items are handled when you report them. For everything else, two submittals work well for most homeowners: around 45 days after you move in, and around 11 months, once the home has acclimated through its first year of seasons.</p>'),
        ("My portal says \"declined\" or \"deferred\". What does that mean?",
         '<p>That is an automated first response from 2-10, not our decision. Our Customer Care team reviews every request and makes the final call. If there is something we cannot repair, we will tell you why in person. The standards we measure against begin on <a href="%s#page=17" target="_blank" rel="noopener">page 17 of your 2-10 warranty booklet</a>.</p>' % BOOKLET),
        ("Do I need to report my punch list items?",
         '<p>No. The punch list is the set of items we wrote down and signed together at your home demonstration. It is separate from warranty, and our construction team completes it without a request from you. For a question about the status of an item, email %s. Anything you notice afterward is a new item and goes in the %s.</p>' % (care_link, PORTAL)),
        ("Who do I contact about construction noise, parking or trash near my home?",
         '<p>Email %s and tell us what happened and when. This is not a warranty item, and you should not have to manage it. We will.</p>' % care_link),
        ("Who handles community and landscape maintenance?",
         '<p>Your HOA. Intermountain Association Management (<a href="%s" target="_blank" rel="noopener">IAMHOA.com</a>) is your community management company.</p>' % IAM),
        ("What maintenance am I responsible for?",
         '<p>You are responsible for proper maintenance of your home. Your 2-10 warranty booklet explains that the builder is not responsible for problems that come from skipping normal maintenance. The <a href="#documents">maintenance tips and manual</a> on this page are a good place to start.</p>'),
        ("Does the warranty transfer if I sell my home?",
         '<p>Yes. The warranty stays with the home for the rest of the warranty term. Give the buyer your 2-10 warranty booklet before the sale closes.</p>'),
    ]
    # Manufacturer warranties. Brands, terms, links and phone numbers come from the owner's warranty guide
    # (SunRiver_Warranty_Guide.csv, Dec 29 2026), each checked against the maker's own page or document that day.
    # A term is shown only where the guide could state it without knowing the installed model.
    mfr = [
        dict(kind="Water heater", brand="Bradford White",
             terms=[("Parts", "6 years"), ("Tank", "Depends on the model")],
             note="Check your exact coverage with the serial number on the water heater's rating plate. For a claim, contact a licensed plumber, who handles it with Bradford White. Labor is not covered.",
             links=[("Read the warranty", "https://docs.bradfordwhite.com/Warranty/238-39699-00_Current.pdf"),
                    ("Check my coverage", "https://warrantycenter.bradfordwhite.com/")],
             phone=("(800) 531-2111", "+18005312111")),
        dict(kind="Faucets", brand="Moen",
             terms=[("Leaks, drips, parts and finish", "For as long as you own your home")],
             note="For the original homeowner. Moen sends replacement parts free of charge. Labor is not covered. Have proof of purchase and a photo of the faucet ready when you call.",
             links=[("Read the warranty", "https://www.moen.com/pages/lifetime-limited-warranty")],
             phone=("(800) 289-6636", "+18002896636")),
        dict(kind="Window coverings", brand="Hunter Douglas",
             terms=[("Materials, workmanship and mechanisms", "Limited lifetime"), ("Operating cords", "7 years"), ("Motorized parts", "5 years")],
             note='For warranty help, email <a class="wr-link" href="mailto:' + CARE + '">' + CARE + '</a> or contact a Hunter Douglas dealer.',
             links=[("What is covered", "https://help.hunterdouglas.com/hc/en-us/articles/39534899498516-What-s-covered-under-the-Hunter-Douglas-Lifetime-Limited-Warranty"),
                    ("Register", "https://register.hunterdouglas.com/")],
             phone=None),
        dict(kind="Windows and patio doors", brand="AMSCO Windows",
             terms=[("Materials and workmanship", "20 years"), ("Painted finishes", "10 years"), ("Blinds between the glass", "10 years")],
             note="Coverage lasts while the original owner owns and lives in the home, and ends if the home is sold. Report a defect within 90 days of first noticing it. Labor is not covered.",
             links=[("Read the warranty", "https://www.amscowindows.com/wp-content/uploads/2025/04/AMSCO_Limited_Warranty.pdf"),
                    ("Request service", "https://amscowindows.formstack.com/forms/amsco_windows_service_request")],
             phone=("(800) 748-4661", "+18007484661")),
        dict(kind="Garage door", brand="Clopay",
             terms=[("Windows", "10 years"), ("Sections", "5 years"), ("Hardware and springs", "3 years"), ("Paint finish", "Depends on the door model")],
             note="For the original owner. Keep your closing documents as proof of purchase. Labor is not covered.",
             links=[("Warranty information", "https://www.clopaydoor.com/residential/buyingguide/residential-warranty-information"),
                    ("Register my door", "https://www.clopaydoor.com/warranty-registration")],
             phone=("(800) 225-6729", "+18002256729")),
        dict(kind="Heating and cooling", brand="Carrier",
             terms=[("Coverage", "Depends on the equipment model")],
             note="Look up your coverage with the serial number from your equipment.",
             links=[("Check my coverage", "https://www.carrier.com/us/en/residential/homeowner-resources/warranty-lookup/"),
                    ("Warranty information", "https://www.carrier.com/us/en/residential/homeowner-resources/warranty/")],
             phone=None),
        dict(kind="Appliances", brand="GE Appliances",
             terms=[("Coverage", "1 year")],
             note="For appliance service, call AWP (Appliance Wholesalers Plus) in St. George instead of the manufacturer. You are welcome to register your appliances with GE.",
             links=[("AWP service", "https://appliancewholesalersplus.net/service-repairs/"),
                    ("Register with GE", "https://www.geappliances.com/register")],
             phone=("(435) 674-2248", "+14356742248")),
    ]
    def mfr_card(m):
        terms = "".join('<div><dt>%s</dt><dd>%s</dd></div>' % t for t in m["terms"])
        links = "".join('<a class="wr-link" href="%s" target="_blank" rel="noopener">%s</a>' % (u, l) for l, u in m["links"])
        if m["phone"]:
            links += '<a class="wr-link wr-nowrap" href="tel:%s">%s</a>' % (m["phone"][1], m["phone"][0])
        # One closed dropdown per product (Clark, Dec 30 2026): the cards showed too much at once. The extra class
        # keeps these out of the FAQ search markup, which only reads plain <details class="faq">.
        return ('<details class="faq wr-mfr-item"><summary><span class="wr-mfr-what">%s</span><span class="wr-mfr-brand">%s</span></summary>'
                '<div class="answer"><dl class="wr-mfr-terms">%s</dl><div class="wr-mfr-more"><p class="wr-mfr-note">%s</p>'
                '<div class="wr-mfr-links">%s</div></div></div></details>') % (m["kind"], m["brand"], terms, m["note"], links)
    mfr_html = "".join(mfr_card(m) for m in mfr)
    # Each provider's own logo, shown as a flat gray mark (Clark, Dec 29 2026). The files in
    # assets/img/partners keep their shapes; the gray comes from CSS (.wr-logo), so every logo
    # needs a transparent background. The last number is the height it is drawn at, in px.
    links = [("Power", "Rocky Mountain Power", "https://www.rockymountainpower.net/", "rockymountainpower.net", "rocky-mountain-power.svg", 32),
             ("Natural gas", "Enbridge Gas", "https://www.enbridgegas.com/utwyid", "enbridgegas.com", "enbridge.svg", 40),
             ("Sewer", "Ash Creek Special Service District", "https://ashcreekssd.utah.gov/", "ashcreekssd.utah.gov", "ash-creek.png", 58),
             ("City services", "Toquerville City", "https://www.toquerville.utah.gov/", "toquerville.utah.gov", "toquerville.png", 58)]
    links_html = "".join('<a class="wr-link-card" href="%s" target="_blank" rel="noopener" aria-label="%s: %s" title="%s"><span class="wr-link-logo"><img class="wr-logo" src="/assets/img/partners/%s" alt="" style="height:%dpx" loading="lazy"></span></a>' % (
        u, k, n, n, f, h) for k, n, u, d, f, h in links)  # logo only (Clark, Dec 30 2026); the name is kept for screen readers
    add("/customer-care", "Warranty", "Warranty and Customer Care for SunRiver Firelight homeowners: set up your 2-10 account, find who to contact for what, and open your warranty booklet and maintenance manual.", "page-overlay", '''
<section class="mg-hero wr-hero">
  ''' + img("/assets/img/warranty/hero.webp", "The roofline of a SunRiver Firelight home against a clear blue sky", "mg-hero-img", "eager", priority=True) + '''
  <div class="wrap mg-hero-inner">
    <p class="mg-hero-eyebrow">SunRiver Firelight Customer Care</p>
    <h1>Welcome home</h1>
    <p class="mg-hero-sub">Your job is to get out and enjoy life. Ours is to stand behind your home.</p>
    <div class="mg-btns"><a class="btn" href="#account">Set up my 2-10 account</a><a class="btn mg-ghost-light" href="#contact">Who to contact</a></div>
  </div>
</section>
<section class="wr-triage">
  <div class="wrap">
    <div class="wr-triage-grid">
      <a class="wr-tri" href="''' + P210 + '''" target="_blank" rel="noopener"><span class="wr-ico">''' + ico["wrench"] + '''</span><span class="wr-tri-q">Needs fixing?</span><span class="wr-tri-a">Use the 2-10 NewHome Care portal.</span><span class="wr-tri-go">Open the portal ''' + ico["arrow"] + '''</span></a>
      <a class="wr-tri" href="mailto:''' + CARE + '''"><span class="wr-ico">''' + ico["mail"] + '''</span><span class="wr-tri-q">Have a question?</span><span class="wr-tri-a">Email us.</span><span class="wr-tri-go">''' + CARE + ''' ''' + ico["arrow"] + '''</span></a>
      <a class="wr-tri wr-tri-urgent" href="#emergency"><span class="wr-ico">''' + ico["phone"] + '''</span><span class="wr-tri-q">An emergency?</span><span class="wr-tri-a">Call the number for it.</span><span class="wr-tri-go">Emergency numbers ''' + ico["arrow"] + '''</span></a>
    </div>
    <nav class="wr-jump" aria-label="On this page"><span>On this page</span><a class="wr-chip" href="#account">Your first month</a><a class="wr-chip" href="#contact">Who to contact</a><a class="wr-chip" href="#coverage">What is covered</a><a class="wr-chip" href="#schedule">When to report</a><a class="wr-chip" href="#documents">Warranties and documents</a><a class="wr-chip" href="#links">Utilities and links</a><a class="wr-chip" href="#faq">FAQ</a></nav>
  </div>
</section>
<section class="wr-first" id="account">
  <div class="wrap">
    <div class="wr-head"><p class="mg-eyebrow">Start here</p><h2>Three things to do your first month</h2><p>There is no need to do these your first week. New accounts can take a little time to activate after closing.</p></div>
    <article class="wr-todo wr-todo-done">
      <div class="wr-step-top"><span class="wr-num">1</span><span class="wr-here">''' + ico["check"] + ''' Done. You are here.</span></div>
      <h3>Visit the SunRiver Customer Care page</h3>
      <p>Everything is in one place: emergency contacts, warranty details, manufacturer warranties, utilities and who to contact for what. Save this page on your phone so it is easy to find again.</p>
    </article>
    <article class="wr-account">
      <div class="wr-step-top"><span class="wr-num">2</span><img class="wr-step-logo" src="/assets/img/warranty/2-10-newhome-care.png" alt="2-10 NewHome Care" width="681" height="170" loading="lazy"></div>
      <div class="wr-account-intro">
        <h3>Create your 2&#8209;10 NewHome Care portal account</h3>
        <p>This is where every warranty or repair request goes. Our Customer Care team reviews every request and responds within 72 hours. Set up your account now and it is ready when you need it.</p>
        <div class="mg-btns"><a class="btn" href="''' + P210 + '''" target="_blank" rel="noopener">Create my 2-10 account</a></div>
        <p class="wr-help"><strong>Stuck?</strong> Call 2-10 NewHome Care at ''' + NHC + '''.</p>
      </div>
      <ol class="wr-steps">''' + wr_steps_html + '''</ol>
      ''' + pending("What 2-10 asks for after the account is created to connect it to the home, and a step by step video from 2-10 if they have one. Skyler is checking both with 2-10.") + '''
    </article>
    <article class="wr-todo">
      <div class="wr-step-top"><span class="wr-num">3</span><img class="wr-step-logo wr-step-logo-wide" src="/assets/img/warranty/iamhoa.png" alt="IAMHOA.com" width="458" height="56" loading="lazy"></div>
      <h3>Register with your HOA</h3>
      <p>Intermountain Association Management (IAMHOA.com) is your community management company. Register with them so your HOA account is set up.</p>
      <div class="mg-btns"><a class="btn" href="''' + IAM + '''" target="_blank" rel="noopener">Go to IAMHOA.com</a></div>
      ''' + pending("The direct link to register for the SunRiver Firelight HOA, and the steps. For now the button opens the IAMHOA.com home page.") + '''
    </article>
    <p class="wr-first-note">Have a question along the way? Email <a href="mailto:''' + CARE + '''">''' + CARE + '''</a>.</p>
  </div>
</section>
<section class="wr-contact" id="contact">
  <div class="wrap">
    <div class="wr-head"><p class="mg-eyebrow">Your Customer Care Guide</p><h2>Who to contact for what</h2></div>
    <article class="wr-emergency" id="emergency">
      <div class="wr-em-copy">
        <p class="wr-em-tag">It is an emergency</p>
        <h3>No water or hot water, total loss of power, no heating or cooling, or an active leak</h3>
        <p>In an emergency, call the number for it.</p>
        <ul class="wr-em-tips"><li><strong>For a leak,</strong> turn off the main water shut off in your garage first.</li><li><strong>For lost power,</strong> check the main breaker panel on the side of your house first, and look for any GFCI outlets that need to be reset. They are located throughout the house.</li><li><strong>If you smell natural gas,</strong> leave the house and call Enbridge Gas directly at ''' + GAS + '''.</li><li>Afterward, please report it in your ''' + PORTAL + ''' so there is a record of it.</li></ul>
      </div>
      <div class="wr-trades">''' + trades_html + '''</div>
    </article>
    <div class="wr-who-grid">''' + who_html + '''</div>
  </div>
</section>
<section class="wr-coverage" id="coverage">
  <div class="wrap">
    <div class="wr-head"><p class="mg-eyebrow">Your warranty in plain terms</p><h2>What your warranty covers</h2>
      <p>Your home has a 1-year builder warranty covering workmanship and the systems behind the walls. You can report anything at any time during that year through our ''' + PORTAL + '''. Our Customer Care team reviews every request and responds within 72 hours.</p></div>
    <div class="wr-cover-grid">''' + cover_html + '''</div>
    <p class="wr-fine">This page is a summary. Your <a href="''' + BOOKLET + '''" target="_blank" rel="noopener">2-10 warranty booklet</a> has the full terms.</p>
  </div>
</section>
<section class="wr-schedule" id="schedule">
  <div class="wrap">
    <div class="wr-head"><p class="mg-eyebrow">When to send your list</p><h2>Two submittals work well for most homeowners</h2>
      <p>You can report anything at any time through our ''' + PORTAL + ''', and urgent items are handled when you report them. For everything else, sending your list at these two times works well.</p></div>
    <ol class="wr-timeline">
      <li><span class="wr-when">Any time</span><h3>Urgent items</h3><p>Handled when you report them.</p></li>
      <li><span class="wr-when">Around 45 days</span><h3>After you move in</h3><p>This gives you time to get comfortable and learn the home before you send your first list.</p></li>
      <li><span class="wr-when">Around 11 months</span><h3>Near the end of year one</h3><p>A new home acclimates through its first year of seasons, so drywall and similar items are usually best fixed once, near the end.</p></li>
    </ol>
    <p class="wr-quote">Nothing you report inside your first year is ever late.</p>
  </div>
</section>
<section class="wr-docs" id="documents">
  <div class="wrap">
    <div class="wr-head"><p class="mg-eyebrow">Keep these handy</p><h2>Your warranty documents</h2></div>
    <div class="wr-docs-grid">
      <article class="wr-doc">
        <a class="wr-doc-cover" href="''' + BOOKLET + '''" target="_blank" rel="noopener" aria-label="Open the 2-10 Warranty Booklet">''' + img("/assets/img/warranty/booklet-cover.webp", "Cover of the 2-10 Home Buyers Warranty booklet for SunRiver Firelight", sizes="200px") + '''</a>
        <div><h3>2-10 Warranty Booklet</h3><p class="wr-doc-meta">PDF, 48 pages</p><p>The full terms of your workmanship, distribution systems and structural warranties. The standards we measure against begin on page 17.</p>
          <div class="mg-btns"><a class="btn" href="''' + BOOKLET + '''" target="_blank" rel="noopener">Open the booklet</a><a class="btn mg-ghost" href="''' + BOOKLET + '''#page=17" target="_blank" rel="noopener">Go to page 17</a></div></div>
      </article>
      <article class="wr-doc">
        <a class="wr-doc-cover" href="''' + MANUAL + '''" target="_blank" rel="noopener" aria-label="Open the New Home Maintenance Manual">''' + img("/assets/img/warranty/manual-cover.webp", "Cover of the 2-10 New Home Maintenance Manual", sizes="200px") + '''</a>
        <div><h3>New Home Maintenance Manual</h3><p class="wr-doc-meta">PDF, 22 pages</p><p>2-10's guide to looking after your home, from the roof and exterior to cabinets, doors, windows and plumbing fixtures.</p>
          <div class="mg-btns"><a class="btn" href="''' + MANUAL + '''" target="_blank" rel="noopener">Open the manual</a></div>
          <p class="wr-doc-note">For repairs, please use the ''' + PORTAL + ''' instead of the paper request forms at the back of this manual.</p></div>
      </article>
    </div>
    <div class="wr-mfr" id="manufacturer">
      <div class="wr-mfr-head"><h3>Manufacturer warranties</h3><p>Your 1-year builder warranty comes from us. Many of the products in your home also carry their own warranty from the company that made them, and some run longer than a year.</p><p>During your first year, report any problem in your ''' + PORTAL + '''. The contacts below are for checking your coverage and for the years after.</p></div>
      <div class="wr-mfr-list">''' + mfr_html + '''</div>
      ''' + pending("Still to confirm with Skyler: that every home gets a water heater with a 6-year tank warranty; the garage door model, which sets the paint finish coverage; the heating and cooling model numbers, so each model's warranty card can be linked; that AWP is Appliance Wholesalers Plus in St. George and how they want homeowners to ask for service; and which Hunter Douglas dealer to name.") + '''
    </div>
    <div class="wr-tips">
      <div class="wr-tips-head"><h3>A few of the most important maintenance tips</h3><p>From your 2-10 warranty booklet. More tips and checklists are at <a class="wr-link wr-nowrap" href="https://www.2-10.com/maintain-my-home" target="_blank" rel="noopener">2-10.com/maintain-my-home</a>.</p></div>
      <ul>''' + tips_html + '''</ul>
    </div>
  </div>
</section>
<section class="wr-links" id="links">
  <div class="wrap">
    <div class="wr-head"><p class="mg-eyebrow">Good to have</p><h2>Utilities and helpful links</h2></div>
    <article class="wr-bt" id="buildertrend">
      <a class="wr-bt-logo" href="https://buildertrend.net/" target="_blank" rel="noopener" aria-label="Sign in to Buildertrend"><img src="/assets/img/buildertrend-logo.svg" alt="Buildertrend" width="250" height="54" loading="lazy"></a>
      <div class="wr-bt-body">
        <h3>Your Buildertrend account</h3>
        <p>Buildertrend is where you reviewed and approved your design selections while we built your home. Sign in with the same email and password to look back at the selections you approved.</p>
        <p class="wr-bt-note">Forgot your password? Use the &ldquo;Forgot your password?&rdquo; link on the sign in page.</p>
        ''' + pending("Anything else homeowners should use Buildertrend for after closing, and whether their login stays active.") + '''
      </div>
      <a class="btn" href="https://buildertrend.net/" target="_blank" rel="noopener">Sign in to Buildertrend</a>
    </article>
    <div class="wr-links-grid">''' + links_html + '''</div>
    <article class="wr-pro"><img class="wr-logo wr-pro-logo" src="/assets/img/partners/suhba.png" alt="" width="270" height="137" loading="lazy"><div><h3>Need a professional for something outside your warranty?</h3><p>The Southern Utah Home Builders Association keeps a directory of local professionals, so you can choose who you would like to work with.</p></div><a class="btn" href="https://members.suhba.com/list" target="_blank" rel="noopener">Find a professional</a></article>
  </div>
</section>
<section class="dvn-faq wr-faq" id="faq">
  <div class="wrap dvn-faq-grid">
    <div class="dvn-faq-head"><p class="mg-eyebrow">Questions</p><h2>Warranty FAQ</h2><a class="btn" href="mailto:''' + CARE + '''">Email Customer Care</a></div>
    <div class="dvn-faq-list">''' + "".join(faq(q, a) for q, a in wr_faqs) + '''</div>
  </div>
</section>
<section class="mg-cta wr-cta">
  <div class="mg-cta-bg" aria-hidden="true">''' + img("/assets/img/mortgage/patio.webp", "", sizes="100vw") + '''</div>
  <div class="wrap mg-cta-inner">
    <h2>Now go enjoy it</h2>
    <p>Nobody acts their age here.</p>
    <div class="mg-btns"><a class="btn" href="mailto:''' + CARE + '''">Email Customer Care</a><a class="btn mg-ghost-light" href="''' + P210 + '''" target="_blank" rel="noopener">Open the 2-10 portal</a></div>
    <p class="wr-team"><strong>Your SunRiver Firelight Customer Care Team</strong><span>''' + CARE + '''</span></p>
    <div class="wr-sigs">
      <p><img src="/assets/img/warranty/sig-janeen-langford.png" alt="" width="720" height="161" loading="lazy"><strong>Janeen Langford</strong><span>Design Manager</span></p>
      <p><img src="/assets/img/warranty/sig-skyler-stephens.png" alt="" width="720" height="162" loading="lazy"><strong>Skyler Stephens</strong><span>Construction Manager</span></p>
    </div>
  </div>
</section>''', body_class="mg-page wr-page")

    # ============================================================== ENERGY
    add("/energy", "Energy Efficient Homes", "How SunRiver builds energy efficient homes, measured with the HERS Index and verified by independent testing.", "homes", '''
%s
<section class="section">
  <div class="wrap split wide-text">
    <div class="stack"><h2 class="display">What is an energy efficient <span class="yellow">home?</span></h2><hr class="rule">
      <p class="lede">A comfortable home is a high performing home, and that means being energy efficient. Since the early 2000s, SunRiver Construction has made energy efficiency a top priority in every home it builds.</p></div>
    <div class="photo plain">%s</div>
  </div>
</section>
<section class="section sand">
  <div class="wrap grid cols-2" style="align-items:start">
    <div class="card"><p class="eyebrow">HERS Rating</p><h3>Measured, not guessed.</h3><hr class="rule short"><p>SunRiver uses the Home Energy Rating System Index, or HERS rating, on every home in the community. It is the industry standard for measuring a home's energy efficiency: the lower the HERS rating, the more efficient the home.</p></div>
    <div class="card"><p class="eyebrow">Thorough home testing</p><h3>Tested for airtightness.</h3><hr class="rule short"><p>Home Energy Rater Kim Ewers consults with homebuilders on how to improve the performance of the homes they build. Blower door and duct leakage tests show how airtight construction is. Air that leaks out has to be replaced by outside air that must be cooled again, and lost A/C air is one of the biggest energy wasters in a home.</p></div>
  </div>
</section>
<section class="section">
  <div class="wrap split">
    <div class="photo ratio-43 shadow">%s</div>
    <div class="stack"><p class="eyebrow">Live In</p><h2 class="display">Built to keep you comfortable.</h2><hr class="rule"><p class="lede">Low-e windows, concrete roof tiles and hybrid gas and electric heating and cooling come standard in every SunRiver home.</p><div class="btn-row">%s</div></div>
  </div>
</section>
%s''' % (full_hero("Energy efficient homes", eyebrow="How We Build", src=V("hero.1irv6-1-qgzsa.png")), img(V("hers-arrow.2ho2zyizzj715.png"), "HERS Index scale from zero energy home to standard new home, with a SunRiver home score highlighted"),
         img("/assets/img/energy-blower-door.webp?v=2", "A blower door pressure and flow gauge set up for a home airtightness test", attrs='style="object-position:50% 50%"'), btn("See Floor Plans", "/floor-plans"), chat_section()))

    # ============================================================== INCENTIVES
    offers = [(S("4edfb3b104b35d496a67f074dff826f2fe6c00b1-80x80.png"), "2 Years of HOA Paid by SunRiver", "Founding Members enjoy two full years of HOA dues covered by SunRiver, a $4,800 value just for joining early."),
              (S("7710fce952588e0410ff8a5ec1c14d741c80bc4c-80x80.webp"), "$10,000 Design Center Credit", "Start a new build and receive a $10,000 credit toward your home finishes, upgrades and personal touches at the SunRiver Design Center."),
              (S("758de1a49f26315d86a9bbcb3b26e5101d24f0a8-80x80.webp"), "Washer &amp; Dryer Included", "Close on a move-in ready home during the current offer window and receive a brand-new washer and dryer at no extra cost. Ask a sales agent for the current deadline.")]
    offers_html = "".join('<div class="offer-card">%s<h3>%s</h3><p>%s</p></div>' % (img(i, "", "offer-icon"), t, d) for i, t, d in offers)
    add("/incentives", "Incentives", "Current offers for new SunRiver Firelight homebuyers, including two years of HOA dues paid and a $10,000 Design Center credit.", "homes", '''
%s
<section class="section">
  <div class="wrap stack-lg">
    <div class="center stack"><h2 class="display">For new SunRiver Firelight <span class="yellow">homebuyers</span></h2><hr class="rule center"></div>
    <div class="grid cols-3">%s</div>
    <p class="note center">*Current offers only apply to the first 74 lots within the SunRiver Firelight community.</p>
    <div class="center">%s</div>
  </div>
</section>
<section class="section sand">
  <div class="wrap split">
    <div class="grid cols-2"><div class="photo ratio-23 shadow">%s</div><div class="photo ratio-23 shadow">%s</div></div>
    <div class="stack">
      <h2 class="display">Join the SunRiver Firelight <span class="yellow">Founders Club</span></h2><hr class="rule">
      <p class="lede">Limited to the first 74 homeowners. Exclusive benefits include:</p>
      %s
      <div class="btn-row">%s</div>
    </div>
  </div>
</section>
%s''' % (sand_hero("Incentives", "SunRiver Firelight current offers", src=V("hero.2h_vl62bxoy8t.jpg"), alt="SunRiver Firelight homes with red rock mountains behind"), offers_html, btn("View Move-In Ready Homes", "/homes-for-sale"),
         simg("d9ab6fb431a69357ceac184260508988c17b1498-1000x1500.jpg", "SunRiver members at SunRiver Firelight", 600, sizes="25vw"),
         simg("59eed49c03774313b75eafb9a0b4e31556bad280-1354x1458.webp", "SunRiver Firelight home interior", 600, sizes="25vw"),
         star_list(["<strong>Zero HOA fees for 2 full years.</strong> SunRiver pays your HOA dues for you.",
                    "<strong>First pick of premium homesites.</strong> Best locations, largest homesites.",
                    "<strong>Introductory pricing.</strong> There's no better time than now."]),
         btn("Learn about the Founders Club", "/founders-club"), chat_section()))

    # ============================================================== REALTOR BENEFITS
    rb = [("Paid at the Start", "SunRiver pays your commission at the start of construction, when your client makes their down payment. Ask our Sales Manager for current commission details."),
          ("Building a Home", "Building is the only way to get your buyer exactly what they want. Our onsite design team keeps the process efficient and simple."),
          ("Move-In Ready Homes", "Buyers are often on a timeline. We keep many of our most popular plans completed or close to completion, so you can close in 30 days or less."),
          ("Proven Product", "Active adult living fits Southern Utah perfectly. With the full amenity package SunRiver is known for and over 50 clubs and groups, your buyers will truly live young."),
          ("Live a Little Closer", "SunRiver Firelight is 24 minutes from St. George and much closer to what makes this area amazing: Zion, Cedar City and Brian Head. At 3,500 feet, the temperatures are cooler, with no snow to shovel."),
          ("Proven Partnership", "SunRiver has built over 2,600 homes with the help of Washington County Realtors. We work well together and protect the relationship you have with your client.")]
    rb_html = "".join('<div class="card"><h3>%s</h3><hr class="rule short"><p>%s</p></div>' % x for x in rb)
    add("/realtor-benefits", "Realtor Benefits", "Partner with Southern Utah's premier 55+ builder. Why Realtors love selling SunRiver Firelight.", "", '''
%s
<section class="section">
  <div class="wrap stack-lg">
    <div class="split"><h2 class="display">SunRiver <span class="yellow">loves Realtors!</span></h2><p class="lede">Buyers deserve representation, your unbiased opinion and your local expertise.</p></div>
    <div class="grid cols-3">%s</div>
  </div>
</section>
<section class="section sand">
  <div class="wrap narrow center stack">
    <h2 class="display">Bring your clients <span class="yellow">home</span></h2><hr class="rule center">
    <p class="lede">Schedule a tour of our model homes and see the SunRiver difference.</p>
    <div class="btn-row" style="justify-content:center">%s</div>
  </div>
</section>''' % (sand_hero("Selling with SunRiver", "Partner with Southern Utah's premier 55+ builder and grow your business.", "", "h1", V("hero.1zxyn0xsm69_i.jpg"), "SunRiver members enjoying the outdoors"), rb_html, btn("Contact Us", "/contact-us#team")))

    # ============================================================== AMENITIES VIDEO
    add("/amenities-video", "The Future Heart of SunRiver Firelight", "Phase 1 of the SunRiver Firelight Clubhouse is underway: a fitness center, the Clubhouse, a lap pool and four pickleball courts.", "life", '''
%s
<section class="section">
  <div class="wrap split">
    <div class="stack">
      <p class="lede">Phase 1 of the Clubhouse at SunRiver Firelight is now underway, and for the first time you can take a look inside what's coming.</p>
      <p>Designed to bring neighbors together, this first phase includes a fitness center and the Clubhouse, a lap pool and four pickleball courts.</p>
      <h2 class="h3">A place to gather</h2>
      <p>The Clubhouse is being designed as the center of community life: the place where SunRiver members meet friends, stay active, join clubs and groups, and enjoy everything that makes SunRiver Firelight special.</p>
    </div>
    <div class="photo ratio-43 shadow">%s</div>
  </div>
</section>
<section class="section sand">
  <div class="wrap stack-lg">
    <div class="center stack"><h2 class="display">Phase 1 amenities <span class="yellow">include</span></h2><hr class="rule center"></div>
    <div class="star-grid cols-3">
      <div class="star-item"><h3>Fitness Center &amp; the Clubhouse</h3><p>A welcoming space for exercise, events, clubs and everyday connection.</p></div>
      <div class="star-item"><h3>Lap Pool</h3><p>Perfect for swimming, relaxing and enjoying the Southern Utah sunshine.</p></div>
      <div class="star-item"><h3>Four Pickleball Courts</h3><p>A place for fun, activity and friendly competition.</p></div>
    </div>
    <p class="center lede" style="margin-inline:auto">Construction has already begun, and now is the perfect time to be among the first to experience it.</p>
    <div class="center">%s</div>
  </div>
</section>
%s''' % (sand_hero("SunRiver Firelight", "The future heart of SunRiver Firelight", "Explore Phase 1 of the SunRiver Firelight Clubhouse, including a fitness center, lap pool and pickleball courts.", src=S("00a771c4786df837151167618e14dcacac89a759-2048x1506.webp", 2400), alt="Rendering of the SunRiver Firelight Clubhouse"),
         simg("00a771c4786df837151167618e14dcacac89a759-2048x1506.webp", "Rendering of the SunRiver Firelight Clubhouse", 1000, sizes="(max-width: 860px) 100vw, 50vw"),
         btn("Talk with an Agent", "/contact-us"), chat_section()))

    # ============================================================== LIVE IN / OUT / ON
    lives = [
        ("/live-in", "Live In", "Floor Plans. The Design Center. How We Build.", V("live-in.0-iialxva3p9u.jpg"),
         "Homes built for the way you actually live: open kitchens for gathering, hobby rooms for picking things back up, and extended garages for the gear.",
         [("Floor Plans", "Seven plans, five of them open as model homes.", "/floor-plans"), ("Homes for Sale", "Move-in ready homes at SunRiver Firelight.", "/homes-for-sale"),
          ("Energy Efficient Homes", "How the homes are built.", "/energy"), ("Incentives", "Current offers for new homebuyers.", "/incentives")]),
        ("/live-out", "Live Out", "Southern Utah. Trails and Nearby Adventure.", V("hike.07ka4q1elcjrm.jpg"),
         "Zion is 31 minutes from SunRiver Firelight. Snow Canyon is closer. Six national parks are within a few hours, and trails leave right from the neighborhood.",
         [("Southern Utah", "Zion, Snow Canyon and the region around the community.", "/southern-utah"), ("Why SunRiver?", "The lifestyle, in one place.", "/why-sunriver"),
          ("Bucketlist Living", "Trips, trails and days out from the blog.", "/bucketlistliving"), ("Discovery Villas", "Stay three days and two nights and explore.", "/discovery-villas")]),
        ("/live-on", "Live On", "Clubs and Activities. Events Calendar. Bucketlist.", V("live-on.2kwzvtocledst.jpg"),
         "Real friendships don't happen by accident, so we build the conditions for them. Over 60 clubs and groups, and a calendar that stays full.",
         [("Why SunRiver?", "Clubs, groups and the people who make the place.", "/why-sunriver"), ("Bucketlist Living", "Stories and events from SunRiver members.", "/bucketlistliving"),
          ("The Clubhouse", "The future heart of SunRiver Firelight.", "/amenities-video"), ("Founders Club", "Help shape the community from day one.", "/founders-club")]),
    ]
    for path, t, sub, pic, intro, links in lives:
        links_html = "".join('<a class="hub-link" href="%s"><strong>%s</strong><span>%s</span></a>' % (h, a, b) for a, b, h in links)
        add(path, t, "%s at SunRiver: %s" % (t, sub), "life", '''
%s
<section class="section">
  <div class="wrap split">
    <div class="photo ratio-43 shadow">%s</div>
    <div class="stack"><h2 class="display">%s</h2><hr class="rule"><p class="lede">%s</p></div>
  </div>
</section>
<section class="section sand">
  <div class="wrap stack-lg">
    <div class="center stack"><h2 class="h2">Start exploring</h2><hr class="rule center"></div>
    <div class="hub-links">%s</div>
  </div>
</section>
%s''' % (sand_hero("Life at SunRiver", t, sub, src=pic, alt="%s at SunRiver" % t), img(pic, "%s at SunRiver" % t, loading="eager"), t, intro, links_html, chat_section()))

    # ============================================================== PRIVACY POLICY
    add("/privacy-policy", "Privacy Policy", "SunRiver Communities privacy policy and SMS terms.", "", PRIVACY.replace("%s", full_hero("Privacy Policy", "Effective Date: January 1, 2026"), 1))

    # ============================================================== 404
    add("/404", "Page Not Found", "This page could not be found.", "", '''
%s
<section class="section tight"><div class="wrap center"><div class="btn-row" style="justify-content:center">%s%s</div></div></section>''' % (
        sand_hero("Page not found", "Looks like you took a wrong trail.", "The page you're looking for isn't here. Head back to the start or reach out and we'll point you the right way."),
        btn("Back to start", "/"), btn("Contact Us", "/contact-us", "blue-btn")))


PRIVACY = '''
%s
<section class="section">
  <div class="wrap narrow legal">
    <p>At SunRiver, we are committed to protecting your privacy. This Privacy Policy outlines how we collect, use, store, and safeguard your information when you visit our website or engage with us online.</p>
    <h2>Information We Collect</h2>
    <p>We may collect the following types of information:</p>
    <p><strong>1. Personal Information.</strong> When you fill out a form, request information, schedule a tour, or contact us, we may collect personal details such as:</p>
    ''' + ul(["Name", "Email address", "Phone number", "Mailing address", "Preferences related to home buying, communities, or services"]) + '''
    <p><strong>2. Non-Personal Information.</strong> When you browse our website, we may collect anonymous data such as:</p>
    ''' + ul(["Browser type", "IP address", "Device type", "Pages visited", "Time spent on the site", "Referring websites"]) + '''
    <p>This data is used to improve website performance, content, and user experience.</p>
    <h2>How We Use Your Information</h2>
    <p>We use collected information to:</p>
    ''' + ul(["Respond to your inquiries and provide customer service", "Send updates, promotional materials, or newsletters (you can opt out at any time)", "Improve our website, services, and marketing efforts", "Track and analyze website usage to enhance user experience", "Personalize your interaction with SunRiver Firelight and other SunRiver communities"]) + '''
    <h2>Sharing of Information</h2>
    <p>We do not sell, rent, or lease your personal information to third parties.</p>
    <p>We may share your information with trusted service providers who assist us in operating our website, marketing, or customer support, under strict confidentiality agreements.</p>
    <p>We may also disclose information when required to do so by law or in connection with a legal obligation, investigation, or government request.</p>
    <h2>Cookies and Tracking Technologies</h2>
    <p>Our website uses cookies and other tracking tools (such as Google Analytics) to collect and store certain information automatically. Cookies help us improve functionality, remember your preferences, and analyze traffic patterns.</p>
    <p>You can control cookie settings through your browser and choose to disable cookies, though some features of the site may not function properly without them.</p>
    <h2>Email Communications</h2>
    <p>By providing your email address, you consent to receive occasional marketing and informational emails from SunRiver. You may unsubscribe at any time by clicking the link at the bottom of any email.</p>
    <h2>Data Security</h2>
    <p>We take reasonable measures to protect your personal data from unauthorized access, loss, or misuse. However, no method of transmission over the internet is completely secure, and we cannot guarantee absolute security.</p>
    <h2>Your Rights and Choices</h2>
    <p>You have the right to:</p>
    ''' + ul(["Access, correct, or delete your personal information", "Opt out of marketing communications", "Request details about the data we collect or how it's used"]) + '''
    <p>To make a request or update your preferences, please contact us at <a href="mailto:info@sunriver.com">info@sunriver.com</a>.</p>
    <h2>Children's Privacy</h2>
    <p>SunRiver.com is intended for users age 18 and older. We do not knowingly collect personal information from children under 13. If we become aware that such data has been collected, we will delete it promptly.</p>
    <h2>Changes to This Policy</h2>
    <p>We may update this Privacy Policy occasionally to reflect changes in our practices or legal requirements. The most current version will always be posted here, with the effective date at the top.</p>
    <h2>SMS/Text Messaging Terms and Conditions</h2>
    <p><strong>Consent to Receive SMS Messages:</strong> If you consent to receive SMS communications from SunRiver, you agree to receive property updates, community announcements, appointment reminders, promotional offers, and customer service text messages from us.</p>
    <p><strong>How to Opt-Out:</strong> Reply STOP to unsubscribe from SMS messages at any time.</p>
    <p><strong>How to Get Help:</strong> Reply HELP for assistance or contact us at info@sunriver.com.</p>
    <p><strong>Message and Data Rates:</strong> Msg&amp;Data rates may apply according to your mobile carrier's plan.</p>
    <p><strong>Message Frequency:</strong> Messaging frequency may vary based on your interactions with us and community updates.</p>
    <p><strong>Information Collected via SMS:</strong> When you opt in to SMS communications, we collect:</p>
    ''' + ul(["Your mobile phone number", "Your name (if provided)", "Property preferences and inquiry details", "Your interaction history with our SMS service"]) + '''
    <p><strong>How We Use Your SMS Information:</strong></p>
    ''' + ul(["To send requested property information and updates about SunRiver Firelight", "To provide customer service and respond to your inquiries", "To send appointment reminders for tours and meetings", "To share community news and development updates", "To send promotional offers for SunRiver properties (if you have opted in)"]) + '''
    <p><strong>Sharing of SMS Information:</strong> No mobile opt-in message consent will be shared with third parties or affiliates for marketing purposes. We may share your information with service providers who assist in delivering SMS services, but they are contractually obligated to keep your information confidential and use it only for providing services to us.</p>
    <p><strong>Your Consent:</strong> By opting in to receive SMS messages, you confirm that you are the mobile account holder or have authorization to receive texts at the provided number.</p>
    <h2>How We Share Your Information</h2>
    <p>We do not sell your personal information to third parties. We may share your information in the following circumstances:</p>
    <p><strong>Service Providers:</strong> We may share your information with trusted third-party service providers who assist us with website hosting, email delivery, SMS messaging, customer relationship management, and other business operations. These providers are contractually obligated to protect your information and use it only for the purposes we specify.</p>
    <p><strong>Legal Requirements:</strong> We may disclose your information if required by law, court order, or government regulation, or if we believe disclosure is necessary to protect our rights or the safety of others.</p>
    <p><strong>Business Transfers:</strong> If SunRiver is involved in a merger, acquisition, or sale of assets, your information may be transferred as part of that transaction.</p>
    <p><strong>With Your Consent:</strong> We may share your information with third parties when you have given us explicit permission to do so.</p>
    <p>We implement reasonable security measures to protect your personal information from unauthorized access, disclosure, alteration, or destruction. However, no method of transmission over the internet or electronic storage is completely secure, and we cannot guarantee absolute security.</p>
    <p>You have the following rights regarding your personal information:</p>
    <p><strong>Access and Correction:</strong> You may request access to or correction of your personal information by contacting us at info@sunriver.com.</p>
    <p><strong>Opt-Out of Marketing:</strong> You may opt out of marketing emails by clicking the "unsubscribe" link in any marketing email or by contacting us directly. You may opt out of SMS messages by replying STOP.</p>
    <p><strong>Do Not Track:</strong> Our website does not currently respond to "Do Not Track" signals from browsers.</p>
    <h2>Third-Party Links</h2>
    <p>Our website may contain links to third-party websites. We are not responsible for the privacy practices of these external sites. We encourage you to review the privacy policies of any third-party websites you visit.</p>
    <h2>Changes to This Privacy Policy</h2>
    <p>We may update this Privacy Policy from time to time. Any changes will be posted on this page with an updated effective date. We encourage you to review this Privacy Policy periodically.</p>
    <h2>Contact Us</h2>
    <p>For questions about this Privacy Policy or your personal data, contact:<br>SunRiver Communities<br>1404 W Sun River Pkwy, Suite #200<br>St. George, UT 84790<br>Email: <a href="mailto:info@sunriver.com">info@sunriver.com</a><br>Website: www.sunriver.com</p>
  </div>
</section>'''
