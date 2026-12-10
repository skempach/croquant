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

  // Guess the verdict: pick first, then the answer opens. The score lives only in this page.
  const game = document.querySelector('[data-guess]');
  if (game) {
    const score = game.querySelector('[data-guess-score]');
    const right = game.querySelector('[data-guess-right]');
    const done = game.querySelector('[data-guess-done]');
    let r = 0, d = 0;
    for (const card of game.querySelectorAll('.guess-card')) {
      const opts = card.querySelector('.guess-options');
      const reveal = card.querySelector('.guess-reveal');
      const result = card.querySelector('[data-guess-result]');
      card.classList.add('is-playable');
      opts.hidden = false;
      for (const btn of opts.querySelectorAll('button')) {
        btn.addEventListener('click', () => {
          const ok = btn.dataset.pick === card.dataset.answer;
          for (const b of opts.querySelectorAll('button')) {
            b.disabled = true;
            if (b.dataset.pick === card.dataset.answer) b.classList.add('is-answer');
          }
          btn.classList.add('is-picked');
          result.textContent = ok ? game.dataset.rightText : game.dataset.wrongText;
          result.classList.add(ok ? 'is-right' : 'is-wrong');
          result.hidden = false;
          reveal.open = true;
          d += 1; if (ok) r += 1;
          right.textContent = r; done.textContent = d; score.hidden = false;
          result.focus({ preventScroll: true });
        });
      }
    }
  }

  // Latest-verdicts bar: arrows and faded edges when the pills overflow; the mouse wheel scrolls it sideways.
  for (const box of document.querySelectorAll('.tape-scroll')) {
    const list = box.querySelector('.tape-list');
    const prev = box.querySelector('.tape-prev');
    const next = box.querySelector('.tape-next');
    const sync = () => {
      const max = list.scrollWidth - list.clientWidth;
      const p = list.scrollLeft > 2, n = list.scrollLeft < max - 2;
      prev.hidden = !p; next.hidden = !n;
      box.classList.toggle('can-prev', p); box.classList.toggle('can-next', n);
    };
    const step = dir => list.scrollBy({ left: dir * list.clientWidth * 0.8 });
    prev.addEventListener('click', () => step(-1));
    next.addEventListener('click', () => step(1));
    list.addEventListener('scroll', sync, { passive: true });
    list.addEventListener('wheel', e => {
      if (list.scrollWidth <= list.clientWidth || Math.abs(e.deltaX) > Math.abs(e.deltaY)) return;
      const max = list.scrollWidth - list.clientWidth;
      if ((e.deltaY < 0 && list.scrollLeft <= 0) || (e.deltaY > 0 && list.scrollLeft >= max)) return;
      e.preventDefault();
      list.scrollBy({ left: e.deltaY, behavior: 'instant' });
    }, { passive: false });
    addEventListener('resize', sync);
    const cur = list.querySelector('[aria-current]');
    if (cur) {
      // Bring the current case into view only when it is off screen; otherwise start at the newest.
      const r = cur.getBoundingClientRect(), b = list.getBoundingClientRect();
      const left = r.right > b.right ? list.scrollLeft + r.left - b.left - (b.width - r.width) / 2 : 0;
      list.scrollTo({ left, behavior: 'instant' });
    }
    sync();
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
