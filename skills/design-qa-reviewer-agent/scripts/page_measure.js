// Measures the page you are looking at: contrast, sideways scroll, cut text, covered buttons, small targets,
// edges that are off by a few pixels, uneven gaps and cards, stretched images. It changes nothing and sends nothing.
//
// No install: open your page, open the browser console, paste this whole file, press Enter. It also works on a page
// behind your login. For phone width switch on the device view first. page_measure.mjs runs the same file for you.
(() => {
  const D = document, W = window, de = D.documentElement;
  const findings = [], looked = { texts: 0, targets: 0, images: 0, blocks: 0 };
  let unread = 0;
  const px = (v) => Math.round(v * 10) / 10;
  const all = [...(D.body || de).querySelectorAll('*')].filter((e) => !e.closest('svg') || e.tagName.toLowerCase() === 'svg');
  const styles = new Map();
  const css = (e) => styles.get(e) || (styles.set(e, getComputedStyle(e)), styles.get(e));
  const own = (e) => [...e.childNodes].filter((n) => n.nodeType === 3).map((n) => n.data.trim()).join(' ').trim();
  const say = (e) => (e.innerText || e.getAttribute('aria-label') || e.alt || '').trim().replace(/\s+/g, ' ').slice(0, 24);
  const name = (e) => {
    if (e.id && !/\d{3,}|:/.test(e.id)) return '#' + e.id;
    const c = typeof e.className === 'string' ? e.className.trim().split(/\s+/).filter((x) => x && !/[:[\]/]/.test(x)).slice(0, 2) : [];
    const up = c.length ? '' : e.parentElement && e.parentElement !== D.body ? name(e.parentElement).split(' ').pop() + ' > ' : '';
    return up + e.tagName.toLowerCase() + c.map((x) => '.' + x).join('');
  };
  const box = (e) => {
    const r = e.getBoundingClientRect();
    return { x: r.left + W.scrollX, y: r.top + W.scrollY, w: r.width, h: r.height };
  };
  const shown = (e) => {
    const r = e.getBoundingClientRect(), s = css(e);
    if (r.width < 2 || r.height < 2 || s.visibility !== 'visible') return false;
    for (let p = e; p; p = p.parentElement) {
      if (css(p).display === 'none' || Number(css(p).opacity) < 0.02) return false;
      if (p.getAttribute('aria-hidden') === 'true' && p !== e && css(p).position === 'fixed') return false;
    }
    return true;
  };
  const add = (level, kind, e, detail, key) => findings.push({ level, kind, where: name(e), text: say(e), detail, key: key || kind + name(e) + detail, box: box(e) });

  // Colours of any kind (rgb, hsl, oklch, color-mix) become red, green, blue and alpha on a canvas.
  const pen = D.createElement('canvas').getContext('2d', { willReadFrequently: true });
  const seen = new Map();
  const rgba = (c) => {
    if (!seen.has(c)) {
      pen.clearRect(0, 0, 1, 1); pen.fillStyle = '#000'; pen.fillStyle = c; pen.fillRect(0, 0, 1, 1);
      const [r, g, b, a] = pen.getImageData(0, 0, 1, 1).data;
      seen.set(c, [r, g, b, a / 255]);
    }
    return seen.get(c);
  };
  const over = (f, b) => [0, 1, 2].map((i) => f[i] * f[3] + b[i] * (1 - f[3])).concat(1);
  const lum = (c) => [0.2126, 0.7152, 0.0722].reduce((t, k, i) => {
    const v = c[i] / 255;
    return t + k * (v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4);
  }, 0);
  const ratio = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p); return (x + 0.05) / (y + 0.05); };
  const hex = (c) => '#' + c.slice(0, 3).map((v) => Math.round(v).toString(16).padStart(2, '0')).join('');
  const scheme = css(de).colorScheme || '';
  const canvasBase = scheme.includes('dark') && !scheme.includes('light') || (scheme.includes('dark') && W.matchMedia('(prefers-color-scheme: dark)').matches) ? [18, 18, 18, 1] : [255, 255, 255, 1];

  // Pictures and coloured layers that can lie behind a text without being its parent.
  const layered = all.filter((e) => css(e).position !== 'fixed' && (/^(IMG|VIDEO|CANVAS|IFRAME)$/.test(e.tagName) || /url\(/.test(css(e).backgroundImage)
    || css(e).position === 'absolute' && (css(e).backgroundImage !== 'none' || rgba(css(e).backgroundColor)[3] > 0))).map((e) => ({ e, b: box(e) }));

  // Every ground a text can stand on: one colour, the stops of a gradient or null when a picture is behind it.
  const grounds = (e) => {
    const layers = [];
    let floor = de;
    for (let p = e; p; p = p.parentElement) {
      const s = css(p);
      if (s.backgroundImage !== 'none' && !(p === e && s.webkitBackgroundClip === 'text')) {
        if (/url\(|image-set|paint\(/.test(s.backgroundImage)) return null;
        const stops = s.backgroundImage.match(/(?:rgba?|hsla?|oklch|oklab|lab|lch|color)\([^()]*\)|#[0-9a-f]{3,8}/gi) || [];
        layers.push(stops.map(rgba));
      }
      const c = rgba(s.backgroundColor);
      if (c[3] > 0) layers.push([c]);
      if (c[3] > 0.99) { floor = p; break; }
    }
    const t = box(e), x = t.x + Math.min(t.w / 2, 40), y = t.y + t.h / 2;
    if (layered.some(({ e: m, b }) => !m.contains(e) && !e.contains(m) && floor.contains(m) && b.x <= x && x <= b.x + b.w && b.y <= y && y <= b.y + b.h)) return null;
    let out = [canvasBase];
    for (const layer of layers.reverse()) if (layer.length) out = out.flatMap((b) => layer.map((f) => over(f, b))).slice(0, 64);
    return out;
  };
  const fix = (fg, bgs, need) => {
    const dark = bgs.every((b) => lum(b) > 0.18);
    for (let i = 1; i <= 50; i++) {
      const c = fg.slice(0, 3).map((v) => (dark ? v * (1 - i / 50) : v + (255 - v) * (i / 50)));
      if (bgs.every((b) => ratio(c, b) >= need + 0.02)) return hex(c);
    }
    return null;
  };

  const texts = all.filter((e) => own(e) && !/^(SCRIPT|STYLE|NOSCRIPT|TITLE|OPTION)$/.test(e.tagName) && shown(e));
  const sizes = new Map(), families = new Map();
  for (const e of texts) {
    const s = css(e), size = parseFloat(s.fontSize), bold = Number(s.fontWeight) >= 700;
    sizes.set(size, (sizes.get(size) || 0) + 1);
    families.set(s.fontFamily.split(',')[0].replace(/["']/g, ''), true);
    if (e.closest('[disabled],[aria-disabled=true]')) continue;
    const r = e.getBoundingClientRect();
    if (s.clip !== 'auto' && s.position === 'absolute' && r.width < 3) continue;
    looked.texts++;
    if (e.closest('[aria-hidden=true]') || !/[\p{L}\p{N}]/u.test(own(e))) continue; // decoration
    const bgs = grounds(e);
    if (!bgs || s.webkitBackgroundClip === 'text' || rgba(s.color)[3] === 0) { unread++; continue; }
    let alpha = 1;
    for (let p = e; p; p = p.parentElement) alpha *= Number(css(p).opacity);
    const c = rgba(s.color), fg = [c[0], c[1], c[2], c[3] * alpha];
    const large = size >= 24 || (bold && size >= 18.66), need = large ? 3 : 4.5;
    const worst = bgs.map((b) => [ratio(over(fg, b), b), b]).sort((a, b) => a[0] - b[0])[0];
    if (worst[0] < need) {
      const on = hex(over(fg, worst[1])), better = fix(over(fg, worst[1]), bgs, need);
      add(large ? 'Major' : 'Critical', 'contrast', e, `${on} on ${hex(worst[1])} is ${worst[0].toFixed(2)}:1, needs ${need}:1` + (better ? `. ${better} passes` : ''), 'contrast' + on + hex(worst[1]) + need);
    }
    if (size < 12) add('Minor', 'tiny text', e, `${px(size)} px`, 'tiny' + size);
  }

  const wide = de.clientWidth;
  if (de.scrollWidth > wide + 1) {
    const held = (e) => { for (let p = e.parentElement; p && p !== D.body; p = p.parentElement) if (css(p).overflowX !== 'visible') return true; return false; };
    const out = all.filter((e) => shown(e) && e.getBoundingClientRect().right + W.scrollX > wide + 1 && css(e).position !== 'fixed' && !held(e));
    const first = out.filter((e) => !out.includes(e.parentElement)).slice(0, 3); // the outermost one that sticks out, not its cells
    for (const e of first.length ? first : [D.body || de]) add('Major', 'sideways scroll', e, `ends ${px(e.getBoundingClientRect().right + W.scrollX - wide)} px outside a ${wide} px screen`);
  }

  for (const e of texts) {
    const s = css(e);
    if (!/hidden|clip/.test(s.overflowX + s.overflowY)) continue;
    const dx = e.scrollWidth - e.clientWidth, dy = e.scrollHeight - e.clientHeight;
    const dots = s.textOverflow === 'ellipsis' || (s.webkitLineClamp && s.webkitLineClamp !== 'none');
    if (dx > 1 && e.clientWidth > 2) add(dots ? 'Minor' : 'Major', 'cut text', e, dots ? `${dx} px hidden behind dots${e.title ? '' : ', and no title shows the rest'}` : `${dx} px cut off at the side`);
    else if (dy > 3 && e.clientHeight > 2 && !dots) add('Major', 'cut text', e, `${dy} px cut off at the bottom`);
  }

  const targets = all.filter((e) => e.matches('a[href],button,input:not([type=hidden]),select,textarea,summary,[role=button],[role=link],[role=checkbox],[role=tab],[role=switch]') && shown(e));
  const spots = targets.map((e) => ({ e, r: e.getBoundingClientRect() }));
  let under44 = 0;
  for (const { e, r } of spots) {
    looked.targets++;
    if (Math.min(r.width, r.height) < 44) under44++;
    if (r.width >= 24 && r.height >= 24) continue;
    if (css(e).display.startsWith('inline') && e.tagName === 'A' && e.parentElement && own(e.parentElement)) continue; // a link inside a sentence
    if (/^(checkbox|radio)$/.test(e.type) && css(e).appearance !== 'none') continue; // drawn by the browser
    if (/^(checkbox|radio)$/.test(e.type) && e.labels && [...e.labels].some((l) => l.getBoundingClientRect().height >= 24)) continue;
    const cx = r.left + r.width / 2, cy = r.top + r.height / 2;
    const near = spots.find((o) => {
      if (o.e === e || o.e.contains(e) || e.contains(o.e)) return false;
      const small = o.r.width < 24 || o.r.height < 24;
      if (small) return Math.hypot(o.r.left + o.r.width / 2 - cx, o.r.top + o.r.height / 2 - cy) < 24;
      return Math.hypot(Math.max(o.r.left - cx, 0, cx - o.r.right), Math.max(o.r.top - cy, 0, cy - o.r.bottom)) < 12;
    });
    if (near) add('Major', 'small target', e, `${px(r.width)} x ${px(r.height)} px with ${name(near.e)} too close. Needs 24 x 24 px or room around it`);
  }

  // What a fixed bar covers when nothing more can be scrolled.
  const back = [W.scrollX, W.scrollY];
  for (const where of ['top', 'end']) {
    W.scrollTo({ left: 0, top: where === 'top' ? 0 : de.scrollHeight, behavior: 'instant' });
    for (const e of targets) {
      const r = e.getBoundingClientRect(), x = r.left + r.width / 2, y = r.top + r.height / 2;
      if (x < 0 || y < 0 || x >= W.innerWidth || y >= W.innerHeight) continue;
      if (where === 'top' && y > W.innerHeight * 0.5 && de.scrollHeight > W.innerHeight + 40) continue;
      const hit = D.elementFromPoint(x, y);
      if (hit && hit !== e && !e.contains(hit) && !hit.contains(e) && !(e.labels && [...e.labels].some((l) => l.contains(hit)))) {
        let bar = hit; while (bar && !/fixed|sticky|absolute/.test(css(bar).position)) bar = bar.parentElement;
        if (bar) add('Critical', 'covered', e, `${name(bar)} lies over it at the ${where} of the page`, 'covered' + name(e) + name(bar));
      }
    }
  }
  W.scrollTo({ left: back[0], top: back[1], behavior: 'instant' });

  // Edges, gaps and cards that are almost right.
  const solid = (e) => { const s = css(e); return parseFloat(s.borderTopWidth) > 0 && rgba(s.borderTopColor)[3] > 0.05 || rgba(s.backgroundColor)[3] > 0.05 || s.boxShadow !== 'none'; };
  const kids = (p) => [...p.children].filter((e) => shown(e) && !/absolute|fixed/.test(css(e).position) && css(e).display !== 'inline' && !/^(BR|SCRIPT|STYLE|TR|TD|TH|OPTION)$/.test(e.tagName) && css(e).transform === 'none');
  for (const p of all) {
    if (p.closest('table') || p.children.length < 2) continue;
    const k = kids(p); if (k.length < 2) continue;
    looked.blocks++;
    const r = k.map((e) => e.getBoundingClientRect());
    const column = r.every((b, i) => !i || b.top >= r[i - 1].bottom - 1);
    const row = r.every((b) => Math.abs(b.top + b.height / 2 - r[0].top - r[0].height / 2) < Math.max(b.height, r[0].height));
    if (column && k.length > 2) {
      const lefts = r.map((b) => b.left), main = lefts.slice().sort((a, b) => lefts.filter((x) => Math.abs(x - b) < 0.6).length - lefts.filter((x) => Math.abs(x - a) < 0.6).length)[0];
      if (lefts.filter((x) => Math.abs(x - main) < 0.6).length * 2 > k.length) k.forEach((e, i) => { const d = Math.abs(lefts[i] - main); if (d > 0.9 && d <= 6) add('Minor', 'left edge off', e, `${px(d)} px off the line of ${k.length - 1} neighbours`); });
    }
    const same = k.length > 1 && new Set(k.map((e) => e.tagName + (typeof e.className === 'string' ? e.className.split(/\s+/)[0] : ''))).size === 1;
    if (column && same && k.length > 3) {
      const gaps = r.slice(1).map((b, i) => px(b.top - r[i].bottom)), usual = gaps.slice().sort((a, b) => gaps.filter((x) => Math.abs(x - b) < 0.6).length - gaps.filter((x) => Math.abs(x - a) < 0.6).length)[0];
      if (gaps.filter((g) => Math.abs(g - usual) < 0.6).length * 2 > gaps.length) gaps.forEach((g, i) => { if (Math.abs(g - usual) > 0.9) add('Minor', 'uneven gap', k[i + 1], `${g} px above it, ${usual} px between the others`); });
    }
    if (row && !column && same && k.every(solid)) {
      const hs = r.map((b) => b.height), top = Math.max(...hs), low = Math.min(...hs);
      if (top - low > 1 && top - low < top * 0.5) add('Major', 'uneven cards', k[hs.indexOf(low)], `${px(low)} px tall beside ${px(top)} px in one row`);
      const last = k.map((e) => [...e.querySelectorAll('a[href],button')].filter(shown).pop());
      if (last.every(Boolean)) { const t = last.map((b) => b.getBoundingClientRect().top), d = Math.max(...t) - Math.min(...t); if (d > 1 && d < top) add('Major', 'buttons not in line', last[t.indexOf(Math.min(...t))], `${px(d)} px higher than the lowest one in the row`); }
    }
  }

  for (const e of all.filter((x) => x.tagName === 'IMG' && shown(x))) {
    looked.images++;
    if (e.complete && !e.naturalWidth) { add('Critical', 'broken image', e, 'did not load'); continue; }
    const r = e.getBoundingClientRect(), s = css(e), svg = /\.svg(\?|$)|^data:image\/svg/i.test(e.currentSrc || e.src);
    if (!e.naturalWidth || !e.naturalHeight) continue;
    const off = (r.width / r.height) / (e.naturalWidth / e.naturalHeight);
    if (s.objectFit === 'fill' && (off > 1.03 || off < 0.97)) add('Major', 'stretched image', e, `shown ${px(r.width)} x ${px(r.height)}, the file is ${e.naturalWidth} x ${e.naturalHeight}`);
    if (!svg && e.naturalWidth < r.width * W.devicePixelRatio * 0.9) add('Minor', 'blurry image', e, `${e.naturalWidth} px file on ${Math.round(r.width * W.devicePixelRatio)} screen pixels`);
  }

  const order = { Critical: 0, Major: 1, Minor: 2 }, groups = new Map();
  for (const f of findings) groups.has(f.key) ? groups.get(f.key).times++ : groups.set(f.key, { ...f, times: 1 });
  const result = {
    screen: `${W.innerWidth} x ${W.innerHeight}`, looked, unread, under44,
    sizes: [...sizes.keys()].sort((a, b) => a - b).map(px), families: [...families.keys()],
    findings: [...groups.values()].sort((a, b) => order[a.level] - order[b.level]),
  };
  if (!W.__pageMeasureQuiet) {
    console.table(result.findings.map(({ level, kind, where, text, detail, times }) => ({ level, kind, where, text, detail, times })));
    console.log(`Looked at ${looked.texts} texts, ${looked.targets} targets, ${looked.images} images and ${looked.blocks} groups at ${result.screen}. ${result.findings.length} findings.`);
    if (unread) console.log(`${unread} texts stand on a picture or have a picture as their colour: judge those by eye.`);
    if (!looked.texts) console.log('No text was found, so nothing was checked. Is the page loaded?');
  }
  return result;
})();
