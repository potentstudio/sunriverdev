// SunRiver site interactions: header menu, forms, galleries, lightbox, homes-for-sale filters.
(function () {
  // ---------- Header
  var header = document.querySelector('.site-header');
  if (header) {
    var toggle = header.querySelector('.menu-toggle');
    if (toggle) {
      // Mobile: the menu button opens the full-screen menu sheet (Figma "Mobile Nav")
      var sheet = document.getElementById('m-nav');
      var openSheet = function () {
        if (!sheet) return;
        sheet.hidden = false; void sheet.offsetWidth; sheet.classList.add('is-open');
        document.body.classList.add('m-nav-lock'); toggle.setAttribute('aria-expanded', 'true');
        var c = sheet.querySelector('.m-nav-close'); if (c) c.focus();
      };
      var closeSheet = function () {
        if (!sheet || sheet.hidden) return;
        sheet.classList.remove('is-open'); document.body.classList.remove('m-nav-lock'); toggle.setAttribute('aria-expanded', 'false');
        setTimeout(function () { if (!sheet.classList.contains('is-open')) sheet.hidden = true; }, 300);
        toggle.focus();
      };
      toggle.setAttribute('aria-controls', 'm-nav');
      toggle.addEventListener('click', openSheet);
      if (sheet) {
        sheet.querySelector('.m-nav-close').addEventListener('click', closeSheet);
        // a tap on the dimmed page around the card closes the menu
        sheet.addEventListener('click', function (e) { if (e.target === sheet || (e.target.classList && e.target.classList.contains('m-nav-bar'))) closeSheet(); });
        sheet.querySelectorAll('a').forEach(function (a) { a.addEventListener('click', function () { if (a.hash && a.pathname === location.pathname) closeSheet(); }); });
        document.addEventListener('keydown', function (e) { if (e.key === 'Escape') closeSheet(); });
        // drill-down: Life at SunRiver slides to its own panel, Back slides home
        var panels = sheet.querySelectorAll('.m-nav-panel');
        var goPanel = function (name, byKeyboard) {
          sheet.classList.toggle('at-life', name === 'life');
          sheet.classList.toggle('at-homes', name === 'homes');
          panels.forEach(function (p) { var on = p.getAttribute('data-panel') === name; p.inert = !on; p.setAttribute('aria-hidden', on ? 'false' : 'true'); });
          sheet.querySelectorAll('.m-nav-row[data-go]').forEach(function (o) { o.setAttribute('aria-expanded', o.getAttribute('data-go') === name ? 'true' : 'false'); });
          var f = sheet.querySelector('.m-nav-panel[data-panel="' + name + '"] ' + (name !== 'main' ? '.m-nav-back' : '.m-nav-row')); if (f && byKeyboard) setTimeout(function () { f.focus({ preventScroll: true }); }, 60);  // only keyboard users get focus moved (a tap left a yellow focus box on Life at SunRiver)
        };
        sheet.querySelectorAll('[data-go]').forEach(function (b) { b.addEventListener('click', function (e) { goPanel(b.getAttribute('data-go'), e.detail === 0); if (e.detail !== 0) b.blur(); }); });
        toggle.addEventListener('click', function () { goPanel('main'); var c = sheet.querySelector('.m-nav-close'); if (c) c.focus(); });
      }
    }
    var navItems = header.querySelectorAll('.nav-item[data-open]');
    var closeAll = function (except) {
      navItems.forEach(function (it) {
        if (it !== except) {
          it.setAttribute('data-open', 'false');
          var b = it.querySelector('button.nav-link');
          if (b) b.setAttribute('aria-expanded', 'false');
        }
      });
    };
    var hoverable = window.matchMedia('(hover: hover) and (min-width: 1021px)');
    navItems.forEach(function (item) {
      var btn = item.querySelector('button.nav-link');
      if (!btn) return;
      btn.addEventListener('click', function (e) {
        e.stopPropagation();
        var open = item.getAttribute('data-open') === 'true';
        closeAll(item);
        item.setAttribute('data-open', String(!open));
        btn.setAttribute('aria-expanded', String(!open));
      });
      var t;
      item.addEventListener('mouseenter', function () { if (!hoverable.matches) return; clearTimeout(t); closeAll(item); item.setAttribute('data-open', 'true'); btn.setAttribute('aria-expanded', 'true'); });
      item.addEventListener('mouseleave', function () { if (!hoverable.matches) return; t = setTimeout(function () { item.setAttribute('data-open', 'false'); btn.setAttribute('aria-expanded', 'false'); }, 160); });
    });
    // Menu photos: the dropdown photos ship with data-src, so no page downloads them up front. They load once,
    // the first time a visitor goes to open the menu (pointer over the nav item, keyboard focus, or the first
    // tap or click on its button). Phones never show the photo slot, so there they never load at all.
    header.querySelectorAll('.pill-drop').forEach(function (drop) {
      var pending = drop.querySelectorAll('img[data-src]');
      var item = drop.closest('.nav-item'), slot = drop.querySelector('.pill-drop-photo');
      if (!pending.length || !item || !slot) return;
      var events = ['pointerenter', 'focusin', 'click'];
      var load = function () {
        if (getComputedStyle(slot).display === 'none') return;   // hidden at this width: try again on the next intent
        pending.forEach(function (im) { im.src = im.getAttribute('data-src'); im.removeAttribute('data-src'); });
        events.forEach(function (ev) { item.removeEventListener(ev, load); });
      };
      events.forEach(function (ev) { item.addEventListener(ev, load); });
    });
    // Life at SunRiver dropdown: the photo follows the item under the pointer (or keyboard focus).
    header.querySelectorAll('.pill-drop').forEach(function (drop) {
      var shots = drop.querySelectorAll('.pd-shot');
      var show = function (i) {
        if (drop.getAttribute('data-active') === i) return;
        drop.setAttribute('data-active', i);
        shots.forEach(function (s) { s.classList.toggle('is-on', s.getAttribute('data-i') === i); });
      };
      drop.querySelectorAll('ul a[data-i]').forEach(function (a) {
        var i = a.getAttribute('data-i');
        a.addEventListener('mouseenter', function () { show(i); });
        a.addEventListener('focus', function () { show(i); });
      });
    });
    // Glide (option 3): one white card behind both dropdowns. It fades in under the first menu you open,
    // then slides and resizes to the next one as you move across the nav; the links slide in from that side.
    var glPill = header.querySelector('.pill-nav'), glMorph = glPill && glPill.querySelector('.pill-morph');
    if (glMorph) {
      glPill.classList.add('has-morph');
      var glOrder = Array.prototype.slice.call(navItems), glCur = null;
      var glBox = function (el) {  // position of a dropdown inside the pill, ignoring its transforms
        var x = 0, y = 0, n = el;
        while (n && n !== glPill) { x += n.offsetLeft; y += n.offsetTop; n = n.offsetParent; }
        return { x: x, y: y, w: el.offsetWidth, h: el.offsetHeight };
      };
      var glPlace = function (drop) {
        var b = glBox(drop);
        glMorph.style.transform = 'translate(' + b.x + 'px,' + b.y + 'px)';
        glMorph.style.width = b.w + 'px'; glMorph.style.height = b.h + 'px';
      };
      var glSync = function () {
        var open = null;
        glOrder.forEach(function (it) { if (it.getAttribute('data-open') === 'true') open = it; });
        if (open === glCur) return;
        var prev = glCur; glCur = open;
        if (!open) { glMorph.classList.remove('is-open', 'is-ready'); return; }
        var drop = open.querySelector('.pill-drop');
        if (!drop) return;
        drop.classList.remove('pd-leave-l', 'pd-leave-r', 'pd-enter-l', 'pd-enter-r');
        if (!prev) {
          glMorph.classList.remove('is-ready'); glPlace(drop); void glMorph.offsetWidth;
          glMorph.classList.add('is-open');
          requestAnimationFrame(function () { glMorph.classList.add('is-ready'); });
          return;
        }
        var right = glOrder.indexOf(open) > glOrder.indexOf(prev);
        var old = prev.querySelector('.pill-drop');
        if (old) { old.classList.remove('pd-enter-l', 'pd-enter-r'); old.classList.add(right ? 'pd-leave-l' : 'pd-leave-r'); }
        void drop.offsetWidth;
        drop.classList.add(right ? 'pd-enter-r' : 'pd-enter-l');
        glPlace(drop);
      };
      var glMo = new MutationObserver(glSync);
      glOrder.forEach(function (it) { glMo.observe(it, { attributes: true, attributeFilter: ['data-open'] }); });
      window.addEventListener('resize', function () { if (glCur) { var d = glCur.querySelector('.pill-drop'); if (d) glPlace(d); } });
    }
    document.addEventListener('click', function (e) { if (!header.contains(e.target)) closeAll(null); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') { closeAll(null); header.setAttribute('data-menu', 'closed'); } });
  }

  var reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // ---------- Header on scroll: logo and nav scroll away with the page. Past that point the nav pill (without the
  // logo) is fixed to the top and moves with your scrolling (Clark, Nov 2026): scroll up 30px and 30px of it slides
  // into view, scroll down and it slides away at the same speed, like a phone browser's toolbar. When scrolling stops
  // part-way it settles to fully shown or fully hidden. At the very top the full header (logo included) is back in place.
  if (header) {
    var lastY = window.scrollY || 0, ticking = false, H = function () { return header.offsetHeight + 40; };
    var off = 0, hideH = 0, settleT = null; // off: how many px of the fixed header are pushed off the top (0 shown, hideH hidden)
    var setOff = function (v, anim) {
      off = v;
      header.classList.toggle('is-anim', !!anim && !reduced);
      header.classList.toggle('is-shown', off < hideH);
      header.style.transform = 'translateY(' + (-off) + 'px)';
    };
    var settle = function () { if (header.classList.contains('is-fixed') && off > 0 && off < hideH) setOff(off < hideH / 2 ? 0 : hideH, true); };
    var onScroll = function () {
      ticking = false;
      var y = window.scrollY || window.pageYOffset, dy = y - lastY;
      lastY = y;
      var menuOpen = header.getAttribute('data-menu') === 'open';
      if (y <= 4) {
        header.classList.remove('is-fixed', 'is-shown', 'is-anim');
        header.style.transform = ''; off = 0;
      } else if (!header.classList.contains('is-fixed')) {
        if (y > H()) { header.classList.add('is-fixed'); hideH = Math.ceil(header.offsetHeight * 1.1); setOff(hideH); }
      } else if (dy !== 0 && !menuOpen) {
        setOff(Math.max(0, Math.min(hideH, off + dy)));
        if (dy > 0 && off > 8) header.querySelectorAll('.nav-item[data-open="true"]').forEach(function (n) { n.setAttribute('data-open', 'false'); var b = n.querySelector('.nav-link'); if (b) b.setAttribute('aria-expanded', 'false'); });
        clearTimeout(settleT); settleT = setTimeout(settle, 160);
      }
    };
    window.addEventListener('scroll', function () { if (!ticking) { ticking = true; requestAnimationFrame(onScroll); } }, { passive: true });
    window.addEventListener('resize', function () { if (header.classList.contains('is-fixed')) { var was = off >= hideH; hideH = Math.ceil(header.offsetHeight * 1.1); setOff(was ? hideH : Math.min(off, hideH)); } });
    onScroll();
  }

  // ---------- Content settles in once as it scrolls into view (skipped for reduced motion
  // and for anything already on screen when the page loads).
  if (!reduced && 'IntersectionObserver' in window) {
    var groups = ['.fp-grid', '.home-grid', '.grid', '.post-grid', '.h4-live-cards', '.fah-links-grid', '.h4-steps', '.hd-bottom', '.like-row', '.team-grid', '.star-grid', '.amenities', '.hub-links'];
    var singles = 'main section h2, main .lede, main .split > *, .hd-desc, .h4-years-stage > *, .h4-sky h2, .chat .wrap > *';
    var items = [];
    document.querySelectorAll(groups.join(',')).forEach(function (g) {
      Array.prototype.forEach.call(g.children, function (c, i) { c.dataset.rvDelay = Math.min(i % 4, 3) * 70; items.push(c); });
    });
    document.querySelectorAll(singles).forEach(function (el) {
      if (el.closest('.site-header') || items.some(function (it) { return it === el || it.contains(el) || el.contains(it); })) return;
      items.push(el);
    });
    var fold = window.innerHeight;
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (!e.isIntersecting) return;
        var el = e.target;
        io.unobserve(el);
        el.style.transitionDelay = (el.dataset.rvDelay || 0) + 'ms';
        el.classList.add('in');
        var done = function () { el.classList.remove('rv', 'in'); el.style.transitionDelay = ''; el.removeEventListener('transitionend', done); };
        el.addEventListener('transitionend', done);
        setTimeout(done, 1400);
      });
    }, { rootMargin: '0px 0px -5% 0px', threshold: 0.08 });
    items.forEach(function (el) {
      if (el.hidden || el.getBoundingClientRect().top < fold) return;
      el.classList.add('rv');
      io.observe(el);
    });
  }

  // ---------- Hero video: respect reduced motion
  var vid = document.querySelector('.home-hero-media');
  if (vid && window.matchMedia('(prefers-reduced-motion: reduce)').matches) { vid.removeAttribute('autoplay'); vid.pause(); }

  // ---------- Phone fields: every input[type=tel] formats itself as (xxx) xxx-xxxx while it is typed, pasted or
  // filled in by the browser. A number that starts with "+" and is not +1 is left exactly as typed (international).
  function phoneFormat(raw) {
    var d = String(raw).replace(/\D/g, '');
    if (d.length > 10 && d.charAt(0) === '1') d = d.slice(1); // a leading US country code from autofill or paste
    d = d.slice(0, 10);
    if (!d) return '';
    if (d.length < 4) return '(' + d;
    if (d.length < 7) return '(' + d.slice(0, 3) + ') ' + d.slice(3);
    return '(' + d.slice(0, 3) + ') ' + d.slice(3, 6) + '-' + d.slice(6);
  }
  function phoneInternational(v) { v = v.replace(/^\s+/, ''); return v.charAt(0) === '+' && !/^\+\s*1(\D|$)/.test(v) && !/^\+\s*1\d/.test(v); }
  function phoneApply(el, e) {
    var v = el.value;
    if (phoneInternational(v)) { el.removeAttribute('maxlength'); return; }
    var caret = el.selectionStart == null ? v.length : el.selectionStart;
    var before = v.slice(0, caret).replace(/\D/g, '').length; // digits to the left of the cursor
    var digits = v.replace(/\D/g, '');
    // Backspace over a bracket, space or dash would otherwise do nothing: take the digit in front of it instead
    if (e && e.inputType === 'deleteContentBackward' && el._phoneDigits === digits && before > 0) {
      digits = digits.slice(0, before - 1) + digits.slice(before); before -= 1;
    }
    if (digits.length > 10 && digits.charAt(0) === '1') { digits = digits.slice(1); before = Math.max(0, before - 1); }
    var out = phoneFormat(digits);
    el._phoneDigits = out.replace(/\D/g, '');
    if (out !== v) el.value = out;
    if (document.activeElement === el && el.setSelectionRange) {
      var pos = 0, seen = 0;
      while (pos < out.length && seen < before) { if (/\d/.test(out.charAt(pos))) seen++; pos++; }
      if (before >= el._phoneDigits.length) pos = out.length; // typing at the end: stay after the bracket or dash
      try { el.setSelectionRange(pos, pos); } catch (err) { /* some browsers do not allow it on type=tel */ }
    }
  }
  document.addEventListener('input', function (e) { var el = e.target; if (el && el.tagName === 'INPUT' && el.type === 'tel') phoneApply(el, e); });
  document.addEventListener('change', function (e) { var el = e.target; if (el && el.tagName === 'INPUT' && el.type === 'tel') phoneApply(el); });
  Array.prototype.forEach.call(document.querySelectorAll('input[type="tel"]'), function (el) {
    el.setAttribute('inputmode', 'tel');
    if (el.value) phoneApply(el); // a value the browser restored or filled in before this script ran
  });

  // ---------- Forms: every form with data-hs-form posts to the HubSpot form of that id (the same forms the old
  // sunriver.com embedded), through HubSpot's public submission API. Field names are HubSpot contact property names.
  //   data-hs-bool   a single yes/no checkbox, sent as "true" or "false"
  //   data-hs-date   a date input, sent the way HubSpot stores dates (midnight UTC, in milliseconds)
  //   data-hs-note   not a HubSpot field: its label and value are added to the message instead
  //   data-hs-field  on a data-hs-note field: also send the value as this HubSpot property (dates as HubSpot wants them);
  //                  data-hs-only="2,4" limits that to the values the property accepts
  //   data-hs-also   on a field: send its value under these other property names as well (comma separated);
  //                  data-hs-message-also on the form does the same for the assembled message
  //   data-hs-flag   not a HubSpot field: a tag for the sales agents (a special offer). It heads the message and is
  //                  added to the page name sent with the submission
  //   fieldset[data-required]   at least one box in the group must be ticked
  var HS_PORTAL = '242537243';
  var HS_SUBMIT = 'https://api-na2.hsforms.com/submissions/v3/integration/submit/' + HS_PORTAL + '/';
  function hsCookie(name) { var m = document.cookie.match('(?:^|; )' + name + '=([^;]*)'); return m ? decodeURIComponent(m[1]) : ''; }
  function hsFields(form) {
    var out = [], multi = {}, notes = [], message = '', flag = '';
    Array.prototype.forEach.call(form.elements, function (el) {
      if (!el.name || el.disabled || el.name === 'company_website' || el.type === 'submit' || el.type === 'button') return;
      if (el.hasAttribute('data-hs-flag')) { flag = el.value; return; }
      if (el.hasAttribute('data-hs-note')) {
        if (el.value) {
          notes.push(el.getAttribute('data-hs-note') + ': ' + el.value);
          // data-hs-field: also send it as a HubSpot property of its own (forms without that property ignore it).
          // data-hs-only lists the values that property accepts; any other value stays in the message only.
          var own = el.getAttribute('data-hs-field'), only = el.getAttribute('data-hs-only');
          if (own && (!only || only.split(',').indexOf(el.value) >= 0)) {
            var v = el.value;
            if (el.type === 'date') { var d = v.split('-'); v = String(Date.UTC(+d[0], +d[1] - 1, +d[2])); }
            own.split(',').forEach(function (n) { out.push({ name: n, value: v }); });   // several names: the same value under each
          }
        }
        return;
      }
      if (el.type === 'checkbox') {
        if (el.hasAttribute('data-hs-bool')) { out.push({ name: el.name, value: el.checked ? 'true' : 'false' }); return; }
        if (el.checked) (multi[el.name] = multi[el.name] || []).push(el.value);
        return;
      }
      if (el.type === 'radio' && !el.checked) return;
      var value = (el.value || '').trim();
      if (!value) return;
      if (el.hasAttribute('data-hs-date')) { var p = value.split('-'); value = String(Date.UTC(+p[0], +p[1] - 1, +p[2])); }
      if (el.name === 'message') { message = value; return; }
      out.push({ name: el.name, value: value });
      // data-hs-also: the same value under other property names too (HubSpot forms that store it somewhere else)
      (el.getAttribute('data-hs-also') || '').split(',').forEach(function (n) { if (n) out.push({ name: n, value: value }); });
    });
    Object.keys(multi).forEach(function (name) { out.push({ name: name, value: multi[name].join(';') }); });
    if (notes.length) message = (message ? message + '\n\n' : '') + notes.join('\n');
    if (flag) message = flag + (message ? '\n\n' + message : '');
    if (message) {
      out.push({ name: 'message', value: message });
      (form.getAttribute('data-hs-message-also') || '').split(',').forEach(function (n) { if (n) out.push({ name: n, value: message }); });
    }
    return out.map(function (f) { return { objectTypeId: '0-1', name: f.name, value: f.value }; });
  }
  // The same conversion signals the HubSpot embeds fired on the old site, plus a Google Analytics lead event.
  function hsTrack(form) {
    var id = form.getAttribute('data-hs-form'), key = form.getAttribute('data-hs-key') || '';
    try { (window.dataLayer = window.dataLayer || []).push({ event: 'hubspot_form_success', hs_form_id: id, hs_form_key: key }); } catch (e) {}
    try { if (window.gtag) { gtag('event', 'generate_lead', { form_id: id, form_name: key }); var conv = form.getAttribute('data-ads-conv'); if (conv) gtag('event', 'conversion', { send_to: conv }); } } catch (e) {}
    try { if (window.uetq) window.uetq.push('event', 'form_submit', { event_category: 'lead' }); } catch (e) {}
    try { if (window.fbq && form.hasAttribute('data-fb-lead')) fbq('track', 'Lead'); } catch (e) {}
  }
  document.querySelectorAll('form[data-hs-form]').forEach(function (form) {
    var note = form.querySelector('.form-note');
    var say = function (text) { if (note) { note.hidden = false; note.textContent = text; } };
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      if (form.dataset.sending) return;
      // required fields: mark the empty ones and stop
      var missing = Array.prototype.filter.call(form.querySelectorAll('[required]'), function (el) {
        var bad = !el.value.trim() || (el.type === 'email' && !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(el.value.trim())) || (el.type === 'tel' && el.value.replace(/\D/g, '').length < 10);
        el.classList.toggle('is-invalid', bad); el.setAttribute('aria-invalid', bad ? 'true' : 'false');
        return bad;
      });
      var group = Array.prototype.filter.call(form.querySelectorAll('fieldset[data-required]'), function (fs) {
        var bad = !fs.querySelector('input:checked'); fs.classList.toggle('is-invalid-group', bad); return bad;
      });
      if (missing.length) { missing[0].focus(); say('Please fill in the highlighted fields.'); return; }
      if (group.length) { var first = group[0].querySelector('input'); if (first) first.focus(); say(group[0].getAttribute('data-required')); return; }
      var controls = form.querySelectorAll('input, textarea, select, button');
      var done = function () {
        say(form.getAttribute('data-hs-thanks') || 'Thank you, we\'ll be in touch soon.');
        controls.forEach(function (el) { el.disabled = true; });
        var sent = form.querySelector('button[type="submit"]');
        if (sent) sent.textContent = 'Sent';   // it said "Sending..." while the request was out
        form.classList.add('is-sent');
      };
      // a filled-in trap field means a bot: look successful, send nothing
      var trap = form.querySelector('[name="company_website"]');
      if (trap && trap.value) { done(); return; }
      var body = { fields: hsFields(form), context: { pageUri: location.href, pageName: document.title } };
      var offer = form.querySelector('[data-hs-flag]');
      if (offer && offer.value) body.context.pageName += ' | ' + offer.value;
      var hutk = hsCookie('hubspotutk');
      if (hutk) body.context.hutk = hutk;
      var btn = form.querySelector('button[type="submit"]'), label = btn ? btn.textContent : '';
      form.dataset.sending = '1';
      if (btn) { btn.disabled = true; btn.textContent = 'Sending...'; }
      say('');
      if (note) note.hidden = true;
      fetch(HS_SUBMIT + form.getAttribute('data-hs-form'), { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) })
        .then(function (r) { if (!r.ok) throw new Error('HubSpot ' + r.status); return r; })
        .then(function () { hsTrack(form); done(); })
        .catch(function () {
          delete form.dataset.sending;
          if (btn) { btn.disabled = false; btn.textContent = label; }
          say('Sorry, that did not go through. Please try again, or call us at (435) 688-1000.');
        });
    });
    form.addEventListener('change', function (e) {
      var fs = e.target.closest && e.target.closest('fieldset.is-invalid-group');
      if (fs && fs.querySelector('input:checked')) fs.classList.remove('is-invalid-group');
    });
  });

  // ---------- Lightbox. Images opened with data-zoom (floor plan drawings) can be zoomed and moved around like a map:
  // scroll or pinch to zoom, drag to move, double-click to zoom in, + and - buttons, Escape or the X to close.
  // A photo that belongs to a set (items: [{src, alt}], index) opens with arrows at the screen edges and an "n of N"
  // count: arrows, the left and right keys or a swipe move through the set. onClose(i) hears where the visitor ended.
  function openLightbox(src, alt, zoomable, items, index, onClose) {
    var set = !zoomable && items && items.length > 1 ? items : null, cur = set ? Math.max(0, index || 0) : 0;
    var box = document.createElement('div');
    box.className = 'lightbox' + (zoomable ? ' is-zoom' : '') + (document.querySelector('.hd, .dvn-page') ? ' lb-light' : ''); // light backdrop on listings, floor plans and Discovery Villas
    box.setAttribute('role', 'dialog');
    box.setAttribute('aria-modal', 'true');
    box.setAttribute('aria-label', alt || 'Enlarged image');
    var stage = document.createElement('div'); stage.className = 'lb-stage';
    var im = document.createElement('img');
    im.src = src; im.alt = alt || ''; im.draggable = false;
    stage.appendChild(im);
    var close = document.createElement('button');
    close.type = 'button'; close.className = 'lb-close'; close.setAttribute('aria-label', 'Close');
    close.innerHTML = '<svg viewBox="0 0 16 16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M3.5 3.5l9 9M12.5 3.5l-9 9"/></svg>';
    var frame = document.createElement('div'); frame.className = 'lb-frame';
    var card = document.createElement('div'); card.className = 'lb-card';
    card.appendChild(stage); frame.appendChild(card); frame.appendChild(close);
    box.appendChild(frame);
    var scale = 1, tx = 0, ty = 0;
    function apply() { im.style.transform = 'translate(' + tx + 'px,' + ty + 'px) scale(' + scale + ')'; }
    function zoomAt(f, cx, cy) {
      var r = stage.getBoundingClientRect(), ox = (cx === undefined ? r.width / 2 : cx - r.left) - r.width / 2, oy = (cy === undefined ? r.height / 2 : cy - r.top) - r.height / 2;
      var ns = Math.max(1, Math.min(6, scale * f)); f = ns / scale;
      tx = ox - (ox - tx) * f; ty = oy - (oy - ty) * f; scale = ns;
      if (scale === 1) { tx = 0; ty = 0; }
      apply();
    }
    if (zoomable) {
      var ctl = document.createElement('div'); ctl.className = 'lb-ctl';
      ctl.innerHTML = '<button type="button" data-z="in" aria-label="Zoom in">+</button><button type="button" data-z="out" aria-label="Zoom out">&minus;</button><button type="button" data-z="fit" aria-label="Fit to screen">Fit</button>';
      box.appendChild(ctl);
      var hint = document.createElement('p'); hint.className = 'lb-hint'; hint.textContent = 'Scroll or pinch to zoom. Drag to move around.';
      box.appendChild(hint);
      ctl.addEventListener('click', function (e) {
        var z = e.target.getAttribute('data-z'); if (!z) return;
        e.stopPropagation();
        if (z === 'in') zoomAt(1.5); else if (z === 'out') zoomAt(1 / 1.5); else { scale = 1; tx = 0; ty = 0; apply(); }
      });
      stage.addEventListener('wheel', function (e) { e.preventDefault(); zoomAt(e.deltaY < 0 ? 1.15 : 1 / 1.15, e.clientX, e.clientY); }, { passive: false });
      stage.addEventListener('dblclick', function (e) { zoomAt(scale > 2.5 ? 1 / scale : 2, e.clientX, e.clientY); });
      var pts = {}, last = null, pinch = null, moved = false;
      stage.addEventListener('pointerdown', function (e) { pts[e.pointerId] = e; stage.setPointerCapture(e.pointerId); moved = false; last = { x: e.clientX, y: e.clientY }; });
      stage.addEventListener('pointermove', function (e) {
        if (!pts[e.pointerId]) return;
        pts[e.pointerId] = e;
        var ids = Object.keys(pts);
        if (ids.length === 2) {
          var a = pts[ids[0]], b = pts[ids[1]], d = Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY);
          if (pinch) zoomAt(d / pinch, (a.clientX + b.clientX) / 2, (a.clientY + b.clientY) / 2);
          pinch = d; moved = true; return;
        }
        if (last && scale > 1) { tx += e.clientX - last.x; ty += e.clientY - last.y; apply(); }
        if (last && Math.abs(e.clientX - last.x) + Math.abs(e.clientY - last.y) > 2) moved = true;
        last = { x: e.clientX, y: e.clientY };
      });
      function up(e) { delete pts[e.pointerId]; if (Object.keys(pts).length < 2) pinch = null; if (!Object.keys(pts).length) last = null; }
      stage.addEventListener('pointerup', up); stage.addEventListener('pointercancel', up);
      stage.addEventListener('click', function (e) { e.stopPropagation(); });
    }
    var show = null;
    if (set) {
      box.className += ' lb-gallery';
      var chev = function (d) { return '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="' + d + '"/></svg>'; };
      var count = document.createElement('p'); count.className = 'lb-count'; count.setAttribute('aria-live', 'polite');
      frame.appendChild(count);
      var want = 0;
      show = function (i) {
        cur = (i + set.length) % set.length;
        var it = set[cur], token = ++want;
        count.textContent = (cur + 1) + ' of ' + set.length;
        box.setAttribute('aria-label', it.alt || 'Photo ' + (cur + 1) + ' of ' + set.length);
        // swap only once the next photo has loaded, so the frame never collapses or flashes empty
        var pre = new Image();
        pre.onload = pre.onerror = function () { if (token !== want) return; im.src = it.src; im.alt = it.alt || ''; box.classList.remove('is-loading'); };
        box.classList.add('is-loading');
        pre.src = it.src;
        [cur + 1, cur - 1].forEach(function (k) { new Image().src = set[(k + set.length) % set.length].src; }); // neighbours ready in advance
      };
      [['lb-prev', 'Previous photo', 'M15 5l-7 7 7 7', -1], ['lb-next', 'Next photo', 'M9 5l7 7-7 7', 1]].forEach(function (a) {
        var b = document.createElement('button');
        b.type = 'button'; b.className = 'lb-arrow ' + a[0]; b.setAttribute('aria-label', a[1]); b.innerHTML = chev(a[2]);
        b.addEventListener('click', function (e) { e.stopPropagation(); show(cur + a[3]); });
        box.appendChild(b);
      });
      count.textContent = (cur + 1) + ' of ' + set.length;
      [cur + 1, cur - 1].forEach(function (k) { new Image().src = set[(k + set.length) % set.length].src; });
      // swipe left or right on a touch screen
      var sx = null, sy = null;
      stage.addEventListener('pointerdown', function (e) { sx = e.clientX; sy = e.clientY; });
      stage.addEventListener('pointerup', function (e) {
        if (sx === null) return;
        var dx = e.clientX - sx, dy = e.clientY - sy; sx = null;
        if (Math.abs(dx) > 40 && Math.abs(dx) > Math.abs(dy) * 1.2) show(cur + (dx < 0 ? 1 : -1));
      });
      stage.addEventListener('pointercancel', function () { sx = null; });
    }
    var prev = document.activeElement;
    function onKey(e) {
      if (e.key === 'Escape') done();
      if (zoomable && (e.key === '+' || e.key === '=')) zoomAt(1.5);
      if (zoomable && e.key === '-') zoomAt(1 / 1.5);
      if (show && e.key === 'ArrowLeft') { e.preventDefault(); show(cur - 1); }
      if (show && e.key === 'ArrowRight') { e.preventDefault(); show(cur + 1); }
    }
    function done() {
      box.remove(); document.removeEventListener('keydown', onKey); document.documentElement.style.overflow = '';
      if (set && onClose) onClose(cur);
      if (prev && prev.focus) prev.focus();
    }
    box.addEventListener('click', function (e) { if (e.target === box || (!zoomable && !frame.contains(e.target))) done(); });
    close.addEventListener('click', function (e) { e.stopPropagation(); done(); });
    document.addEventListener('keydown', onKey);
    if (zoomable) document.documentElement.style.overflow = 'hidden';
    document.body.appendChild(box);
    close.focus();
  }
  document.querySelectorAll('[data-lightbox]').forEach(function (a) {
    a.addEventListener('click', function (e) {
      e.preventDefault();
      var im = a.querySelector('img');
      // photos that sit side by side (same parent) open as one set with arrows; a zoomable drawing opens alone
      var group = a.hasAttribute('data-zoom') ? [] : Array.prototype.filter.call(a.parentNode.children, function (el) { return el.matches && el.matches('a[data-lightbox]:not([data-zoom])'); });
      var items = group.map(function (el) { var i = el.querySelector('img'); return { src: el.getAttribute('href'), alt: i ? i.alt : (el.getAttribute('data-alt') || '') }; });
      openLightbox(a.getAttribute('href'), im ? im.alt : (a.getAttribute('data-alt') || ''), a.hasAttribute('data-zoom'), items, group.indexOf(a));
    });
  });

  // ---------- Gallery viewer (main image + thumbnails)
  document.querySelectorAll('.viewer').forEach(function (viewer) {
    var main = viewer.querySelector('.viewer-main img');
    var box = viewer.querySelector('.viewer-main');
    viewer.querySelectorAll('.thumb').forEach(function (th) {
      th.addEventListener('click', function () {
        if (!main) return;
        var tour = th.getAttribute('data-tour'), fr = box.querySelector('iframe');
        if (tour) {
          if (!fr) { fr = document.createElement('iframe'); fr.src = tour; fr.title = '3D virtual tour'; fr.allow = 'xr-spatial-tracking; fullscreen'; fr.setAttribute('allowfullscreen', ''); box.appendChild(fr); }
          box.classList.add('is-tour');
          viewer.querySelectorAll('.thumb').forEach(function (o) { o.classList.toggle('is-active', o === th); });
          return;
        }
        box.classList.remove('is-tour');
        if (fr) fr.remove();
        main.removeAttribute('srcset');
        main.src = th.getAttribute('data-src');
        main.classList.toggle('is-drawing', th.getAttribute('data-fit') === 'contain');
        var ti = th.querySelector('img');
        if (ti) main.alt = ti.alt;
        viewer.querySelectorAll('.thumb').forEach(function (o) { o.classList.toggle('is-active', o === th); });
      });
    });
    if (main) {
      main.style.cursor = 'zoom-in';
      main.addEventListener('click', function () {
        // every photo in this gallery (its thumbnails, without the 3D tour) opens as one set with arrows
        var list = Array.prototype.filter.call(viewer.querySelectorAll('.thumb[data-src]'), function (th) { return !th.getAttribute('data-tour'); });
        var at = -1; list.forEach(function (th, i) { if (th.classList.contains('is-active')) at = i; });
        if (list.length > 1 && at >= 0) {
          var items = list.map(function (th) { var ti = th.querySelector('img'); return { src: th.getAttribute('data-src'), alt: ti ? ti.alt : main.alt }; });
          // on close, the page gallery moves to the photo the visitor stopped on
          openLightbox(items[at].src, items[at].alt, false, items, at, function (i) { if (i !== at) list[i].click(); });
        } else openLightbox(main.currentSrc || main.src, main.alt);
      });
    }
  });

  // ---------- Listing thumbnails: "See more" shows the rest
  document.querySelectorAll('.hd-thumbs .see-more').forEach(function (b) {
    b.addEventListener('click', function () {
      var t = b.parentNode, open = t.classList.toggle('show-all');
      b.textContent = open ? 'See less' : 'See more';
      b.setAttribute('aria-expanded', String(open));
    });
  });

  // ---------- Homepage floor plan carousel
  document.querySelectorAll('.hp-carousel').forEach(function (car) {
    var track = car.querySelector('.hp-track'), prev = car.querySelector('.hp-prev'), next = car.querySelector('.hp-next');
    if (!track) return;
    var step = function () { var c = track.querySelector('.hp-card'); return c ? c.getBoundingClientRect().width + 29 : 400; };
    var sync = function () {
      var max = track.scrollWidth - track.clientWidth - 2;
      if (prev) prev.hidden = track.scrollLeft <= 2;
      if (next) next.hidden = track.scrollLeft >= max;
    };
    if (prev) prev.addEventListener('click', function () { track.scrollBy({ left: -step(), behavior: 'smooth' }); });
    if (next) next.addEventListener('click', function () { track.scrollBy({ left: step(), behavior: 'smooth' }); });
    track.addEventListener('scroll', sync, { passive: true });
    window.addEventListener('resize', sync);
    sync();
  });

  // ---------- Homes for sale filters
  var form = document.getElementById('home-filters');
  if (form) {
    var cards = Array.prototype.slice.call(document.querySelectorAll('#home-grid .home-card'));
    var count = document.getElementById('home-count');
    var empty = document.getElementById('home-empty');
    // "Sort by" (Clark, Dec 2026): the page opens with price low to high, the order the cards are written in. The
    // control puts them back into the grid in price order either way, or in floor plan order (each card's data-i).
    // A home with no public price goes last when sorting by price. Sorting and filtering work together.
    var grid = document.getElementById('home-grid'), sortSel = document.getElementById('home-sort');
    cards.forEach(function (c, i) { if (!c.dataset.i) c.dataset.i = i; });
    var sortCards = function () {
      var v = sortSel ? sortSel.value : 'price-asc';
      cards.slice().sort(function (a, b) {
        var byBuild = a.dataset.i - b.dataset.i;
        if (v === 'plan') return byBuild;
        var pa = parseFloat(a.dataset.price) || 0, pb = parseFloat(b.dataset.price) || 0;
        if (!pa || !pb) return pa ? -1 : pb ? 1 : byBuild;
        return (v === 'price-asc' ? pa - pb : pb - pa) || byBuild;
      }).forEach(function (c) { grid.appendChild(c); });
    };
    var checked = function (name) { return Array.prototype.slice.call(form.querySelectorAll('input[name="' + name + '"]:checked')).map(function (i) { return i.value; }); };
    var radio = function (name) { var r = form.querySelector('input[name="' + name + '"]:checked'); return r ? parseFloat(r.value) : 0; };
    var apply = function () {
      var comm = checked('community'), stat = checked('status'), sq = checked('sqft');
      var beds = radio('beds'), baths = radio('baths'), garage = radio('garage'), hobby = radio('hobby'), shown = 0;
      cards.forEach(function (c) {
        var d = c.dataset, n = parseFloat(d.sqft);
        var ok = (!comm.length || comm.indexOf(d.community) > -1) &&
          (!stat.length || stat.indexOf(d.status) > -1) &&
          (!sq.length || sq.some(function (r) { var p = r.split('-'); return n >= +p[0] && n <= +p[1]; })) &&
          parseFloat(d.beds) >= beds && parseFloat(d.baths) >= baths && parseFloat(d.garage) >= garage &&
          parseFloat(d.hobby) >= hobby;
        c.hidden = !ok;
        if (ok) shown++;
      });
      count.textContent = shown;
      empty.hidden = shown > 0;
    };
    var syncUrl = function () {
      var params = new URLSearchParams();
      ['community', 'status', 'sqft'].forEach(function (k) { checked(k).forEach(function (v) { params.append(k, v); }); });
      ['beds', 'baths', 'garage', 'hobby'].forEach(function (k) { if (radio(k)) params.set(k, radio(k)); });
      if (sortSel && sortSel.value !== 'price-asc') params.set('sort', sortSel.value);   // low to high is the default, so it stays out of the address
      var q = params.toString();
      history.replaceState(null, '', location.pathname + (q ? '?' + q : ''));
    };
    // Restore filters from the URL so a filtered view can be shared.
    var initial = new URLSearchParams(location.search);
    if (sortSel) {
      if (/^(price-asc|price-desc|plan)$/.test(initial.get('sort') || '')) sortSel.value = initial.get('sort');
      if (sortSel.value !== 'price-asc') sortCards();   // also covers a choice the browser restored on going back
      initial.delete('sort');
      sortSel.addEventListener('change', function () { sortCards(); syncUrl(); });
    }
    if (Array.from(initial.keys()).length) {
      form.querySelectorAll('input[type="checkbox"]').forEach(function (i) { i.checked = initial.getAll(i.name).indexOf(i.value) > -1; });
    }
    // "2+ / 3+ / 4+" groups are square boxes like the design, but only one can be on at a time.
    form.querySelectorAll('[data-single]').forEach(function (g) {
      g.addEventListener('change', function (e) {
        if (e.target.checked) g.querySelectorAll('input').forEach(function (i) { if (i !== e.target) i.checked = false; });
      });
    });
    form.addEventListener('change', function () { apply(); syncUrl(); });
    form.addEventListener('submit', function (e) {
      e.preventDefault(); apply(); syncUrl();
      var res = document.querySelector('.hfs-results');
      if (res && window.matchMedia('(max-width: 860px)').matches) res.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
    form.addEventListener('reset', function () {
      setTimeout(function () {
        form.querySelectorAll('input[type="checkbox"]').forEach(function (i) { i.checked = false; });
        apply(); syncUrl();
      }, 0);
    });
    apply();
  }
})();

