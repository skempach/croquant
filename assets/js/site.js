/* Small, dependency-free enhancements. The page is complete without this file. */
(() => {
  // Table of contents: mark the section being read.
  const links = [...document.querySelectorAll('.toc a[href^="#"]')];
  const heads = links
    .map(a => [document.getElementById(decodeURIComponent(a.hash.slice(1))), a])
    .filter(([h]) => h);
  if (heads.length) {
    let queued = false;
    const spy = () => {
      queued = false;
      let active = null;
      for (const [h, a] of heads) if (h.getBoundingClientRect().top < 140) active = a;
      for (const a of links) {
        a.classList.toggle('is-active', a === active);
        if (a === active) a.setAttribute('aria-current', 'location'); else a.removeAttribute('aria-current');
      }
    };
    addEventListener('scroll', () => { if (!queued) { queued = true; requestAnimationFrame(spy); } }, { passive: true });
    spy();
  }

  // Backtest checklist: count the ticks (nothing is stored or sent anywhere).
  const boxes = [...document.querySelectorAll('.checklist input[type=checkbox]')];
  if (boxes.length) {
    const count = document.querySelector('[data-checklist-count]');
    const done = document.querySelector('[data-checklist-done]');
    const n = document.querySelector('[data-checked]');
    const update = () => {
      const k = boxes.filter(b => b.checked).length;
      n.textContent = k;
      done.hidden = k !== boxes.length;
    };
    count.hidden = false;
    boxes.forEach(b => b.addEventListener('change', update));
    update();
  }

  // Charts draw in once, when they come into view. Skipped for reduced motion.
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const lines = svg => svg.querySelectorAll('path.s1:not(.bar), path.s2:not(.bar)');
  const pending = new Set(document.querySelectorAll('.chart-svg svg'));
  for (const svg of pending) {
    for (const p of lines(svg)) {
      const len = p.getTotalLength();
      p.style.strokeDasharray = len;
      p.style.strokeDashoffset = len;
    }
    svg.querySelectorAll('path.bar').forEach((b, i) => { b.style.transitionDelay = `${i * 35}ms`; });
    svg.classList.add('will-draw');
  }
  const draw = svg => {
    svg.classList.add('drawn');
    for (const p of lines(svg)) p.style.strokeDashoffset = 0;
  };
  let queued = false;
  const check = () => {
    queued = false;
    const vh = innerHeight || document.documentElement.clientHeight;
    for (const svg of pending) {
      const r = svg.getBoundingClientRect();
      if (r.top < vh * 0.85 && r.bottom > 0) { draw(svg); pending.delete(svg); }
    }
    if (!pending.size) { removeEventListener('scroll', onScroll); removeEventListener('resize', onScroll); }
  };
  const onScroll = () => { if (!queued) { queued = true; requestAnimationFrame(check); } };
  addEventListener('scroll', onScroll, { passive: true });
  addEventListener('resize', onScroll);
  setTimeout(check, 60); // charts already in view on load
})();
