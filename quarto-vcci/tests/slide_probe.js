/* Run inside a rendered deck by deck.mjs (never shipped): goes through every slide and step and returns what a viewer would see
   wrong. */
(async function () {
  const out = { width: innerWidth, slides: 0, parts: 0, outside: [], clipped: [], covered: [], fonts: [], small: [], arcs: [], steps: [], footer: [], loaded: [] };
  const BRAND = /^["']?(Lora|Be Vietnam Pro|JetBrains Mono)\b/, small = innerWidth < 1000;
  const visible = e => { for (let x = e; x && x.nodeType === 1; x = x.parentElement) { const s = getComputedStyle(x); if (s.display === 'none' || s.visibility === 'hidden' || s.opacity === '0') return false; } return true; };
  const add = (list, text) => { if (list.length < 40 && !list.includes(text)) list.push(text); };
  while (!(window.Reveal && Reveal.isReady())) await new Promise(r => setTimeout(r, 50));
  await document.fonts.ready;
  await new Promise(r => setTimeout(r, 300));
  Reveal.configure({ scrollActivationWidth: 0, transition: 'none' });   // one slide at a time, also on a phone
  dispatchEvent(new Event('resize'));
  const parts = document.querySelectorAll('.slides .vcci-part');
  out.parts = parts.length;
  parts.forEach((p, k) => {
    const a = [...p.querySelectorAll('.drum-arc path')], gold = a.map((x, i) => x.classList.contains('other') ? -1 : i).filter(i => i >= 0);
    if (a.length !== parts.length || gold.length !== 1 || gold[0] !== k) add(out.arcs, `part ${k + 1}: ${a.length} arcs, gold ${gold}`);
  });
  // a box around the text that hides what sticks out of it (scrolling is no help on a slide)
  const cut = (e, slide, r) => { for (let x = e; x && x !== slide; x = x.parentElement) { const s = getComputedStyle(x), b = x.getBoundingClientRect();
    if (s.display !== 'inline' && ((s.overflowX !== 'visible' && (r.left < b.left - 2 || r.right > b.right + 2)) || (s.overflowY !== 'visible' && (r.top < b.top - 4 || r.bottom > b.bottom + 4)))) return true; } return false; };
  function look(slide, n) {
    const scale = Reveal.getScale(), box = slide.getBoundingClientRect(), blue = slide.matches('.vcci-cover, .vcci-part');
    const low = [...slide.querySelectorAll('.source, aside:not(.notes), div.aside')].filter(visible).map(e => e.getBoundingClientRect().top);
    const floor = low.length ? Math.min(...low) : box.bottom - 60 * scale;
    const walk = document.createTreeWalker(slide, NodeFilter.SHOW_TEXT);
    for (let t; (t = walk.nextNode());) {
      const e = t.parentElement;
      if (!t.data.trim() || !visible(e) || e.closest('.notes, style, script, title, desc')) continue;
      const range = document.createRange(); range.selectNodeContents(t);
      const name = `slide ${n} "${t.data.trim().slice(0, 28)}"`, s = getComputedStyle(e), chart = e.closest('svg'), math = e.closest('math');
      for (const r of range.getClientRects()) {
        if (r.left < box.left - 1 || r.right > box.right + 1 || r.top < box.top - 1 || r.bottom > box.bottom + 1) add(out.outside, name);
        else if (!math && cut(e, slide, r)) add(out.clipped, name);
        else if (!blue && !e.closest('.source, aside, div.aside, .contact') && r.bottom > floor + 2) add(out.covered, name);
      }
      if (!math && !BRAND.test(s.fontFamily)) add(out.fonts, `${name}: ${s.fontFamily.slice(0, 40)}`);
      if (small && !chart && !math && !e.closest('sup') && parseFloat(s.fontSize) * scale < 9.9) add(out.small, `${name}: ${(parseFloat(s.fontSize) * scale).toFixed(1)} px`);
    }
    if (!blue) slide.querySelectorAll('svg.chart, img, table').forEach(e => { if (visible(e) && e.getBoundingClientRect().bottom > floor + 2) add(out.covered, `slide ${n} ${e.tagName.toLowerCase()}`); });
  }
  let n = 0;
  for (const slide of Reveal.getSlides()) {
    n++;
    const { h, v } = Reveal.getIndices(slide);
    Reveal.slide(h, v, -1);
    look(slide, n);
    const footer = document.querySelector('.reveal .footer');
    if (footer && slide.matches('.vcci-cover') && visible(footer)) add(out.footer, 'footer on the cover');
    const block = slide.querySelector('.code-steps');
    for (let k = 0; ; k++) {
      if (block) {
        const shown = [...block.querySelectorAll('.step')].map((e, i) => visible(e) ? i : -1).filter(i => i >= 0);
        if (shown.join() !== String(k)) add(out.steps, `slide ${n} code step ${k + 1} shows chart ${shown.map(i => i + 1).join() || 'none'}`);
      }
      if (!Reveal.availableFragments().next) break;
      Reveal.nextFragment();
      look(slide, n);
    }
  }
  out.slides = n;
  out.loaded = [...new Set([...document.fonts].filter(f => f.status === 'loaded').map(f => f.family.replace(/["']/g, '')))].sort();
  return out;
})();
