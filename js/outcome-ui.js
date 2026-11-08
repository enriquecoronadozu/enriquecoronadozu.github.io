/* One visual component system for every outcome palette and content type. */
window.OutcomeUI = (() => {
  const esc = value => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const url = value => /^(https?:|mailto:|[^:/?#]+[/.]|\.{1,2}\/|#)/i.test(String(value)) && !String(value).startsWith('//') ? esc(value) : '#';
  const label = value => `<span class="section-label">${esc(value)}</span>`;
  const heading = (number, title, text = '') => `<div class="section-heading"><div>${number ? label(number) : ''}<h2>${esc(title)}</h2></div>${text ? `<p>${esc(text)}</p>` : ''}</div>`;
  const section = (id, content) => `<section id="${id}" class="section"><div class="wrap">${content}</div></section>`;
  const button = (text, href, primary = false) => `<a class="button${primary ? ' primary' : ''}" href="${url(href)}">${esc(text)} <span aria-hidden="true">↗</span></a>`;
  const cards = (items, numbered = true) => `<div class="feature-grid">${items.map((item, i) => `<article class="outcome-card">${numbered ? `<span class="feature-number">0${i + 1}</span>` : ''}<h3>${esc(item.title)}</h3><p>${esc(item.text)}</p>${item.example ? `<span class="example">${esc(item.example)}</span>` : ''}</article>`).join('')}</div>`;

  function navigation(title, links, action) {
    return `<header class="project-nav"><div class="wrap nav-inner"><a class="brand" href="index.html" aria-label="All research outcomes">${esc(title)}</a><nav class="nav-links" id="project-links" aria-label="Project sections">${links.map(([id, text]) => `<a href="#${id}">${esc(text)}</a>`).join('')}</nav>${action ? `<a class="button nav-report" href="${url(action.href)}">${esc(action.label)} <span aria-hidden="true">↗</span></a>` : ''}<button type="button" class="menu-toggle" aria-expanded="false" aria-controls="project-links">Menu</button></div></header>`;
  }

  function hero({title, eyebrow, subtitle, description, authors, actions = [], media = {}, visual = '', pendingVideo = false, stamp = ''}) {
    const titleClass = title.length > 20 ? 'long-title' : title.length > 10 ? 'medium-title' : '';
    const video = media.src ? `<video data-hero-video muted loop playsinline preload="metadata"${media.poster ? ` poster="${url(media.poster)}"` : ''} aria-label="${esc(media.caption || 'Project video')}"><source src="${url(media.src)}" type="video/mp4"></video>` : '';
    const pending = pendingVideo ? `<div class="hero-video-empty"><svg viewBox="0 0 48 48" width="48" height="48" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><rect x="6" y="10" width="36" height="28" rx="7"/><path d="m20 17 11 7-11 7z"/></svg><strong>Demonstration video</strong><span>Coming soon</span></div>` : '';
    const controls = media.src ? `<div class="media-controls"><span class="media-label">${esc(media.caption || 'Project video')}</span><button class="video-toggle" type="button" data-video-toggle aria-label="Play video">Play video</button><button class="video-toggle" type="button" data-video-expand aria-label="View video full screen">Full screen ↗</button><span class="video-message" role="status">Video unavailable; showing preview.</span></div>` : pendingVideo || stamp ? `<div class="media-controls"><span class="media-label">${esc(stamp || 'Video coming soon')}</span></div>` : '';
    return `<section class="hero" aria-labelledby="project-title"><div class="hero-media">${video || pending || visual}</div><div class="wrap hero-inner"><div class="hero-copy"><p class="eyebrow">${esc(eyebrow)}</p><h1 id="project-title" class="${titleClass}">${esc(title).replace('+','<span class="title-accent">+</span>')}</h1><h2 class="hero-subtitle">${esc(subtitle)}</h2>${description ? `<p class="hero-description">${esc(description)}</p>` : ''}${authors?.length ? `<p class="hero-byline">${authors.map(esc).join(' · ')}</p>` : ''}<div class="hero-actions">${actions.map(a => button(a.label,a.href,a.primary)).join('')}</div></div></div>${controls}</section>`;
  }

  const footer = (title, kind) => `<footer class="project-footer"><div class="wrap footer-inner"><a class="brand" href="../index.html">Enrique Coronado</a><p>${esc(title)} · ${esc(kind)}</p><a href="index.html">All research outcomes ↗</a><a href="#project-title">Back to top ↑</a></div></footer>`;
  const returnLink = () => `<a class="outcomes-return" href="index.html" aria-label="Back to outcomes" title="Back to outcomes"><svg viewBox="0 0 24 24" width="23" height="23" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="m12 5-7 7 7 7M5 12h14"/></svg><span class="return-tooltip" aria-hidden="true">Back to outcomes</span></a>`;

  function enhance(root) {
    root.querySelectorAll('.menu-toggle').forEach(button => {
      const nav = root.querySelector('#project-links');
      const close = () => { button.setAttribute('aria-expanded','false'); nav.classList.remove('open'); };
      button.addEventListener('click', () => { const open = button.getAttribute('aria-expanded') !== 'true'; button.setAttribute('aria-expanded',String(open)); nav.classList.toggle('open',open); });
      nav.querySelectorAll('a').forEach(a => a.addEventListener('click',close));
      root.addEventListener('keydown',event => { if (event.key === 'Escape') { close(); button.focus(); } });
    });
    root.querySelectorAll('[data-copy-citation]').forEach(button => button.addEventListener('click',async () => {
      const box = button.closest('.citation-box'), status = box.querySelector('[role="status"]');
      try { await navigator.clipboard.writeText(box.querySelector('pre').textContent); status.textContent='Citation copied.'; }
      catch { status.textContent='Select the citation text below to copy it.'; }
    }));
    root.querySelectorAll('[data-hero-video]').forEach(video => {
      const toggle = root.querySelector('[data-video-toggle]'), expand = root.querySelector('[data-video-expand]');
      const sync = () => { toggle.textContent = video.paused ? 'Play video' : 'Pause video'; toggle.setAttribute('aria-label',video.paused ? 'Play video' : 'Pause video'); };
      const play = () => { video.muted = true; video.play().catch(sync); };
      toggle.addEventListener('click', () => { if (video.paused) play(); else video.pause(); });
      video.addEventListener('play',sync); video.addEventListener('pause',sync);
      video.addEventListener('error', () => { toggle.hidden=true; expand.hidden=true; root.querySelector('.video-message').classList.add('visible'); },true);
      if (video.requestFullscreen) {
        expand.addEventListener('click', () => video.requestFullscreen().catch(() => {}));
        video.addEventListener('fullscreenchange', () => { video.controls = document.fullscreenElement === video; });
      } else expand.hidden=true;
      const motion = window.matchMedia('(prefers-reduced-motion: reduce)');
      motion.addEventListener('change',event => { if (event.matches) video.pause(); });
      if (!motion.matches) play();
    });
  }
  return {esc,url,label,heading,section,button,cards,navigation,hero,footer,returnLink,enhance};
})();