// Lot map: hover card for each lot (two styles while we choose), click goes to the lot's floor plan
(function () {
  document.querySelectorAll(".lotmap").forEach(function (map) {
    var box = map.querySelector(".lotmap-scroll");
    var card = map.querySelector(".lotmap-card");
    var data = {};
    try { data = JSON.parse(map.querySelector(".lotmap-plans").textContent); } catch (e) {}
    var hideTimer = null, current = null;
    var LABEL = { villa: "Discovery Villa", available: "Available", sold: "Sold", model: "Model home", future: "Future model", sales: "Sales Center", upcoming: "Future release" };
    var esc = function (t) { return String(t).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); };

    function home(g) { var h = g.getAttribute("data-home"); return h ? data["home:" + h] : null; }
    function target(g) {
      var p = data[g.getAttribute("data-plan")], st = g.getAttribute("data-status");
      if (home(g)) return home(g).url;  // a home for sale on this lot: straight to its listing
      if (p) return p.url;
      if (st === "sales") return "/contact-us";
      if (st === "available" || st === "upcoming") return "/floor-plans";
      if (st === "sold") return "/homes-for-sale";
      return null;
    }

    function html(g) {
      var n = g.getAttribute("data-lot"), st = g.getAttribute("data-status"), p = data[g.getAttribute("data-plan")];
      var url = target(g), label = LABEL[st] || st;
      var detail = map.classList.contains("card-detail");
      var tag = url ? "a" : "div", href = url ? ' href="' + url + '"' : "";
      var hm = home(g);
      if (hm) {  // listing card: the actual home for sale on this lot
        if (!detail) {
          return '<a class="lmc-card is-home" href="' + hm.url + '">' + (hm.img ? '<span class="lmc-img"><img src="' + hm.img + '" alt=""></span>' : "") +
            '<span class="lmc-bar"><span class="lmc-meta">Lot ' + n + " &middot; For sale &middot; " + esc(hm.price) + '</span><span class="lmc-name">' + esc(hm.name) + '</span><span class="po-go" aria-hidden="true"></span></span></a>';
        }
        return '<a class="lmc-card lmc-detail is-home" href="' + hm.url + '">' +
          (hm.img ? '<span class="lmc-img"><img src="' + hm.img + '" alt=""><span class="lmc-pill is-available">For sale</span></span>' : '<span class="lmc-pill is-available solo">For sale</span>') +
          '<span class="lmc-body"><span class="lmc-eyebrow">Lot ' + n + '</span><span class="lmc-title">The ' + esc(hm.name) + '</span>' +
          '<span class="lmc-spec">' + hm.sqft + " ft&sup2; | " + esc(hm.spec) + '</span><span class="lmc-price">' + esc(hm.price) + '</span>' +
          '<span class="lmc-cta">See this home<span class="lmc-arrow" aria-hidden="true"></span></span></span></a>';
      }
      if (!detail) {
        var name = p ? p.name : (st === "available" ? "Choose your plan" : st === "sold" ? "Sold" : label);
        var meta = "Lot " + n + (st === "villa" ? " &middot; Stay a few nights" : p ? " &middot; " + p.sqft + " ft&sup2;" : " &middot; " + label);
        return "<" + tag + ' class="lmc-card is-' + st + '"' + href + ">" +
          (p && p.img ? '<span class="lmc-img"><img src="' + p.img + '" alt=""></span>' : "") +
          '<span class="lmc-bar"><span class="lmc-meta">' + meta + '</span><span class="lmc-name">' + esc(name) + "</span>" +
          (url ? '<span class="po-go" aria-hidden="true"></span>' : "") + "</span></" + tag + ">";
      }
      var body;
      if (st === "villa") {
        body = '<span class="lmc-eyebrow">Lot ' + n + '</span><span class="lmc-title">Discovery Villa</span>' +
          '<span class="lmc-note">Stay a few nights in a furnished SunRiver Firelight home and see what living here is like.</span>' +
          '<span class="lmc-cta">Plan your stay<span class="lmc-arrow" aria-hidden="true"></span></span>';
      } else if (p) {
        body = '<span class="lmc-eyebrow">Lot ' + n + "</span>" +
          '<span class="lmc-title">The ' + esc(p.name) + "</span>" +
          '<span class="lmc-spec">' + p.sqft + " ft&sup2; | " + esc(p.spec) + "</span>" +
          (st === "sold" ? '<span class="lmc-note">This homesite has sold. The ' + esc(p.name) + " is still available on other homesites.</span>"
                         : '<span class="lmc-price">' + esc(p.price) + "</span>") +
          '<span class="lmc-cta">View the floor plan<span class="lmc-arrow" aria-hidden="true"></span></span>';
      } else if (st === "available" || st === "upcoming") {
        body = '<span class="lmc-eyebrow">Lot ' + n + "</span>" +
          '<span class="lmc-title">' + (st === "upcoming" ? "Coming in a future release" : "Ready for your plan") + "</span>" +
          '<span class="lmc-note">Pair this homesite with one of our seven floor plans, from the Hamlet to the Amberly.</span>' +
          '<span class="lmc-cta">Explore floor plans<span class="lmc-arrow" aria-hidden="true"></span></span>';
      } else if (st === "sold") {
        body = '<span class="lmc-eyebrow">Lot ' + n + '</span><span class="lmc-title">This homesite has sold.</span>' +
          '<span class="lmc-cta">See homes for sale<span class="lmc-arrow" aria-hidden="true"></span></span>';
      } else {
        body = '<span class="lmc-eyebrow">Lot ' + n + '</span><span class="lmc-title">' + label + "</span>" +
          (url ? '<span class="lmc-cta">Talk with our sales team<span class="lmc-arrow" aria-hidden="true"></span></span>' : "");
      }
      return "<" + tag + ' class="lmc-card lmc-detail is-' + st + '"' + href + ">" +
        (p && p.img ? '<span class="lmc-img"><img src="' + p.img + '" alt=""><span class="lmc-pill is-' + st + '">' + label + "</span></span>"
                    : '<span class="lmc-pill is-' + st + ' solo">' + label + "</span>") +
        '<span class="lmc-body">' + body + "</span></" + tag + ">";
    }

    function show(g) {
      clearTimeout(hideTimer);
      if (current) current.classList.remove("is-hot");
      current = g; g.classList.add("is-hot");
      var wasOpen = card.classList.contains("is-open");
      card.innerHTML = html(g);
      card.hidden = false;
      card.classList.toggle("is-moving", wasOpen);  // already open: glide to the new lot instead of popping
      var r = g.getBoundingClientRect(), b = box.getBoundingClientRect();
      var cw = card.offsetWidth, ch = card.offsetHeight;
      var x = r.left - b.left + box.scrollLeft + r.width / 2 - cw / 2;
      x = Math.max(box.scrollLeft + 6, Math.min(x, box.scrollLeft + b.width - cw - 6));
      var y = r.top - b.top - ch - 10;
      var below = y < 8 || r.top - ch - 10 < 90;  // no room above in the window (or under the sticky header): open below
      if (below) y = Math.min(r.bottom - b.top + 10, b.height - ch - 8);
      card.style.left = x + "px"; card.style.top = y + "px";
      card.classList.toggle("is-below", below);
      if (!wasOpen) { void card.offsetWidth; }
      card.classList.add("is-open");
    }
    function close() {
      card.classList.remove("is-open");
      if (current) current.classList.remove("is-hot");
      current = null;
      setTimeout(function () { if (!card.classList.contains("is-open")) card.hidden = true; }, 200);
    }
    function hideSoon() {
      clearTimeout(hideTimer);
      hideTimer = setTimeout(close, 140);
    }
    map.addEventListener("lotmap:close", close);
    card.addEventListener("mouseenter", function () { clearTimeout(hideTimer); });
    card.addEventListener("mouseleave", hideSoon);

    var touch = false;
    box.addEventListener("pointerdown", function (e) { touch = e.pointerType !== "mouse"; });
    box.querySelectorAll(".lm-lot[data-tip]").forEach(function (g) {
      g.addEventListener("mouseenter", function () { if (!touch) show(g); });
      g.addEventListener("mouseleave", hideSoon);
      g.addEventListener("focus", function () { show(g); });
      g.addEventListener("blur", hideSoon);
      g.addEventListener("click", function () {
        // mouse: straight to the floor plan. touch: first tap opens the card, the card is the link
        if (!touch && target(g)) { location.href = target(g); return; }
        show(g);
      });
      g.addEventListener("keydown", function (e) { if (e.key === "Enter" && target(g)) location.href = target(g); });
    });
    document.addEventListener("click", function (e) { if (!map.contains(e.target)) close(); });

    // preview switch between the two card styles
    var prev = map.previousElementSibling;
    function setStyle(k) {
      map.classList.toggle("card-light", k === "light");
      map.classList.toggle("card-detail", k === "detail");
      if (prev) prev.querySelectorAll("button").forEach(function (b) { b.setAttribute("aria-pressed", b.getAttribute("data-card") === k ? "true" : "false"); });
      if (current && !card.hidden) show(current);
    }
    if (prev && prev.classList.contains("lotmap-preview")) {
      prev.querySelectorAll("button").forEach(function (b) { b.addEventListener("click", function () { setStyle(b.getAttribute("data-card")); }); });
    }
    if (/[?&]card=detail/.test(location.search)) setStyle("detail");
  });
})();

