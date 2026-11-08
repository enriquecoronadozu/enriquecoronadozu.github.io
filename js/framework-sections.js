/* Optional framework modules in the original site's visual language. */
window.FrameworkSections = (() => {
  const esc = value => String(value ?? '').replace(/[&<>"']/g, character => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[character]));
  const link = value => /^(https?:|mailto:|[^:/?#]+[/.]|\.{1,2}\/|#)/i.test(String(value)) && !String(value).startsWith('//') ? esc(value) : '#';
  const wrap = (id, title, body) => `<section id="${id}" class="max-w-site mx-auto px-5 pb-16 md:pb-24"><h2 class="display font-semibold text-2xl md:text-3xl mb-8">${esc(title)}</h2>${body}</section>`;
  const glass = 'rounded-3xl bg-white/40 backdrop-blur-[2px] border border-white/40 shadow-sm p-7';

  function dimensions(p, theme) {
    if (!p.dimensions?.length) return '';
    const cards = p.dimensions.map((dimension, index) => {
      const questions = dimension.questions?.length ? `<details class="mt-6 border-t border-line pt-4"><summary class="font-medium cursor-pointer">Questions for reflection</summary><ul class="list-disc pl-5 mt-4 space-y-3 text-body">${dimension.questions.map(question => `<li>${esc(question)}</li>`).join('')}</ul></details>` : '';
      return `<article class="${glass}"><p class="meta ${theme.eyebrow} mb-5">0${index + 1}</p><h3 class="display font-semibold text-xl mb-4">${esc(dimension.title)}</h3><p class="text-body leading-relaxed">${esc(dimension.text)}</p>${questions}</article>`;
    }).join('');
    const columns = p.dimensions.length === 4 ? 'grid md:grid-cols-2 gap-6' : 'grid md:grid-cols-2 lg:grid-cols-3 gap-6';
    return wrap('dimensions', p.dimensionsTitle || 'Framework dimensions', `<div class="${columns}">${cards}</div>`);
  }

  function figure(p) {
    if (!p.heroImage) return '';
    return wrap('framework-diagram', p.figureTitle || 'The framework at a glance', `<figure class="${glass}"><a href="${link(p.heroImage)}" aria-label="Open full-size framework figure"><img src="${link(p.heroImage)}" alt="${esc(p.heroImageAlt || p.title)}" loading="lazy" class="w-full max-h-[600px] object-contain rounded-2xl"></a>${p.heroCaption ? `<figcaption class="text-sm text-body mt-4">${esc(p.heroCaption)}</figcaption>` : ''}</figure>`);
  }

  function applications(p) {
    if (!p.applications?.length) return '';
    return wrap('applications', 'Illustrative applications', `<div class="grid md:grid-cols-2 lg:grid-cols-3 gap-6">${p.applications.map(item => `<article class="${glass}"><h3 class="display font-semibold text-xl mb-4">${esc(item.title)}</h3><p class="text-body leading-relaxed">${esc(item.text)}</p></article>`).join('')}</div>`);
  }

  function pipeline(p, theme) {
    if (!p.pipeline?.length) return '';
    return wrap('architecture', 'System architecture', `<ol class="grid md:grid-cols-2 lg:grid-cols-4 gap-5">${p.pipeline.map((step, index) => `<li class="${glass}"><p class="meta ${theme.eyebrow} mb-4">0${index + 1}</p><h3 class="display font-semibold text-xl mb-4">${esc(step.title)}</h3><p class="text-body leading-relaxed">${esc(step.text)}</p></li>`).join('')}</ol>`);
  }

  function metrics(p) {
    if (!p.metrics?.length) return '';
    return wrap('metrics', 'At a glance', `<div class="grid md:grid-cols-3 gap-5">${p.metrics.map(metric => `<div class="${glass}"><p class="display font-semibold text-4xl mb-3">${esc(metric.value)}</p><p class="text-body">${esc(metric.label)}</p></div>`).join('')}</div>`);
  }

  function demos(p) {
    if (!p.demos?.length) return '';
    const cards = p.demos.map(demo => {
      const visual = demo.type === 'video' ? `<video controls playsinline preload="none"${demo.poster ? ` poster="${link(demo.poster)}"` : ''} class="w-full rounded-2xl"><source src="${link(demo.src)}" type="video/mp4"><a href="${link(demo.src)}">Download video</a></video>` : `<img src="${link(demo.src)}" alt="${esc(demo.alt || '')}" loading="lazy" class="w-full rounded-2xl">`;
      return `<figure class="${glass}">${visual}<figcaption class="text-body text-sm mt-4">${esc(demo.caption || '')}</figcaption></figure>`;
    }).join('');
    return wrap('demonstrations', 'Demonstrations', `<div class="grid md:grid-cols-2 gap-6">${cards}</div>`);
  }

  function results(p) {
    if (!p.results) return '';
    const result = p.results;
    const table = result.columns?.length ? `<div class="overflow-x-auto mt-7"><table class="w-full text-left"><caption class="text-body text-sm mb-4">${esc(result.caption || 'Evaluation results')}</caption><thead><tr>${result.columns.map(column => `<th scope="col" class="py-3 px-4 meta text-faint">${esc(column)}</th>`).join('')}</tr></thead><tbody>${(result.rows || []).map(row => `<tr class="border-t border-line">${row.map(value => `<td class="px-4 py-3 text-body">${esc(value)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>` : '';
    return wrap('results', result.title || 'Results & evaluation', `<div class="${glass}"><p class="text-body text-lg leading-relaxed">${esc(result.text || '')}</p>${table}${result.note ? `<p class="text-sm text-body border-t border-line mt-6 pt-5">${esc(result.note)}</p>` : ''}</div>`);
  }

  function resources(p) {
    if (!p.resources?.length) return '';
    return wrap('resources', 'Resources', `<div class="grid md:grid-cols-2 gap-5">${p.resources.map(resource => `<a href="${link(resource.href)}" class="${glass} hover:bg-white/70 transition-colors"><span class="font-semibold text-blue">${esc(resource.label)} ↗</span>${resource.description ? `<p class="text-body text-sm mt-2">${esc(resource.description)}</p>` : ''}</a>`).join('')}</div>`);
  }

  function citation(p) {
    if (!p.citation) return '';
    return wrap('citation', 'Citation', `<div class="${glass}"><button type="button" data-copy-citation class="bg-blue hover:bg-blue-deep text-white px-5 py-3 rounded-full text-sm font-medium">Copy citation</button><span role="status" aria-live="polite" class="ml-4 text-sm text-body"></span><pre class="mt-6 whitespace-pre-wrap break-words text-sm leading-relaxed">${esc(p.citation)}</pre></div>`);
  }

  document.addEventListener('click', async event => {
    const button = event.target.closest('[data-copy-citation]');
    if (!button) return;
    const section = button.closest('section');
    const status = section.querySelector('[role="status"]');
    try {
      await navigator.clipboard.writeText(section.querySelector('pre').textContent);
      status.textContent = 'Citation copied.';
    } catch {
      status.textContent = 'Select the citation text below to copy it.';
    }
  });
  return {dimensions, figure, applications, pipeline, metrics, demos, results, resources, citation};
})();