// Lot map window: drag to pan, pinch, ctrl/trackpad-pinch wheel or the buttons to zoom
(function () {
  // when the page was last scrolled with the wheel anywhere outside a lot map (see "Scroll to zoom" below)
  var lotmapPageWheel = -1e9;
  window.addEventListener("wheel", function (e) {
    // a wheel event that cannot be cancelled has already scrolled the page, wherever it ends up landing
    if (!e.cancelable || !(e.target instanceof Element) || !e.target.closest(".lotmap-window")) lotmapPageWheel = e.timeStamp;
  }, { passive: true, capture: true });
  document.querySelectorAll(".lotmap-window").forEach(function (win) {
    var stage = win.querySelector(".lotmap-stage");
    var map = win.closest(".lotmap");
    var hint = win.querySelector(".lotmap-hint");
    var zin = win.querySelector('[data-zoom="in"]'), zout = win.querySelector('[data-zoom="out"]');
    var W = 1000, H = 1000 * 1049.15 / 622.66, MAXK = 4.5;
    var fit = 1, s = 1, x = 0, y = 0;

    function closeCard() { map && map.dispatchEvent(new CustomEvent("lotmap:close")); }
    function dismissHint() { if (hint) hint.classList.add("is-gone"); }
    function clamp() {
      var vw = win.clientWidth, vh = win.clientHeight, sw = W * s, sh = H * s;
      x = sw <= vw ? (vw - sw) / 2 : Math.min(0, Math.max(vw - sw, x));
      y = sh <= vh ? (vh - sh) / 2 : Math.min(0, Math.max(vh - sh, y));
    }
    function apply(ease) {
      clamp();
      stage.classList.toggle("is-easing", !!ease);
      stage.style.transform = "translate(" + x + "px," + y + "px) scale(" + s + ")";
      var zoomed = s > fit * 1.01;
      win.classList.toggle("is-zoomed", zoomed);
      if (zin) zin.disabled = s >= fit * MAXK * 0.99;
      if (zout) zout.disabled = !zoomed;
    }
    function zoomAt(ns, px, py, ease) {
      ns = Math.max(fit, Math.min(fit * MAXK, ns));
      x = px - (px - x) * (ns / s); y = py - (py - y) * (ns / s); s = ns;
      apply(ease); closeCard(); dismissHint();
    }
    function reset(ease) {
      fit = Math.min(win.clientWidth / W, win.clientHeight / H);
      s = fit; x = 0; y = 0; apply(ease);
    }
    reset(false);
    var lastW = win.clientWidth;
    window.addEventListener("resize", function () {
      if (win.clientWidth === lastW) return;
      lastW = win.clientWidth;
      var rel = s / fit; fit = Math.min(win.clientWidth / W, win.clientHeight / H); s = fit * rel; apply(false);
    });

    win.querySelectorAll("[data-zoom]").forEach(function (b) {
      b.addEventListener("click", function (e) {
        e.stopPropagation();
        var k = b.getAttribute("data-zoom"), cx = win.clientWidth / 2, cy = win.clientHeight / 2;
        if (k === "in") zoomAt(s * 1.6, cx, cy, true);
        else if (k === "out") zoomAt(s / 1.6, cx, cy, true);
        else { reset(true); closeCard(); }
      });
    });

    // Scroll to zoom (Clark, Dec 2026): the mouse wheel or a two-finger scroll over the map zooms it in and out at
    // the pointer, like a street map; a trackpad pinch (which browsers send as ctrl + wheel) does too. Two things
    // keep the page easy to scroll: a scroll that began elsewhere on the page carries on over the map without
    // zooming it, and once the map is fully zoomed out, scrolling out again moves the page.
    var lastZoom = -1e9, GAP = 350;   // times are event timestamps, so a busy page cannot split one scroll in two
    win.addEventListener("wheel", function (e) {
      if (!e.cancelable) return;   // the page is already scrolling with this one
      var now = e.timeStamp, pinchZoom = e.ctrlKey || e.metaKey;
      var d = e.deltaY * (e.deltaMode === 1 ? 16 : e.deltaMode === 2 ? win.clientHeight : 1);
      if (!pinchZoom) {
        if (e.target.closest(".lotmap-card")) { lotmapPageWheel = now; return; }   // over an open card the page scrolls as usual
        if (now - lotmapPageWheel < GAP) { lotmapPageWheel = now; return; } // still part of a page scroll
        if (Math.abs(e.deltaX) > Math.abs(d)) return;                       // a sideways swipe is not a zoom
        var atFit = s <= fit * 1.01;
        if (atFit && d > 0 && now - lastZoom >= GAP) { lotmapPageWheel = now; return; }  // zoomed right out: scroll the page
      }
      e.preventDefault();
      lastZoom = now;
      var r = win.getBoundingClientRect();
      var k = pinchZoom ? Math.exp(-d * 0.01) : Math.exp(-Math.max(-150, Math.min(150, d)) * 0.0022);
      zoomAt(s * k, e.clientX - r.left, e.clientY - r.top, false);
    }, { passive: false });
    if (hint && window.matchMedia && window.matchMedia("(hover: hover) and (pointer: fine)").matches) hint.textContent = "Scroll to zoom. Drag to explore.";

    // drag to pan (mouse, pen, one finger once zoomed) and two-finger pinch
    var pts = {}, start = null, moved = false, pinch = null;
    function count() { return Object.keys(pts).length; }
    win.addEventListener("pointerdown", function (e) {
      if (e.target.closest(".lotmap-zoom, .lotmap-card")) return;
      if (e.pointerType === "mouse" && e.button !== 0) return;
      pts[e.pointerId] = { x: e.clientX, y: e.clientY };
      moved = false;
      if (count() === 1) start = { px: e.clientX, py: e.clientY, x: x, y: y };
      if (count() === 2) {
        var p = Object.values(pts), r = win.getBoundingClientRect();
        pinch = { d: Math.hypot(p[0].x - p[1].x, p[0].y - p[1].y), s: s,
                  cx: (p[0].x + p[1].x) / 2 - r.left, cy: (p[0].y + p[1].y) / 2 - r.top, x: x, y: y };
      }
    });
    win.addEventListener("pointermove", function (e) {
      if (!pts[e.pointerId]) return;
      pts[e.pointerId] = { x: e.clientX, y: e.clientY };
      if (pinch && count() >= 2) {
        var p = Object.values(pts), d = Math.hypot(p[0].x - p[1].x, p[0].y - p[1].y);
        var ns = Math.max(fit, Math.min(fit * MAXK, pinch.s * d / pinch.d));
        x = pinch.cx - (pinch.cx - pinch.x) * (ns / pinch.s); y = pinch.cy - (pinch.cy - pinch.y) * (ns / pinch.s); s = ns;
        moved = true; apply(false); closeCard(); dismissHint();
        return;
      }
      if (!start) return;
      // a finger on the un-zoomed map scrolls the page instead of panning
      if (e.pointerType === "touch" && s <= fit * 1.01) return;
      var dx = e.clientX - start.px, dy = e.clientY - start.py;
      if (!moved && Math.hypot(dx, dy) < 5) return;
      if (!moved) { moved = true; win.classList.add("is-dragging"); closeCard(); dismissHint(); try { win.setPointerCapture(e.pointerId); } catch (err) {} }
      x = start.x + dx; y = start.y + dy; apply(false);
    });
    function up(e) {
      delete pts[e.pointerId];
      if (count() < 2) pinch = null;
      if (count() === 0) { start = null; win.classList.remove("is-dragging"); }
    }
    win.addEventListener("pointerup", up);
    win.addEventListener("pointercancel", up);
    // a drag should not count as a click on the lot it ends on
    win.addEventListener("click", function (e) { if (moved) { e.stopPropagation(); e.preventDefault(); moved = false; } }, true);
    win.addEventListener("dblclick", function (e) {
      if (e.target.closest(".lotmap-zoom, .lotmap-card")) return;
      var r = win.getBoundingClientRect();
      zoomAt(s * 1.8, e.clientX - r.left, e.clientY - r.top, true);
    });
    win.addEventListener("mousedown", function (e) { if (e.detail > 1) e.preventDefault(); });
  });
})();

// Header logo colors: look at what the logo actually sits on (the hero photo under it, with the
// hero's white wash, or the page background) and pick colors that read. The blue wordmark stays blue
// unless the background is dark (then white); the sun rays and "Communities" stay brand yellow
// wherever yellow has enough contrast, otherwise they follow the wordmark color.
(function () {
  var header = document.querySelector(".site-header");
  var logo = header && header.querySelector(".logo-svg");
  if (!logo) return;
  var BLUE = [50, 90, 150], YELLOW = [245, 175, 28], WHITE = [255, 255, 255];
  function lum(c) {
    var a = c.map(function (v) { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); });
    return 0.2126 * a[0] + 0.7152 * a[1] + 0.0722 * a[2];
  }
  function lab(c) {
    var v = c.map(function (x) { x /= 255; return x <= 0.04045 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4); });
    var X = (v[0] * 0.4124 + v[1] * 0.3576 + v[2] * 0.1805) / 0.95047, Y = v[0] * 0.2126 + v[1] * 0.7152 + v[2] * 0.0722, Z = (v[0] * 0.0193 + v[1] * 0.1192 + v[2] * 0.9505) / 1.08883;
    var f = function (t) { return t > 0.008856 ? Math.cbrt(t) : 7.787 * t + 16 / 116; };
    return [116 * f(Y) - 16, 500 * (f(X) - f(Y)), 200 * (f(Y) - f(Z))];
  }
  // how different two colors look (CIE76): yellow on a blue sky reads even at similar brightness; yellow on tan does not
  function dE(a, b) { var p = lab(a), q = lab(b); return Math.sqrt(Math.pow(p[0] - q[0], 2) + Math.pow(p[1] - q[1], 2) + Math.pow(p[2] - q[2], 2)); }
  function contrast(a, b) { var x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); }
  function hex(c) { return "rgb(" + c.join(",") + ")"; }
  function apply(wordBg, accentBg) {
    var word = contrast(BLUE, wordBg) >= 3 || contrast(BLUE, wordBg) >= contrast(WHITE, wordBg) ? BLUE : WHITE;
    // brand yellow unless it would wash out (very light or yellow-toned spots); then match the wordmark
    var yOk = contrast(YELLOW, accentBg) >= 2 || dE(YELLOW, accentBg) >= 60;
    var accent = yOk ? YELLOW : (contrast(word, accentBg) >= contrast(YELLOW, accentBg) ? word : YELLOW);
    header.style.setProperty("--logo-word", hex(word));
    header.style.setProperty("--logo-accent", hex(accent));
    header.setAttribute("data-logo", (word === WHITE ? "light" : "dark") + "-" + (accent === YELLOW ? "yellow" : "mono"));
  }
  function parseColor(str) { var m = str && str.match(/\d+(\.\d+)?/g); return m ? m.slice(0, 4).map(Number) : null; }
  function pageColor(el) {
    for (; el && el !== document.documentElement; el = el.parentElement) {
      var c = parseColor(getComputedStyle(el).backgroundColor);
      if (c && (c.length < 4 || c[3] > 0.5)) return c.slice(0, 3);
    }
    var b = parseColor(getComputedStyle(document.body).backgroundColor);
    return b && (b.length < 4 || b[3] > 0) ? b.slice(0, 3) : WHITE;
  }
  // The white wash at the top of the page heroes: about 60% white at the top, gone by ~42% of the height
  function washAt(hero, y) {
    if (!hero.matches(".fh-hero, .hfs-hero, .li-hero") || hero.matches(".no-wash")) return 0;
    var t = y / hero.offsetHeight;
    // .li-hero (Live In / Out / On, Firelight, Design Center): 82% white at the top, 60% at 28%, 28% at 52%, gone by 72%
    if (hero.matches(".li-hero")) {
      var st = [[0, .82], [.28, .6], [.52, .28], [.72, 0]];
      for (var k = 1; k < st.length; k++) if (t <= st[k][0]) return st[k - 1][1] + (st[k][1] - st[k - 1][1]) * (t - st[k - 1][0]) / (st[k][0] - st[k - 1][0]);
      return 0;
    }
    return t < 0.26 ? 0.6 - (0.42 * t / 0.26) : t < 0.42 ? 0.18 * (1 - (t - 0.26) / 0.16) : 0;
  }
  // Average color of a box (page coordinates relative to the hero) as drawn by the hero's cover-fit image
  function sample(img, hero, box) {
    var W = hero.offsetWidth, H = hero.offsetHeight, iw = img.naturalWidth, ih = img.naturalHeight;
    var cs = getComputedStyle(img), pos = (cs.objectPosition || "50% 50%").split(" ");
    var px = parseFloat(pos[0]) / 100, py = parseFloat(pos[1] || "50%") / 100;
    var sc = Math.max(W / iw, H / ih), dw = iw * sc, dh = ih * sc, ox = (W - dw) * px, oy = (H - dh) * py;
    var k = 0.25, cv = document.createElement("canvas");
    cv.width = Math.max(1, Math.round(box.w * k)); cv.height = Math.max(1, Math.round(box.h * k));
    var ctx = cv.getContext("2d");
    ctx.drawImage(img, (box.x - ox) / sc, (box.y - oy) / sc, box.w / sc, box.h / sc, 0, 0, cv.width, cv.height);
    var d = ctx.getImageData(0, 0, cv.width, cv.height).data, r = 0, g = 0, b = 0, n = 0;
    for (var i = 0; i < d.length; i += 4) { r += d[i]; g += d[i + 1]; b += d[i + 2]; n++; }
    var c = [r / n, g / n, b / n], a = washAt(hero, box.y + box.h / 2);
    return c.map(function (v) { return Math.round(v * (1 - a) + 255 * a); });
  }
  var NS = "http://www.w3.org/2000/svg", VB = logo.viewBox.baseVal;
  function brandAccent() { return header.classList.contains("is-home") ? WHITE : YELLOW; }
  function pick(bg) {
    var word = contrast(BLUE, bg) >= 3 || contrast(BLUE, bg) >= contrast(WHITE, bg) ? BLUE : WHITE;
    var brand = brandAccent();
    var ok = brand === WHITE ? contrast(WHITE, bg) >= 1.3 :  // homepage: white accents per the Figma, unless the spot is nearly white
      (contrast(YELLOW, bg) >= 2 || dE(YELLOW, bg) >= 60);
    var accent = ok ? brand : (contrast(word, bg) >= contrast(brand, bg) ? word : brand);
    return [word, accent];
  }
  function ensureDefs() {
    var defs = logo.querySelector("defs.lg-maps");
    if (defs) return defs;
    defs = document.createElementNS(NS, "defs"); defs.setAttribute("class", "lg-maps");
    ["lg-map-word", "lg-map-accent"].forEach(function (id) {
      var p = document.createElementNS(NS, "pattern"), im = document.createElementNS(NS, "image");
      p.setAttribute("id", id); p.setAttribute("patternUnits", "userSpaceOnUse");
      p.setAttribute("x", VB.x); p.setAttribute("y", VB.y); p.setAttribute("width", VB.width); p.setAttribute("height", VB.height);
      im.setAttribute("x", VB.x); im.setAttribute("y", VB.y); im.setAttribute("width", VB.width); im.setAttribute("height", VB.height);
      im.setAttribute("preserveAspectRatio", "none");
      p.appendChild(im); defs.appendChild(p);
    });
    logo.insertBefore(defs, logo.firstChild);
    return defs;
  }
  function paintMaps(img, hero, box) {
    var W = hero.offsetWidth, H = hero.offsetHeight, iw = img.naturalWidth, ih = img.naturalHeight;
    var cs = getComputedStyle(img), pos = (cs.objectPosition || "50% 50%").split(" ");
    var px = parseFloat(pos[0]) / 100, py = parseFloat(pos[1] || "50%") / 100;
    var sc = Math.max(W / iw, H / ih), ox = (W - iw * sc) * px, oy = (H - ih * sc) * py;
    // one cell for about every 5px of logo, read from a 4x larger copy and averaged
    var cols = Math.max(8, Math.round(box.w / 5)), rows = Math.max(4, Math.round(box.h / 5)), K = 4;
    var cv = document.createElement("canvas"); cv.width = cols * K; cv.height = rows * K;
    var ctx = cv.getContext("2d");
    ctx.drawImage(img, (box.x - ox) / sc, (box.y - oy) / sc, box.w / sc, box.h / sc, 0, 0, cv.width, cv.height);
    var d = ctx.getImageData(0, 0, cv.width, cv.height).data;
    var mw = document.createElement("canvas"), ma = document.createElement("canvas");
    mw.width = ma.width = cols; mw.height = ma.height = rows;
    var dw = mw.getContext("2d").createImageData(cols, rows), da = ma.getContext("2d").createImageData(cols, rows);
    var whiteParts = 0, tally = { rays: { n: 0, off: 0, alt: [0, 0] }, comm: { n: 0, off: 0, alt: [0, 0] } };
    for (var r = 0; r < rows; r++) {
      var wash = washAt(hero, box.y + (r + 0.5) * box.h / rows);
      for (var c = 0; c < cols; c++) {
        var R = 0, G = 0, B = 0;
        for (var y = 0; y < K; y++) for (var x = 0; x < K; x++) {
          var i = ((r * K + y) * cv.width + c * K + x) * 4; R += d[i]; G += d[i + 1]; B += d[i + 2];
        }
        var n = K * K, bg = [R / n, G / n, B / n].map(function (v) { return Math.round(v * (1 - wash) + 255 * wash); });
        var pr = pick(bg), o = (r * cols + c) * 4;
        if (pr[0] === WHITE) whiteParts++;
        dw.data[o] = pr[0][0]; dw.data[o + 1] = pr[0][1]; dw.data[o + 2] = pr[0][2]; dw.data[o + 3] = 255;
        // accents: tally per piece (sun rays on the left, "Communities" along the bottom)
        var piece = c < cols * 0.32 && r < rows * 0.78 ? tally.rays : r >= rows * 0.74 && c >= cols * 0.22 ? tally.comm : null;
        if (piece) { piece.n++; if (pr[1] !== brandAccent()) { piece.off++; piece.alt[pr[1] === WHITE ? 1 : 0]++; } }
      }
    }
    // the rays and "Communities" each switch as one piece: brand color unless about an eighth of the piece can't take it
    // on a hero without the white wash (dark photo straight up under the header), a piece that can't stay brand color goes white
    var noWash = hero.matches(".no-wash");
    var accFor = function (t) { return t.off > t.n * 0.12 ? (noWash || t.alt[1] > t.alt[0] ? WHITE : BLUE) : brandAccent(); };
    var raysC = accFor(tally.rays), commC = accFor(tally.comm);
    for (var rr = 0; rr < rows; rr++) for (var cc = 0; cc < cols; cc++) {
      var col = cc < cols * 0.32 && rr < rows * 0.78 ? raysC : commC, q = (rr * cols + cc) * 4;
      da.data[q] = col[0]; da.data[q + 1] = col[1]; da.data[q + 2] = col[2]; da.data[q + 3] = 255;
    }
    mw.getContext("2d").putImageData(dw, 0, 0); ma.getContext("2d").putImageData(da, 0, 0);
    // soften the edges between colors: blur a larger copy (the SVG scales it up smoothly as well)
    var soft = function (m) {
      var o = document.createElement("canvas"); o.width = cols * 4; o.height = rows * 4;
      var x = o.getContext("2d"); x.imageSmoothingEnabled = true; x.filter = "blur(3px)";
      x.drawImage(m, -1, -1, o.width + 2, o.height + 2);
      return o.toDataURL("image/png");
    };
    var defs = ensureDefs(), ims = defs.querySelectorAll("image");
    ims[0].setAttribute("href", soft(mw)); ims[1].setAttribute("href", soft(ma));
    // Clark, Nov 2026: the wordmark is always one solid color (blue or white), never part of each, so it never looks burnt
    header.style.setProperty("--logo-word", hex(whiteParts > rows * cols * 0.4 ? WHITE : BLUE));
    header.style.setProperty("--logo-accent", "url(#lg-map-accent)");
    header.setAttribute("data-logo", "map-" + Math.round(100 * whiteParts / (rows * cols)));
  }
  var probe = null;
  function run() {
    if (header.classList.contains("is-fixed")) return;
    var lr = logo.getBoundingClientRect();
    if (!lr.width) return;
    var cx = lr.left + lr.width / 2, cy = lr.top + lr.height / 2;
    header.style.pointerEvents = "none";
    var under = document.elementFromPoint(Math.max(0, cx), Math.max(0, cy));
    header.style.pointerEvents = "";
    var hero = under && under.closest(".fah-hero, .h4-hero");
    var img = hero && hero.querySelector("img");
    if (!hero || !img) { var bg = pageColor(under); apply(bg, bg); return; }
    var hr = hero.getBoundingClientRect();
    var rel = function (x, y, w, h) { return { x: x - hr.left, y: y - hr.top, w: w, h: h }; };
    // Paint a color map behind every part of the logo: each spot of the wordmark and accents gets the
    // color that reads on the photo right behind it, with soft blends where the photo changes.
    var go = function (src) {
      try { paintMaps(src, hero, rel(lr.left, lr.top, lr.width, lr.height)); }
      catch (e) { /* image not readable here: keep the brand colors */ }
    };
    if (img.src.indexOf(location.origin) === 0) {
      if (img.complete && img.naturalWidth) go(img); else img.addEventListener("load", function () { go(img); }, { once: true });
    } else {
      // photos from the image CDN
      if (!probe || probe.dataset.for !== img.currentSrc) {
        probe = new Image(); probe.dataset.for = img.currentSrc;
        // same file, small, through the site's own /cdn-img/ proxy (netlify.toml) so the canvas may read it
        var u = img.currentSrc || img.src;
        probe.src = u.replace(/^https:\/\/cdn\.sanity\.io\/images\/[^/]+\/[^/]+\//, "/cdn-img/").replace(/([?&])w=\d+/, "$1w=800")
          .replace(/^https:\/\/sunriver-website\.vercel\.app\/_next\/static\/media\//, "/vimg/")
          .replace(/^https:\/\/sunriverdev\.netlify\.app\//, "/");
      }
      if (probe.complete && probe.naturalWidth) go(probe); else probe.onload = function () { go(probe); };
    }
  }
  var t;
  function later() { clearTimeout(t); t = setTimeout(run, 120); }
  run();
  window.addEventListener("load", run);
  window.addEventListener("resize", later);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(run);
})();

// Live In flip cards: hover flips them on desktop; a tap flips them on touch screens
document.querySelectorAll(".li-flip").forEach(function (c) {
  c.addEventListener("click", function () { c.classList.toggle("is-flipped"); });
  c.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); c.classList.toggle("is-flipped"); } });
  c.addEventListener("mouseleave", function () { c.classList.remove("is-flipped"); });
});

// Live On events calendar: month grid built from recurring clubs and dated events (data/live_on.json),
// with an All / Clubs / Events filter and a printable month.
document.querySelectorAll("[data-cal]").forEach(function (root) {
  var data; try { data = JSON.parse(root.querySelector(".lon-cal-data").textContent); } catch (e) { return; }
  var grid = root.querySelector("[data-cal-grid]"), title = root.querySelector("[data-cal-title]");
  var today = new Date(), cur = new Date(today.getFullYear(), today.getMonth(), 1), filter = "all";
  var DOW = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];
  var MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
  function esc(s) { return String(s || "").replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function iso(d) { return d.getFullYear() + "-" + ("0" + (d.getMonth() + 1)).slice(-2) + "-" + ("0" + d.getDate()).slice(-2); }
  function itemsOn(d) {
    var out = [], wd = d.getDay(), nth = Math.ceil(d.getDate() / 7);
    (data.recurring || []).forEach(function (r) {
      var day = iso(d);
      if ((r.from && day < r.from) || (r.until && day > r.until)) return;
      if ((r.weekdays && r.weekdays.indexOf(wd) > -1) || (r.nth && r.weekday === wd && r.nth === nth)) out.push(r);
    });
    (data.events || []).forEach(function (e) { if (e.date === iso(d)) out.push(e); });
    return out.filter(function (x) { return filter === "all" || (x.type || "Clubs") === filter; });
  }
  function render() {
    title.textContent = MONTHS[cur.getMonth()] + " " + cur.getFullYear();
    var html = DOW.map(function (d) { return '<div class="lon-cal-dow">' + d + "</div>"; }).join("");
    var start = new Date(cur); start.setDate(1 - cur.getDay());
    var last = new Date(cur.getFullYear(), cur.getMonth() + 1, 0), cells = Math.ceil((cur.getDay() + last.getDate()) / 7) * 7, any = false;
    for (var i = 0; i < cells; i++) {
      var d = new Date(start); d.setDate(start.getDate() + i);
      var out = d.getMonth() !== cur.getMonth(), items = out ? [] : itemsOn(d);
      if (items.length) any = true;
      var cls = "lon-cal-day" + (out ? " is-out" : "") + (!out && !items.length ? " is-blank" : "") + (iso(d) === iso(today) ? " is-today" : "") + (iso(d) < iso(today) ? " is-past" : "");
      html += '<div class="' + cls + '"><span class="lon-cal-num" data-dow="' + DOW[d.getDay()] + '">' + d.getDate() + '</span><div class="lon-cal-evs">' +
        items.map(function (x) {
          return '<span class="lon-cal-ev' + (x.type === "Events" ? " is-event" : x.type === "Around town" ? " is-town" : "") + (x.open ? " is-open" : "") + '">' + esc(x.title) + (x.when ? "<small>" + esc(x.when) + "</small>" : "") + "</span>";
        }).join("") + "</div></div>";
    }
    if (!any) html += '<div class="lon-cal-empty">Nothing listed for this view yet. Check back soon, or ask us what is coming up.</div>';
    grid.innerHTML = html;
  }
  root.querySelector("[data-cal-prev]").addEventListener("click", function () { cur.setMonth(cur.getMonth() - 1); render(); });
  root.querySelector("[data-cal-next]").addEventListener("click", function () { cur.setMonth(cur.getMonth() + 1); render(); });
  root.querySelectorAll("[data-f]").forEach(function (b) {
    b.addEventListener("click", function () {
      filter = b.getAttribute("data-f");
      root.querySelectorAll("[data-f]").forEach(function (x) { x.setAttribute("aria-pressed", x === b ? "true" : "false"); });
      render();
    });
  });
  root.querySelector("[data-cal-print]").addEventListener("click", function () {
    document.body.classList.add("lon-printing");
    window.print();
    setTimeout(function () { document.body.classList.remove("lon-printing"); }, 500);
  });
  // open on this month if anything is still coming up, otherwise on the next month that has something listed
  (function () {
    var saved = filter;
    for (var k = 0; k < 13; k++) {
      var m = new Date(today.getFullYear(), today.getMonth() + k, 1), end = new Date(m.getFullYear(), m.getMonth() + 1, 0);
      for (var t = new Date(k ? m : today); t <= end; t.setDate(t.getDate() + 1)) {
        if (itemsOn(t).length) { cur = m; filter = saved; return; }
      }
    }
  })();
  render();
});

// Design Center: the timeline line fills as you scroll, and each step lights up as the line reaches it
document.querySelectorAll("[data-timeline]").forEach(function (tl) {
  var steps = tl.querySelectorAll(".dz-step"), ticking = false;
  function update() {
    ticking = false;
    var r = tl.getBoundingClientRect(), mark = window.innerHeight * 0.6;
    var pct = Math.max(0, Math.min(1, (mark - r.top) / r.height));
    tl.style.setProperty("--dz-fill", (pct * 100).toFixed(1) + "%");
    steps.forEach(function (s) { s.classList.toggle("is-reached", s.getBoundingClientRect().top < mark); });
  }
  window.addEventListener("scroll", function () { if (!ticking) { ticking = true; requestAnimationFrame(update); } }, { passive: true });
  window.addEventListener("resize", update);
  update();
});

// Design Center: finish category tabs
document.querySelectorAll(".dz-style").forEach(function (sec) {
  var tabs = sec.querySelectorAll("[role=tab]"), panes = sec.querySelectorAll(".dz-pane");
  function show(i) {
    tabs.forEach(function (t) { t.setAttribute("aria-selected", t.getAttribute("data-i") === i ? "true" : "false"); });
    panes.forEach(function (p) { p.classList.toggle("is-on", p.getAttribute("data-i") === i); });
  }
  tabs.forEach(function (t) {
    t.addEventListener("click", function () { show(t.getAttribute("data-i")); });
    t.addEventListener("keydown", function (e) {
      var k = Array.prototype.indexOf.call(tabs, t);
      if (e.key === "ArrowRight" || e.key === "ArrowLeft") {
        e.preventDefault();
        var n = tabs[(k + (e.key === "ArrowRight" ? 1 : tabs.length - 1)) % tabs.length];
        n.focus(); show(n.getAttribute("data-i"));
      }
    });
  });
});

// YouTube's own player script, loaded once and only when a video is about to be played (or its button is hovered,
// touched or focused, to save a moment). The dialog below uses it to press play itself: several browsers, Safari and
// phones among them, ignore the "start playing" request in a plain YouTube frame and make the visitor press play twice.
var srYTReady = null;
function srLoadYT() {
  if (srYTReady) return srYTReady;
  srYTReady = new Promise(function (resolve, reject) {
    if (window.YT && window.YT.Player) { resolve(window.YT); return; }
    var prev = window.onYouTubeIframeAPIReady;
    window.onYouTubeIframeAPIReady = function () { if (typeof prev === "function") { try { prev(); } catch (e) {} } resolve(window.YT); };
    var sc = document.createElement("script");
    sc.src = "https://www.youtube.com/iframe_api"; sc.async = true;
    sc.onerror = function () { srYTReady = null; reject(new Error("YouTube player script did not load")); };
    document.head.appendChild(sc);
  });
  return srYTReady;
}
function srWarmYT(el) {
  var go = function () { srLoadYT().catch(function () {}); };
  ["pointerenter", "touchstart", "focus"].forEach(function (ev) { el.addEventListener(ev, go, { once: true, passive: true }); });
}
// Video dialog: a YouTube video over the page, in a tall frame (a Short) or, with wide, a 16:9 one. It starts playing
// as it opens. Escape, the close button or a click outside closes it and hands the focus back to whatever opened it.
function srVideoDialog(id, label, opener, wide) {
  var m = document.createElement("div");
  m.className = "vid-modal" + (wide ? " is-wide" : ""); m.setAttribute("role", "dialog"); m.setAttribute("aria-modal", "true"); m.setAttribute("aria-label", label || "Video");
  m.innerHTML = '<div class="vid-modal-box"><div class="vid-modal-slot"></div></div>' +
    '<button type="button" class="vid-modal-close" aria-label="Close video"><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M5 5l10 10M15 5L5 15"/></svg></button>';
  document.body.appendChild(m); document.body.classList.add("m-nav-lock");
  requestAnimationFrame(function () { m.classList.add("is-open"); });
  var box = m.querySelector(".vid-modal-box"), placed = false, player = null;
  // the plain frame: used if YouTube's script does not arrive within three seconds
  var plain = function () {
    if (placed || !m.isConnected) return;
    placed = true;
    box.innerHTML = '<iframe src="https://www.youtube-nocookie.com/embed/' + encodeURIComponent(id) +
      '?autoplay=1&rel=0&playsinline=1" title="SunRiver video" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe>';
  };
  var timer = setTimeout(plain, 3000);
  srLoadYT().then(function (YT) {
    if (placed || !m.isConnected) return;
    placed = true; clearTimeout(timer);
    player = new YT.Player(box.querySelector(".vid-modal-slot"), {
      width: "100%", height: "100%", videoId: id, host: "https://www.youtube-nocookie.com",
      playerVars: { autoplay: 1, rel: 0, playsinline: 1 },
      events: { onReady: function (e) { try { e.target.playVideo(); } catch (x) {} } }
    });
  }, plain);
  var close = function () {
    clearTimeout(timer); document.removeEventListener("keydown", onKey);
    try { if (player && player.destroy) player.destroy(); } catch (e) {}
    m.remove(); document.body.classList.remove("m-nav-lock"); if (opener) opener.focus();
  };
  var onKey = function (e) { if (e.key === "Escape") close(); };
  m.addEventListener("click", function (e) { if (e.target === m) close(); });
  m.querySelector(".vid-modal-close").addEventListener("click", close);
  document.addEventListener("keydown", onKey);
  m.querySelector(".vid-modal-close").focus();
}
// Video buttons (data-yt): open the YouTube video in the dialog
document.querySelectorAll("[data-yt]").forEach(function (b) {
  srWarmYT(b);
  b.addEventListener("click", function () { srVideoDialog(b.getAttribute("data-yt"), b.getAttribute("aria-label"), b, false); });
});

// Looping video in a photo frame (data-yt-loop): starts muted when it scrolls into view, loops, no controls.
// Skipped for people who ask for reduced motion; they keep the photo.
(function () {
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  document.querySelectorAll("[data-yt-loop]").forEach(function (b) {
    var slot = b.querySelector(".li-dc-loop"), id = b.getAttribute("data-yt");
    if (!slot) return;
    var start = function () {
      if (slot.firstChild) return;
      var f = document.createElement("iframe");
      f.src = "https://www.youtube-nocookie.com/embed/" + id + "?autoplay=1&mute=1&loop=1&playlist=" + id +
        "&controls=0&disablekb=1&modestbranding=1&rel=0&playsinline=1&iv_load_policy=3&fs=0";
      f.title = ""; f.tabIndex = -1; f.setAttribute("aria-hidden", "true");
      f.allow = "autoplay; encrypted-media";
      f.addEventListener("load", function () { setTimeout(function () { slot.classList.add("is-ready"); }, 700); });
      slot.appendChild(f);
    };
    if ("IntersectionObserver" in window) {
      var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { start(); io.disconnect(); } }); }, { rootMargin: "200px" });
      io.observe(b);
    } else start();
  });
})();

// FAQs: animate opening and closing instead of snapping
(function () {
  var reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  document.querySelectorAll("details.faq").forEach(function (d) {
    var sum = d.querySelector("summary"), body = d.querySelector(".answer"), anim = null;
    if (!sum || !body || reduced || !d.animate) return;
    var EASE = "cubic-bezier(.22, .61, .36, 1)";
    sum.addEventListener("click", function (e) {
      e.preventDefault();
      if (anim) anim.cancel();
      var start = d.offsetHeight;
      if (!d.open || d.classList.contains("is-closing")) {
        d.classList.remove("is-closing");
        d.classList.add("is-opening-start");
        d.open = true;
        var end = sum.offsetHeight + body.offsetHeight;
        requestAnimationFrame(function () { d.classList.remove("is-opening-start"); });
        anim = d.animate({ height: [start + "px", end + "px"] }, { duration: 380, easing: EASE });
      } else {
        d.classList.add("is-closing");
        anim = d.animate({ height: [start + "px", sum.offsetHeight + "px"] }, { duration: 320, easing: EASE });
        anim.onfinish = function () { d.open = false; d.classList.remove("is-closing"); };
      }
      d.style.overflow = "hidden";
      var a = anim;
      a.addEventListener("finish", function () { if (anim === a) { anim = null; d.style.overflow = ""; } });
      a.addEventListener("cancel", function () { if (anim === a) anim = null; });
    });
  });
})();

// Stay-date fields: arrival is tomorrow at the earliest and 90 days out at the latest (the same window the old
// sunriver.com form allowed)
(function () {
  var iso = function (x) { return x.getFullYear() + "-" + ("0" + (x.getMonth() + 1)).slice(-2) + "-" + ("0" + x.getDate()).slice(-2); };
  var now = new Date();
  document.querySelectorAll("input[type=date][data-hs-date]").forEach(function (el) {
    el.min = iso(new Date(now.getFullYear(), now.getMonth(), now.getDate() + 1));
    el.max = iso(new Date(now.getFullYear(), now.getMonth(), now.getDate() + 90));
  });
})();

// Discovery Villas booking form: checkout is two nights after arrival (a page can hold the form twice)
(function () {
  var iso = function (x) { return x.getFullYear() + "-" + ("0" + (x.getMonth() + 1)).slice(-2) + "-" + ("0" + x.getDate()).slice(-2); };
  document.querySelectorAll(".dvb-form").forEach(function (f) {
    var a = f.querySelector('[name="date_of_requested_stay"]'), d = f.querySelector('[name="checkout"]');
    if (!a || !d) return;
    a.addEventListener("change", function () {
      if (!a.value) { d.value = ""; return; }
      var p = a.value.split("-"), x = new Date(+p[0], +p[1] - 1, +p[2] + 2);
      d.value = iso(x);
    });
  });
})();

// Discovery Villas popup: every "Request your stay" button ([data-dv-book]) opens the request form in a popup.
// The X, the Escape key or a click outside closes it; the Tab key stays inside it while it is open.
(function () {
  var modal = document.getElementById("dv-book-modal");
  if (!modal) return;
  var box = modal.querySelector(".dvn-modal-box"), opener = null, prev = "";
  function close() {
    modal.classList.remove("is-in");
    setTimeout(function () { modal.hidden = true; }, 220);
    document.documentElement.style.overflow = prev;
    document.removeEventListener("keydown", onKey);
    if (opener && opener.focus) opener.focus();
  }
  function onKey(e) {
    if (e.key === "Escape") { close(); return; }
    if (e.key !== "Tab") return;
    var f = Array.prototype.filter.call(box.querySelectorAll("button, input, select, textarea, a[href]"), function (el) { return !el.disabled && el.tabIndex !== -1 && el.offsetParent !== null; });
    if (!f.length) return;
    if (e.shiftKey && document.activeElement === f[0]) { e.preventDefault(); f[f.length - 1].focus(); }
    else if (!e.shiftKey && document.activeElement === f[f.length - 1]) { e.preventDefault(); f[0].focus(); }
  }
  function open(from) {
    opener = from; prev = document.documentElement.style.overflow;
    modal.hidden = false; modal.scrollTop = 0;
    document.documentElement.style.overflow = "hidden";
    requestAnimationFrame(function () { requestAnimationFrame(function () { modal.classList.add("is-in"); }); });
    document.addEventListener("keydown", onKey);
    var first = box.querySelector("input:not([type=hidden])");
    if (first) first.focus({ preventScroll: true });
  }
  document.querySelectorAll("[data-dv-book]").forEach(function (b) { b.addEventListener("click", function (e) { e.preventDefault(); open(b); }); });
  modal.querySelector(".dvn-modal-x").addEventListener("click", close);
  modal.addEventListener("mousedown", function (e) { if (e.target === modal) close(); });
  if (/[?&]book(=|&|$)/.test(location.search) || location.hash === "#request") open(null); // old booking-page links land here
})();

// Discovery Villas "a day in the life" strip: starts in the middle so photos run off both edges; drag or scroll it
(function () {
  var reel = document.querySelector(".dvn-reel");
  if (!reel) return;
  function mid() { reel.scrollLeft = (reel.scrollWidth - reel.clientWidth) / 2; }
  mid(); window.addEventListener("load", mid);
  var down = null;
  reel.addEventListener("pointerdown", function (e) { if (e.pointerType === "mouse") down = { x: e.clientX, s: reel.scrollLeft }; });
  window.addEventListener("pointermove", function (e) { if (down) reel.scrollLeft = down.s - (e.clientX - down.x); });
  window.addEventListener("pointerup", function () { down = null; });
})();

// Forms: clear the red outline as soon as a flagged field gets a value
document.addEventListener("input", function (e) {
  var el = e.target;
  if (el.classList && el.classList.contains("is-invalid") && el.value) { el.classList.remove("is-invalid"); el.setAttribute("aria-invalid", "false"); }
}, true);
document.addEventListener("change", function (e) {
  var el = e.target;
  if (el.classList && el.classList.contains("is-invalid") && el.value) { el.classList.remove("is-invalid"); el.setAttribute("aria-invalid", "false"); }
}, true);

// Photo carousel (data-carousel): one slide at a time, previous and next buttons, wraps around, swipe on touch.
(function () {
  document.querySelectorAll("[data-carousel]").forEach(function (c) {
    var track = c.querySelector("[data-car-track]"), slides = track ? track.children : [], i = 0, x0 = null;
    if (!track || slides.length < 2) return;
    function go(n) {
      i = (n + slides.length) % slides.length;
      track.style.transform = "translateX(" + (-100 * i) + "%)";
      for (var k = 0; k < slides.length; k++) slides[k].setAttribute("aria-hidden", k === i ? "false" : "true");
    }
    c.querySelector("[data-car-prev]").addEventListener("click", function () { go(i - 1); });
    c.querySelector("[data-car-next]").addEventListener("click", function () { go(i + 1); });
    c.addEventListener("touchstart", function (e) { x0 = e.touches[0].clientX; }, { passive: true });
    c.addEventListener("touchend", function (e) {
      if (x0 === null) return;
      var dx = e.changedTouches[0].clientX - x0; x0 = null;
      if (Math.abs(dx) > 40) go(i + (dx < 0 ? 1 : -1));
    });
    go(0);
  });
})();

// History timeline (data-htl): the center line fills to a mark 60% down the screen; each year lights up as the line reaches it
document.querySelectorAll("[data-htl]").forEach(function (tl) {
  var items = tl.querySelectorAll(".ht-item"), ticking = false;
  function update() {
    ticking = false;
    var r = tl.getBoundingClientRect(), mark = window.innerHeight * 0.62;
    tl.style.setProperty("--ht-fill", (Math.max(0, Math.min(1, (mark - r.top) / r.height)) * 100).toFixed(1) + "%");
    items.forEach(function (it) { var b = it.getBoundingClientRect(); it.classList.toggle("is-reached", b.top + b.height / 2 < mark); });
  }
  window.addEventListener("scroll", function () { if (!ticking) { ticking = true; requestAnimationFrame(update); } }, { passive: true });
  window.addEventListener("resize", update);
  update();
});

// Live Out map: zoom and drag window, pin tooltips with distance, list hover highlights its pin
(function () {
  var nm = document.querySelector('.nm');
  if (!nm) return;
  var win = nm.querySelector('[data-nm-window]'), stage = nm.querySelector('.nm-stage'), tip = nm.querySelector('.nm-tip');
  if (!win || !stage) return;
  var W0 = 1340, H0 = 945, OX = 60, OY = 30; // svg viewBox origin
  var s = 1, tx = 0, ty = 0, fit = 1, pts = {}, last = null, pinch = null, moved = 0, tipFor = null;
  function box() { return win.getBoundingClientRect(); }
  function clamp() {
    var b = box(), w = W0 * s, h = H0 * s, pad = 40;
    tx = w <= b.width ? (b.width - w) / 2 : Math.min(pad, Math.max(b.width - w - pad, tx));
    ty = h <= b.height ? (b.height - h) / 2 : Math.min(pad, Math.max(b.height - h - pad, ty));
  }
  function apply(anim) {
    clamp();
    win.classList.toggle('is-anim', !!anim);
    stage.style.transform = 'translate(' + tx + 'px,' + ty + 'px) scale(' + s + ')';
    stage.style.setProperty('--nm-pk', Math.max(0.45, Math.min(1, 1.15 / Math.sqrt(s / fit))).toFixed(3));
    if (tipFor) place(tipFor);
  }
  function zoomAt(ns, px, py, anim) {
    ns = Math.max(fit, Math.min(fit * 6, ns));
    tx = px - (px - tx) * ns / s; ty = py - (py - ty) * ns / s; s = ns; apply(anim);
  }
  function center(mx, my, ns) { var b = box(); s = ns; tx = b.width / 2 - (mx - OX) * s; ty = b.height / 2 - (my - OY) * s; }
  function reset(anim) {
    var b = box(); fit = Math.min((b.width - 32) / W0, (b.height - 32) / H0);
    if (b.width < 700) center(820, 560, Math.max(fit, 0.72)); else { s = fit; tx = ty = 0; }
    apply(anim);
  }
  function used() { win.classList.add('is-used'); }
  win.addEventListener('pointerdown', function (e) {
    if (e.target.closest('.nm-ctrl')) return;
    pts[e.pointerId] = { x: e.clientX, y: e.clientY };
    var ids = Object.keys(pts);
    if (ids.length === 1) { last = { x: e.clientX, y: e.clientY }; moved = 0; }
    if (ids.length === 2) { var a = pts[ids[0]], c = pts[ids[1]]; pinch = { d: Math.hypot(a.x - c.x, a.y - c.y), s: s }; }
  });
  window.addEventListener('pointermove', function (e) {
    if (!pts[e.pointerId]) return;
    pts[e.pointerId] = { x: e.clientX, y: e.clientY };
    var ids = Object.keys(pts), b = box();
    if (ids.length >= 2 && pinch) {
      var a = pts[ids[0]], c = pts[ids[1]], d = Math.hypot(a.x - c.x, a.y - c.y);
      zoomAt(pinch.s * d / pinch.d, (a.x + c.x) / 2 - b.left, (a.y + c.y) / 2 - b.top); moved = 99; used(); return;
    }
    if (!last) return;
    var dx = e.clientX - last.x, dy = e.clientY - last.y; moved += Math.abs(dx) + Math.abs(dy);
    if (moved > 4) { win.classList.add('is-drag'); try { win.setPointerCapture(e.pointerId); } catch (_) {} tx += dx; ty += dy; apply(); used(); }
    last = { x: e.clientX, y: e.clientY };
  });
  function up(e) {
    delete pts[e.pointerId];
    if (Object.keys(pts).length < 2) pinch = null;
    if (!Object.keys(pts).length) { last = null; win.classList.remove('is-drag'); }
  }
  window.addEventListener('pointerup', up); window.addEventListener('pointercancel', up);
  win.addEventListener('wheel', function (e) {
    if (!(e.ctrlKey || e.metaKey)) return; // plain scrolling keeps scrolling the page
    e.preventDefault(); var b = box();
    zoomAt(s * Math.exp(-e.deltaY * 0.0025), e.clientX - b.left, e.clientY - b.top); used();
  }, { passive: false });
  win.addEventListener('dblclick', function (e) {
    if (e.target.closest('.nm-ctrl')) return;
    var b = box(); zoomAt(s * 1.8, e.clientX - b.left, e.clientY - b.top, true); used();
  });
  nm.querySelectorAll('[data-nm]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var b = box(), k = btn.getAttribute('data-nm'); used();
      if (k === 'fit') { s = fit; apply(true); hide(); return; }
      zoomAt(s * (k === 'in' ? 1.5 : 1 / 1.5), b.width / 2, b.height / 2, true);
    });
  });
  // tooltips
  var ICONS = {
    dine: '<path d="M7 3v8a2 2 0 0 0 4 0V3M9 3v18M17 3c-1.7 0-3 2.2-3 5v5h3v8"/>',
    cup: '<path d="M4 8h13v5a6 6 0 0 1-6 6H10a6 6 0 0 1-6-6V8ZM17 10h1.5a2.5 2.5 0 0 1 0 5H17M8 2.5c0 1.5 1.5 1.5 1.5 3M12 2.5c0 1.5 1.5 1.5 1.5 3"/>',
    park: '<path d="M2 20 9 7l4 7 2-3 7 9H2ZM9 7l2.2 4"/>',
    fuel: '<path d="M4 21V5a2 2 0 0 1 2-2h6a2 2 0 0 1 2 2v16M3 21h12M6 9h6M14 9h2a2 2 0 0 1 2 2v5a1.5 1.5 0 0 0 3 0V8l-3-3"/>',
    wine: '<path d="M8 3h8l-.5 6a3.5 3.5 0 0 1-7 0L8 3ZM12 12.5V20M8.5 21h7"/>',
    cart: '<path d="M3 4h2.5l2.2 11h10.6L20.5 7H6.4M9.5 20a1 1 0 1 0 0-.1M17 20a1 1 0 1 0 0-.1"/>',
    bag: '<path d="M5 8h14l-1 13H6L5 8ZM9 8V6a3 3 0 0 1 6 0v2"/>',
    tool: '<path d="M14.5 6.5a4 4 0 0 0 5 5L12 19a2.1 2.1 0 0 1-3-3l7.5-7.5ZM14.5 6.5 17 4l3 3-2.5 2.5"/>',
    shield: '<path d="M12 3 5 6v6c0 4.5 3 7.5 7 9 4-1.5 7-4.5 7-9V6l-7-3ZM12 9v6M9 12h6"/>',
    spa: '<path d="M3 17c2 0 2-1.5 4.5-1.5S9.5 17 12 17s2.5-1.5 4.5-1.5S19 17 21 17M3 21c2 0 2-1.5 4.5-1.5S9.5 21 12 21s2.5-1.5 4.5-1.5S19 21 21 21M8 12c0-2 2-2.5 2-4.5S8 5 8 3M14 12c0-2 2-2.5 2-4.5S14 5 14 3"/>',
    film: '<path d="M4 5h16v14H4zM8 5v14M16 5v14M4 9h4M4 15h4M16 9h4M16 15h4"/>'
  };
  function place(g) {
    var pin = g.querySelector('.nm-pin'), r = pin.getBoundingClientRect(), b = box(), tw = tip.offsetWidth / 2;
    var x = r.left + r.width / 2 - b.left, y = r.top - b.top;
    var below = y < tip.offsetHeight + 24;
    var cx = Math.max(tw + 8, Math.min(b.width - tw - 8, x));
    tip.classList.toggle('is-below', below);
    tip.style.left = cx + 'px';
    tip.style.setProperty('--nm-tip-x', Math.max(18, Math.min(tw * 2 - 18, tw + x - cx)) + 'px');
    tip.style.top = (below ? r.bottom - b.top : y) + 'px';
  }
  function show(g) {
    tipFor = g; tip.hidden = false;
    var lg = tip.querySelector('.nm-tip-logo'), logo = g.getAttribute('data-logo');
    lg.className = 'nm-tip-logo' + (logo ? '' : ' is-icon');
    lg.innerHTML = logo ? '<img alt="" src="' + logo + '">' :
      '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + (ICONS[g.getAttribute('data-icon')] || ICONS.dine) + '</svg>';
    tip.querySelector('.nm-tip-cat').textContent = g.getAttribute('data-cat') || '';
    tip.querySelector('strong').textContent = g.getAttribute('data-place');
    tip.querySelector('.nm-tip-about').textContent = g.getAttribute('data-about') || '';
    var mi = g.getAttribute('data-mi'), mn = g.getAttribute('data-min');
    var dist = tip.querySelector('.nm-tip-dist');
    dist.textContent = mi ? mi + ' mi away' + (mn ? ', about ' + mn + ' min' : '') : '';
    dist.hidden = !mi;
    nm.querySelectorAll('.nm-place.is-on').forEach(function (o) { if (o !== g) o.classList.remove('is-on'); });
    g.classList.add('is-on'); place(g);
  }
  function hide() { tipFor = null; tip.hidden = true; nm.querySelectorAll('.nm-place.is-on').forEach(function (o) { o.classList.remove('is-on'); }); }
  nm.querySelectorAll('.nm-place').forEach(function (g) {
    g.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse' && !last) show(g); });
    g.addEventListener('pointerleave', function (e) { if (e.pointerType === 'mouse' && tipFor === g) hide(); });
    g.addEventListener('focus', function () { show(g); });
    g.addEventListener('blur', function () { if (tipFor === g) hide(); });
    g.addEventListener('click', function () { if (moved < 5) show(g); });
    g.addEventListener('keydown', function (e) { if (e.key === 'Escape') { g.blur(); hide(); } });
  });
  win.addEventListener('click', function (e) { if (moved < 5 && !e.target.closest('.nm-place, .nm-ctrl')) hide(); });
  nm.querySelectorAll('.nm-lists li').forEach(function (li) {
    var g = nm.querySelector('.nm-place[data-place="' + li.getAttribute('data-place').replace(/"/g, '\\"') + '"]');
    if (!g) return;
    li.addEventListener('mouseenter', function () { nm.classList.add('is-focus'); show(g); });
    li.addEventListener('mouseleave', function () { nm.classList.remove('is-focus'); hide(); });
  });
  var rw = 0;
  window.addEventListener('resize', function () { var w = box().width; if (w !== rw) { rw = w; reset(); } });
  rw = box().width; reset();
})();

// Homepage: subtle parallax on the big photos. Each image drifts a little slower than the page
// and is scaled up just enough that its edges never show. Off for reduced motion.
(function () {
  if (!document.querySelector('.h4-hero')) return;
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var specs = [['.h4-hero-img', 0.08, 1.12], ['.h4-sky > img', 0.07, 1.32], ['.hy-img img', 0.07, 1.14], ['.h4-begin-bg', 0.07, 1.16]];
  var items = [];
  specs.forEach(function (sp) {
    document.querySelectorAll(sp[0]).forEach(function (el) {
      el.classList.add('plx');
      el.style.setProperty('--plx-s', sp[2]);
      items.push({ el: el, box: el.closest('.hy-img, section') || el.parentElement, k: sp[1] });
    });
  });
  if (!items.length) return;
  var ticking = false;
  function run() {
    ticking = false;
    var vh = window.innerHeight;
    items.forEach(function (it) {
      var r = it.box.getBoundingClientRect();
      if (r.bottom < -100 || r.top > vh + 100) return;
      // 0 when the box is centered in the viewport, positive above, negative below
      var off = (r.top + r.height / 2) - vh / 2;
      var max = r.height * (it.el.style.getPropertyValue('--plx-s') - 1) / 2;
      var y = Math.max(-max, Math.min(max, -off * it.k));
      it.el.style.setProperty('--plx', y.toFixed(1) + 'px');
    });
  }
  function onScroll() { if (!ticking) { ticking = true; requestAnimationFrame(run); } }
  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', onScroll);
  run();
})();

// Banner preview (Nov 13): add ?bnr=1, 2 or 3 to any page with a photo banner to try a white wash plus the SunRiver waves.
// Nothing changes without the parameter.
(function () {
  var m = /[?&]bnr=([123])/.exec(location.search);
  if (!m) return;
  document.documentElement.classList.add('bnr', 'bnr-' + m[1]);
  document.querySelectorAll('.fah-hero').forEach(function (h) {
    var w = document.createElement('div'); w.className = 'bnr-wash';
    var v = document.createElement('div'); v.className = 'bnr-waves';
    h.insertBefore(v, h.querySelector('.fah-hero-inner')); h.insertBefore(w, v);
  });
  var hd = document.querySelector('.site-header.overlay'); if (hd) hd.classList.add('on-light');
  // keep the parameter on links so the sample carries across pages
  document.querySelectorAll('a[href^="/"]').forEach(function (a) {
    if (a.getAttribute('href').indexOf('#') === 1 || /\.(pdf|png|jpe?g|webp)$/.test(a.getAttribute('href'))) return;
    var u = new URL(a.href); u.searchParams.set('bnr', m[1]); a.href = u.pathname + u.search + u.hash;
  });
})();

// Homes for sale filter: tap "Filter" to open and close it on phones and tablets
(function () {
  var t = document.querySelector('.filters button.filters-title');
  if (!t) return;
  var box = t.closest('.filters');
  t.addEventListener('click', function () {
    var open = box.classList.toggle('is-open');
    t.setAttribute('aria-expanded', String(open));
  });
})();

// Ad landing pages (/discovery-villas-meta, /firelight-bing): on phones a bar with the page's button slides up from the bottom
// whenever neither request form is on the screen, and goes away while one is.
(function () {
  var bar = document.querySelector('.lpv-sticky');
  if (!bar || !('IntersectionObserver' in window)) return;
  var forms = document.querySelectorAll('.lpv-card, .dvn-book form'), seen = [];
  if (!forms.length) return;
  bar.hidden = false;
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (en) { var k = seen.indexOf(en.target); if (en.isIntersecting && k < 0) seen.push(en.target); if (!en.isIntersecting && k >= 0) seen.splice(k, 1); });
    bar.classList.toggle('is-in', seen.length === 0);
  }, { threshold: 0.05 });
  forms.forEach(function (f) { io.observe(f); });
})();

// Post videos (Bucketlist posts): a video shows as its picture with a play button. Pressing play opens it in the video
// dialog and tells Google Analytics. A post can carry two versions: on a phone the tall one (a Short) opens when there
// is one, everywhere else the wide one. (The attribute is data-post-yt, not data-yt, so the handler above stays out.)
document.querySelectorAll('.post-video[data-post-yt]').forEach(function (box) {
  var btn = box.querySelector('button');
  if (!btn) return;
  srWarmYT(btn);
  btn.addEventListener('click', function () {
    var title = box.getAttribute('data-title') || 'Video', tall = box.getAttribute('data-post-yt-tall');
    var phone = window.matchMedia && window.matchMedia('(max-width: 760px)').matches;
    var useTall = !!(phone && tall), id = useTall ? tall : box.getAttribute('data-post-yt');
    srVideoDialog(id, 'Video: ' + title, btn, !useTall);
    try { if (window.gtag) gtag('event', 'video_start', { video_provider: 'youtube', video_title: title, video_url: 'https://www.youtube.com/watch?v=' + id, video_shape: useTall ? 'tall' : 'wide' }); } catch (e) {}
  });
});

// Email signup card (#sr-pop): the small card with the drifting photos in the bottom right corner. It slides in 15 seconds
// after a page loads, on screens 700px and wider. Closing it or signing up keeps it away for 30 days (this browser).
// Its form is an ordinary data-hs-form, so the Forms block above sends it to HubSpot.
(function () {
  var pop = document.getElementById('sr-pop');
  if (!pop) return;
  var KEY = 'sr_pop_closed', DAYS = 30, DELAY = 15000;
  function recently() { try { var t = +localStorage.getItem(KEY); return !!t && Date.now() - t < DAYS * 864e5; } catch (e) { return false; } }
  function remember() { try { localStorage.setItem(KEY, String(Date.now())); } catch (e) {} }
  function hide() { pop.classList.remove('is-in'); setTimeout(function () { pop.hidden = true; }, 320); }
  function show() {
    if (recently() || window.innerWidth < 700) return;
    // HubSpot's own popup is still switched on for this visitor: never show both
    if (document.querySelector('[id^="hs-overlay-cta"]')) return;
    // not while someone is typing in a form, looking at a photo or video, or has the menu open: try again shortly
    var a = document.activeElement;
    if ((a && /^(INPUT|TEXTAREA|SELECT)$/.test(a.tagName)) || document.querySelector('.lightbox, .vid-modal, .m-nav:not([hidden])')) { setTimeout(show, 5000); return; }
    pop.hidden = false;
    requestAnimationFrame(function () { requestAnimationFrame(function () { pop.classList.add('is-in'); }); });
  }
  pop.querySelector('.sr-pop-x').addEventListener('click', function () { remember(); hide(); });
  pop.addEventListener('keydown', function (e) { if (e.key === 'Escape') { remember(); hide(); } });
  var form = pop.querySelector('form');
  if (form && window.MutationObserver) {
    new MutationObserver(function () { if (form.classList.contains('is-sent')) { remember(); setTimeout(hide, 9000); } }).observe(form, { attributes: true, attributeFilter: ['class'] });
  }
  if (!recently()) setTimeout(show, DELAY);
})();

// Photo viewer (listing pages): any photo in the mosaic, "Photo Gallery", "Video Tour" or the "N Photos" badge opens it.
// Full screen: the photo above a strip of every photo. Arrows, the left and right keys or a swipe move through them;
// + and - (or the wheel, a double-click or a pinch) zoom; the small arrow hides the strip; the X or Escape closes it.
// A video tour is one of the items: it plays in place (YouTube), and starts by itself only when it was asked for.
(function () {
  function icon(d, vb) { return '<svg viewBox="' + (vb || '0 0 24 24') + '" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="' + d + '"/></svg>'; }
  var PLAY = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M8.2 5.4v13.2a.8.8 0 0 0 1.2.7l11-6.6a.8.8 0 0 0 0-1.4l-11-6.6a.8.8 0 0 0-1.2.7z"/></svg>';
  function open(items, start, opener) {
    var n = items.length, cur = Math.max(0, Math.min(n - 1, start || 0)), want = 0;
    var pv = document.createElement('div');
    pv.className = 'pv' + (n < 2 ? ' is-single' : '');
    pv.setAttribute('role', 'dialog'); pv.setAttribute('aria-modal', 'true'); pv.setAttribute('aria-label', 'Photos');
    pv.innerHTML = '<div class="pv-stage"><img class="pv-photo" alt="" draggable="false">' +
      '<p class="pv-count" aria-live="polite"></p>' +
      '<button type="button" class="pv-b pv-close" aria-label="Close photos">' + icon('M5.5 5.5l13 13M18.5 5.5l-13 13') + '</button>' +
      '<div class="pv-zoom" role="group" aria-label="Zoom"><button type="button" data-z="in" aria-label="Zoom in">' + icon('M12 5v14M5 12h14') + '</button>' +
      '<button type="button" data-z="fit" aria-label="Fit the photo to the screen">' + icon('M4 5v5h5M5.5 14a7 7 0 1 0 1.6-7.3L4 10') + '</button>' +
      '<button type="button" data-z="out" aria-label="Zoom out">' + icon('M5 12h14') + '</button></div>' +
      '<button type="button" class="pv-b pv-prev" aria-label="Previous photo">' + icon('M19 12H5M11 6l-6 6 6 6') + '</button>' +
      '<button type="button" class="pv-b pv-next" aria-label="Next photo">' + icon('M5 12h14M13 6l6 6-6 6') + '</button></div>' +
      '<button type="button" class="pv-fold" aria-label="Hide the small photos" aria-expanded="true">' + icon('M2 2l13 7 13-7', '0 0 30 12') + '</button>' +
      '<div class="pv-strip"></div>';
    var stage = pv.querySelector('.pv-stage'), im = pv.querySelector('.pv-photo'), count = pv.querySelector('.pv-count'), strip = pv.querySelector('.pv-strip');
    var zin = pv.querySelector('[data-z="in"]'), zout = pv.querySelector('[data-z="out"]'), zfit = pv.querySelector('[data-z="fit"]'), fold = pv.querySelector('.pv-fold');
    var thumbs = items.map(function (it, i) {
      var b = document.createElement('button');
      b.type = 'button'; b.className = 'pv-thumb' + (it.v ? ' is-vid' : ''); b.setAttribute('aria-label', it.v ? 'Play the video tour' : 'Photo ' + (i + 1) + ' of ' + n);
      b.innerHTML = '<img src="' + it.t + '" alt="" loading="lazy" decoding="async">' + (it.v ? '<span class="pv-play">' + PLAY + '</span>' : '');
      b.addEventListener('click', function () { show(i, true); });
      strip.appendChild(b);
      return b;
    });
    // zoom and pan
    var scale = 1, tx = 0, ty = 0;
    function apply() {
      im.style.transform = scale === 1 ? '' : 'translate(' + tx + 'px,' + ty + 'px) scale(' + scale + ')';
      pv.classList.toggle('is-zoomed', scale > 1);
      zout.disabled = scale <= 1; zfit.disabled = scale <= 1; zin.disabled = scale >= 4;
    }
    function zoomAt(f, cx, cy) {
      if (items[cur].v) return;
      var r = stage.getBoundingClientRect(), ox = (cx === undefined ? r.width / 2 : cx - r.left) - r.width / 2, oy = (cy === undefined ? r.height / 2 : cy - r.top) - r.height / 2;
      var ns = Math.max(1, Math.min(4, scale * f)); f = ns / scale;
      tx = ox - (ox - tx) * f; ty = oy - (oy - ty) * f; scale = ns;
      if (scale === 1) { tx = 0; ty = 0; }
      apply();
    }
    function fit() { scale = 1; tx = 0; ty = 0; apply(); }
    function show(i, play) {
      cur = (i + n) % n;
      var it = items[cur], token = ++want;
      var old = stage.querySelector('.pv-video');
      if (old) old.remove(); // leaving a video stops it
      pv.classList.toggle('is-video', !!it.v);
      fit();
      count.textContent = (cur + 1) + ' of ' + n;
      thumbs.forEach(function (b, k) { b.classList.toggle('is-on', k === cur); if (k === cur) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current'); });
      var t = thumbs[cur];
      if (t && strip.clientWidth) strip.scrollLeft = t.offsetLeft - strip.offsetLeft - (strip.clientWidth - t.offsetWidth) / 2; // keep the current one in the middle
      if (n > 1) [cur + 1, cur - 1].forEach(function (k) { var o = items[(k + n) % n]; if (o.s) new Image().src = o.s; }); // neighbours ready in advance
      if (it.v) {
        pv.classList.remove('is-loading');
        var f = document.createElement('iframe');
        f.className = 'pv-video'; f.title = it.a || 'Video tour';
        f.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen'; f.allowFullscreen = true;
        f.src = 'https://www.youtube.com/embed/' + encodeURIComponent(it.v) + '?rel=0&playsinline=1' + (play ? '&autoplay=1' : '');
        stage.insertBefore(f, im.nextSibling);
        return;
      }
      var pre = new Image();
      pre.onload = pre.onerror = function () { if (token !== want) return; im.src = it.s; im.alt = it.a || ''; pv.classList.remove('is-loading'); };
      pv.classList.add('is-loading');
      pre.src = it.s;
    }
    pv.querySelector('.pv-prev').addEventListener('click', function () { show(cur - 1); });
    pv.querySelector('.pv-next').addEventListener('click', function () { show(cur + 1); });
    pv.querySelector('.pv-close').addEventListener('click', done);
    zin.addEventListener('click', function () { zoomAt(1.5); });
    zout.addEventListener('click', function () { zoomAt(1 / 1.5); });
    zfit.addEventListener('click', fit);
    fold.addEventListener('click', function () {
      var folded = pv.classList.toggle('is-folded');
      fold.setAttribute('aria-expanded', String(!folded)); fold.setAttribute('aria-label', folded ? 'Show the small photos' : 'Hide the small photos');
    });
    stage.addEventListener('wheel', function (e) { e.preventDefault(); zoomAt(e.deltaY < 0 ? 1.15 : 1 / 1.15, e.clientX, e.clientY); }, { passive: false });
    stage.addEventListener('dblclick', function (e) { if (e.target.closest('button')) return; zoomAt(scale > 1.8 ? 1 / scale : 2, e.clientX, e.clientY); });
    // one finger: swipe to the next photo, or drag the photo when zoomed in. Two fingers: pinch to zoom.
    var pts = {}, last = null, pinch = null, sx = null, sy = null;
    stage.addEventListener('pointerdown', function (e) {
      if (e.target.closest('button')) return;
      pts[e.pointerId] = e; last = { x: e.clientX, y: e.clientY }; sx = e.clientX; sy = e.clientY;
      try { stage.setPointerCapture(e.pointerId); } catch (err) {}
    });
    stage.addEventListener('pointermove', function (e) {
      if (!pts[e.pointerId]) return;
      pts[e.pointerId] = e;
      var ids = Object.keys(pts);
      if (ids.length === 2) {
        var a = pts[ids[0]], b = pts[ids[1]], d = Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY);
        if (pinch) zoomAt(d / pinch, (a.clientX + b.clientX) / 2, (a.clientY + b.clientY) / 2);
        pinch = d; sx = null; return;
      }
      if (last && scale > 1) { tx += e.clientX - last.x; ty += e.clientY - last.y; apply(); }
      last = { x: e.clientX, y: e.clientY };
    });
    function up(e) {
      if (!pts[e.pointerId]) return;
      var one = Object.keys(pts).length === 1;
      delete pts[e.pointerId];
      if (Object.keys(pts).length < 2) pinch = null;
      if (!Object.keys(pts).length) last = null;
      if (one && sx !== null && scale === 1 && n > 1 && e.type === 'pointerup') {
        var dx = e.clientX - sx, dy = e.clientY - sy;
        if (Math.abs(dx) > 40 && Math.abs(dx) > Math.abs(dy) * 1.2) show(cur + (dx < 0 ? 1 : -1));
      }
      sx = null;
    }
    stage.addEventListener('pointerup', up); stage.addEventListener('pointercancel', up);
    function onKey(e) {
      if (e.key === 'Escape') { done(); return; }
      if (e.key === 'ArrowLeft' && n > 1) { e.preventDefault(); show(cur - 1); }
      if (e.key === 'ArrowRight' && n > 1) { e.preventDefault(); show(cur + 1); }
      if (e.key === '+' || e.key === '=') zoomAt(1.5);
      if (e.key === '-') zoomAt(1 / 1.5);
      if (e.key === 'Tab') { // keep the Tab key inside the viewer
        var f = Array.prototype.filter.call(pv.querySelectorAll('button:not(:disabled)'), function (b) { return b.offsetParent !== null; });
        if (!f.length) return;
        if (e.shiftKey && document.activeElement === f[0]) { e.preventDefault(); f[f.length - 1].focus(); }
        else if (!e.shiftKey && document.activeElement === f[f.length - 1]) { e.preventDefault(); f[0].focus(); }
      }
    }
    var prevOverflow = document.documentElement.style.overflow;
    function done() {
      pv.remove(); document.removeEventListener('keydown', onKey); document.documentElement.style.overflow = prevOverflow;
      if (opener && opener.focus) opener.focus();
    }
    document.addEventListener('keydown', onKey);
    document.documentElement.style.overflow = 'hidden';
    document.body.appendChild(pv);
    show(cur, true);
    pv.querySelector('.pv-close').focus();
  }
  document.querySelectorAll('[data-pv]').forEach(function (root) {
    var data = root.querySelector('.hm-photos'), items = [];
    try { items = JSON.parse(data.textContent); } catch (e) { items = []; }
    if (!items.length) return;
    root.querySelectorAll('[data-pv-open]').forEach(function (b) {
      b.addEventListener('click', function (e) { e.preventDefault(); open(items, +b.getAttribute('data-pv-open') || 0, b); });
    });
  });
})();

// Homesite locator (listing pages): the community map zoomed in on this home's lot, with a ring around it, a label
// above it and a small map of the whole community in the corner showing which part is on screen.
// It can be zoomed and moved; the corner map follows along.
(function () {
  var NS = 'http://www.w3.org/2000/svg';
  document.querySelectorAll('[data-locator]').forEach(function (card) {
    var svg = card.querySelector('svg.hm-map-svg'), shape = svg && svg.querySelector('.hm-here-shape');
    if (!shape || !svg.viewBox || !shape.getBBox) return;
    var full = svg.viewBox.baseVal, FW = full.width, FH = full.height, b;
    try { b = shape.getBBox(); } catch (e) { return; }
    if (!b.width || !b.height) return;
    var cx = b.x + b.width / 2, cy = b.y + b.height / 2;
    var ring = document.createElementNS(NS, 'circle');
    ring.setAttribute('class', 'hm-ring'); ring.setAttribute('cx', cx); ring.setAttribute('cy', cy); ring.setAttribute('r', Math.max(b.width, b.height) * 0.95);
    svg.appendChild(ring);
    var here = card.querySelector('.hm-here'), mini = card.querySelector('.hm-inset svg'), box = null;
    if (mini) {
      box = document.createElementNS(NS, 'rect');
      box.setAttribute('fill', 'rgba(245,175,28,.25)'); box.setAttribute('stroke', '#F5AF1C'); box.setAttribute('stroke-width', '8');
      var dot = document.createElementNS(NS, 'circle');
      dot.setAttribute('cx', cx); dot.setAttribute('cy', cy); dot.setAttribute('r', 16); dot.setAttribute('fill', '#143250');
      mini.appendChild(box); mini.appendChild(dot);
    }
    // The view is a window onto the whole drawing (the svg's viewBox). It opens on this home's lot and can be zoomed
    // and moved like the lot map (Clark, Dec 2026): scroll or pinch to zoom, drag to move, + and - and "back to the
    // homesite" buttons. Zoomed all the way out it shows the whole community.
    var R = 1, home = null, view = null, minW = 1, maxW = 1, phoneNow = null, raf = 0, tween = 0;
    var zoomBox = document.createElement('div');
    zoomBox.className = 'lotmap-zoom'; zoomBox.setAttribute('role', 'group'); zoomBox.setAttribute('aria-label', 'Map zoom');
    zoomBox.innerHTML = '<button type="button" data-hm-zoom="in" aria-label="Zoom in"><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M10 4v12M4 10h12"/></svg></button>' +
      '<button type="button" data-hm-zoom="out" aria-label="Zoom out"><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M4 10h12"/></svg></button>' +
      '<button type="button" data-hm-zoom="home" aria-label="Back to this homesite"><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M3 7.5V3h4.5M12.5 3H17v4.5M17 12.5V17h-4.5M7.5 17H3v-4.5"/></svg></button>';
    card.appendChild(zoomBox);
    var bIn = zoomBox.querySelector('[data-hm-zoom="in"]'), bOut = zoomBox.querySelector('[data-hm-zoom="out"]'), bHome = zoomBox.querySelector('[data-hm-zoom="home"]');
    var fine = window.matchMedia && window.matchMedia('(hover: hover) and (pointer: fine)').matches, hint = null;
    if (fine) { hint = document.createElement('p'); hint.className = 'lotmap-hint'; hint.textContent = 'Scroll to zoom. Drag to explore.'; card.appendChild(hint); }
    function dismissHint() { if (hint) hint.classList.add('is-gone'); }
    function clampView() {
      view.w = Math.max(minW, Math.min(maxW, view.w));
      var h = view.w / R;
      view.x = view.w >= FW ? (FW - view.w) / 2 : Math.max(0, Math.min(FW - view.w, view.x));
      view.y = h >= FH ? (FH - h) / 2 : Math.max(0, Math.min(FH - h, view.y));
    }
    function draw() {
      raf = 0;
      clampView();
      var h = view.w / R;
      svg.setAttribute('viewBox', view.x + ' ' + view.y + ' ' + view.w + ' ' + h);
      if (here) {
        var lx = (cx - view.x) / view.w * 100, ly = (b.y - view.y) / h * 100;
        here.style.left = lx + '%'; here.style.top = ly + '%';
        here.style.visibility = lx < 2 || lx > 98 || ly < 6 || ly > 100 ? 'hidden' : '';
      }
      if (box) { box.setAttribute('x', view.x); box.setAttribute('y', view.y); box.setAttribute('width', view.w); box.setAttribute('height', h); }
      var moved = Math.abs(view.w - home.w) > home.w * 0.01 || Math.abs(view.x - home.x) > home.w * 0.01 || Math.abs(view.y - home.y) > home.w * 0.01;
      card.classList.toggle('is-moved', moved);
      card.classList.toggle('is-wide', view.w >= FW * 0.8 && h >= FH * 0.8);   // the whole community is on screen, so the corner map steps aside
      bIn.disabled = view.w <= minW * 1.01; bOut.disabled = view.w >= maxW * 0.99; bHome.disabled = !moved;
    }
    function queue() { if (!raf) raf = requestAnimationFrame(draw); }
    function stopTween() { if (tween) { cancelAnimationFrame(tween); tween = 0; } }
    // zoom to a new width keeping the map point under (fx, fy), fractions of the card, where it is
    function zoomTo(nw, fx, fy) {
      nw = Math.max(minW, Math.min(maxW, nw));
      var h = view.w / R, mx = view.x + fx * view.w, my = view.y + fy * h;
      view.w = nw; view.x = mx - fx * nw; view.y = my - fy * (nw / R);
    }
    function glide(to) {
      stopTween();
      if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) { view = to; draw(); return; }
      var from = { x: view.x, y: view.y, w: view.w }, t0 = performance.now();
      (function step(now) {
        var t = Math.min(1, (now - t0) / 260), e = 1 - Math.pow(1 - t, 3);
        view = { x: from.x + (to.x - from.x) * e, y: from.y + (to.y - from.y) * e, w: from.w + (to.w - from.w) * e };
        draw();
        tween = t < 1 ? requestAnimationFrame(step) : 0;
      })(t0);
    }
    function lay() {
      var phone = window.innerWidth <= 860;
      if (phone === phoneNow) return;
      phoneNow = phone;
      var W = phone ? 190 : 330, H = phone ? 200 : 178;
      R = W / H; minW = W / 3; maxW = Math.max(FW, FH * R);
      home = { x: Math.max(0, Math.min(FW - W, cx - W / 2)), y: Math.max(0, Math.min(FH - H, cy - H / 2)), w: W };
      view = { x: home.x, y: home.y, w: home.w };
      stopTween(); draw();
      card.classList.add('is-ready', 'is-live');
    }
    lay();
    window.addEventListener('resize', lay);

    zoomBox.addEventListener('click', function (e) {
      var k = e.target.closest('[data-hm-zoom]'); if (!k) return;
      k = k.getAttribute('data-hm-zoom'); dismissHint();
      if (k === 'home') { glide({ x: home.x, y: home.y, w: home.w }); return; }
      var keep = { x: view.x, y: view.y, w: view.w };
      zoomTo(view.w * (k === 'in' ? 1 / 1.6 : 1.6), 0.5, 0.5); clampView();
      var to = { x: view.x, y: view.y, w: view.w }; view = keep; glide(to);
    });

    // scroll to zoom, with the same care for page scrolling as the lot map: a scroll that began elsewhere on the page
    // carries on across the map, and once the whole community is showing, scrolling out again moves the page
    var pageWheel = -1e9, lastZoom = -1e9, GAP = 350;
    window.addEventListener('wheel', function (e) {
      if (!e.cancelable || !(e.target instanceof Element) || !card.contains(e.target)) pageWheel = e.timeStamp;
    }, { passive: true, capture: true });
    card.addEventListener('wheel', function (e) {
      if (!e.cancelable) return;
      var now = e.timeStamp, pinchZoom = e.ctrlKey || e.metaKey;
      var d = e.deltaY * (e.deltaMode === 1 ? 16 : e.deltaMode === 2 ? card.clientHeight : 1);
      if (!pinchZoom) {
        if (now - pageWheel < GAP) { pageWheel = now; return; }
        if (Math.abs(e.deltaX) > Math.abs(d)) return;
        if (view.w >= maxW * 0.99 && d > 0 && now - lastZoom >= GAP) { pageWheel = now; return; }
      }
      e.preventDefault();
      lastZoom = now; stopTween(); dismissHint();
      var r = card.getBoundingClientRect();
      var k = pinchZoom ? Math.exp(d * 0.01) : Math.exp(Math.max(-150, Math.min(150, d)) * 0.0022);
      zoomTo(view.w * k, (e.clientX - r.left) / r.width, (e.clientY - r.top) / r.height);
      queue();
    }, { passive: false });

    // drag to move (mouse, pen, or one finger once the view has been changed) and two-finger pinch
    var pts = {}, start = null, dragged = false, pinch = null;
    function count() { return Object.keys(pts).length; }
    card.addEventListener('pointerdown', function (e) {
      if (e.target.closest('.lotmap-zoom')) return;
      if (e.pointerType === 'mouse' && e.button !== 0) return;
      pts[e.pointerId] = { x: e.clientX, y: e.clientY };
      dragged = false; stopTween();
      if (count() === 1) start = { px: e.clientX, py: e.clientY, x: view.x, y: view.y };
      if (count() === 2) {
        var p = Object.values(pts), r = card.getBoundingClientRect();
        pinch = { d: Math.hypot(p[0].x - p[1].x, p[0].y - p[1].y), w: view.w, x: view.x, y: view.y,
                  fx: ((p[0].x + p[1].x) / 2 - r.left) / r.width, fy: ((p[0].y + p[1].y) / 2 - r.top) / r.height };
      }
    });
    card.addEventListener('pointermove', function (e) {
      if (!pts[e.pointerId]) return;
      pts[e.pointerId] = { x: e.clientX, y: e.clientY };
      if (pinch && count() >= 2) {
        var p = Object.values(pts), d = Math.hypot(p[0].x - p[1].x, p[0].y - p[1].y);
        view = { x: pinch.x, y: pinch.y, w: pinch.w };
        zoomTo(pinch.w * pinch.d / Math.max(1, d), pinch.fx, pinch.fy);
        dragged = true; dismissHint(); queue();
        return;
      }
      if (!start) return;
      // a finger on the map as it first opens scrolls the page; once the view has been changed it moves the map
      if (e.pointerType === 'touch' && !card.classList.contains('is-moved')) return;
      var dx = e.clientX - start.px, dy = e.clientY - start.py;
      if (!dragged && Math.hypot(dx, dy) < 5) return;
      if (!dragged) { dragged = true; card.classList.add('is-dragging'); dismissHint(); try { card.setPointerCapture(e.pointerId); } catch (err) {} }
      var r = card.getBoundingClientRect();
      view.x = start.x - dx / r.width * view.w; view.y = start.y - dy / r.height * (view.w / R);
      queue();
    });
    function up(e) {
      delete pts[e.pointerId];
      if (count() < 2) pinch = null;
      if (count() === 0) { start = null; card.classList.remove('is-dragging'); }
      else if (count() === 1) { var p = Object.values(pts)[0]; start = { px: p.x, py: p.y, x: view.x, y: view.y }; }
    }
    card.addEventListener('pointerup', up);
    card.addEventListener('pointercancel', up);
    card.addEventListener('dblclick', function (e) {
      if (e.target.closest('.lotmap-zoom')) return;
      var r = card.getBoundingClientRect(), keep = { x: view.x, y: view.y, w: view.w };
      zoomTo(view.w / 1.8, (e.clientX - r.left) / r.width, (e.clientY - r.top) / r.height); clampView();
      var to = { x: view.x, y: view.y, w: view.w }; view = keep; dismissHint(); glide(to);
    });
    card.addEventListener('mousedown', function (e) { if (e.detail > 1) e.preventDefault(); });
  });
})();

// Mortgage calculator (/mortgage): compares a conventional loan with a HECM for Purchase as the sliders move.
// Conventional: the usual fixed-payment formula for principal and interest. HECM: HUD's principal limit factor for
// the youngest borrower's age and the example rate (the table in #mg-plf, from hud.gov) times the home price gives
// the loan; the rest of the price is the down payment. Mortgage insurance and closing costs are left out of both.
(function () {
  var root = document.querySelector('[data-mg-calc]'), data = document.getElementById('mg-plf');
  if (!root || !data) return;
  var T; try { T = JSON.parse(data.textContent); } catch (e) { return; }
  var $ = function (id) { return document.getElementById(id); };
  var price = $('mg-price'), rate = $('mg-rate'), down = $('mg-down'), age = $('mg-age');
  var money = function (n) { return '$' + Math.round(n).toLocaleString('en-US'); };
  var pct = function (n) { return (Math.round(n * 10) / 10).toString().replace(/\.0$/, '') + '%'; };
  function fill(el) { el.style.setProperty('--p', ((el.value - el.min) / (el.max - el.min) * 100) + '%'); }
  function plf(a, r) { // nearest age and rate in the table (both sliders only produce values that are in it)
    var ai = Math.max(0, Math.min(T.ages.length - 1, T.ages.indexOf(a))), ri = 0, best = 99;
    T.rates.forEach(function (x, i) { var d = Math.abs(x - r); if (d < best) { best = d; ri = i; } });
    return T.plf[ai][ri];
  }
  function run() {
    var P = +price.value, r = +rate.value, d = +down.value, a = +age.value;
    var term = +(root.querySelector('input[name="mg-term"]:checked') || { value: 30 }).value;
    [price, rate, down, age].forEach(fill);
    $('mg-price-out').textContent = money(P);
    $('mg-rate-out').textContent = r.toFixed(2).replace(/0$/, '').replace(/\.0$/, '') + '%';
    $('mg-down-out').textContent = d + '%';
    $('mg-age-out').textContent = a;
    // conventional
    var cDown = P * d / 100, loan = P - cDown, m = r / 100 / 12, n = term * 12;
    var pay = m ? loan * m / (1 - Math.pow(1 + m, -n)) : loan / n;
    $('mg-conv-pay').textContent = money(pay);
    $('mg-conv-down').textContent = money(cDown);
    $('mg-conv-loan').textContent = money(loan);
    $('mg-conv-ten').textContent = money(pay * Math.min(120, n));
    $('mg-bar-conv').style.width = d + '%';
    // HECM for Purchase
    var hLoan = P * plf(a, r), hDown = P - hLoan;
    $('mg-hecm-loan').textContent = money(hLoan);
    $('mg-hecm-down').textContent = money(hDown) + ' (' + pct(hDown / P * 100) + ')';
    $('mg-bar-hecm').style.width = (hDown / P * 100) + '%';
  }
  root.addEventListener('input', run);
  root.addEventListener('change', run);
  run();
})();
