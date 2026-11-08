/* Shared framework and hardware-prototype modules; content is embedded at build time. */
window.OutcomeFramework = (() => {
  const {esc,url,label,heading,section,button,cards} = OutcomeUI;

  function theoryMap(p) {
    const nodes = (p.dimensions || []).map((d, i, dimensions) => {
      const angle = i / dimensions.length * Math.PI * 2 - Math.PI / 2;
      return {title:d.shortTitle || d.title, x:50 + Math.cos(angle) * 35, y:50 + Math.sin(angle) * 35};
    });
    return `<div class="theory-map" aria-hidden="true"><svg viewBox="0 0 100 100"><circle cx="50" cy="50" r="35"/><circle cx="50" cy="50" r="24"/>${nodes.map(n => `<path d="M50 50L${n.x} ${n.y}"/>`).join('')}</svg><div class="map-center">${esc(p.hero?.mapLabel || 'People & purpose')}</div>${nodes.map(n => `<span class="map-node" style="left:${n.x}%;top:${n.y}%">${esc(n.title)}</span>`).join('')}</div>`;
  }

  function dimensions(p) {
    if (!p.dimensions?.length) return '';
    const figure = p.heroImage ? `<figure class="framework-figure${p.figureTransparent ? ' transparent-figure' : ''}"><a href="${url(p.heroImage)}" aria-label="Open full-size framework figure"><img src="${url(p.heroImage)}" alt="${esc(p.heroImageAlt || p.title)}" loading="lazy"></a>${p.heroCaption ? `<figcaption>${esc(p.heroCaption)}</figcaption>` : ''}</figure>` : '';
    return section('theory', heading('02 / The core ideas', p.dimensionsTitle || 'The framework at a glance.', p.theoryIntro || '') +
      (figure ? `<h3 class="figure-title">${esc(p.figureTitle || 'The conceptual model')}</h3>${figure}` : '') +
      `<div class="dimension-grid${p.dimensions.length === 4 ? ' two-columns' : ''}">${p.dimensions.map((d, i) => `<article class="theory-card">${label('0' + (i + 1))}<h3>${esc(d.title)}</h3><p>${esc(d.text)}</p>${d.questions?.length ? `<details><summary>Questions for reflection</summary><ul>${d.questions.map(q => `<li>${esc(q)}</li>`).join('')}</ul></details>` : ''}</article>`).join('')}</div>`);
  }

  function methodology(p) {
    const m = p.methodology;
    if (!m?.steps?.length) return '';
    return section('methodology', heading('Methodology / The research process', m.title || 'The methodology', m.intro || '') +
      (m.image ? `<figure class="framework-figure methodology-figure"><a href="${url(m.image)}" aria-label="Open full-size methodology diagram"><img src="${url(m.image)}" alt="${esc(m.imageAlt || m.title)}" loading="lazy"></a><figcaption>${esc(m.imageCaption || '')} <a href="${url(m.image)}">Open full-size diagram ↗</a></figcaption></figure>` : '') +
      `<ol class="pipeline">${m.steps.map(step => `<li><h3>${esc(step.title)}</h3><p>${esc(step.text)}</p></li>`).join('')}</ol>` +
      (m.foundations?.length ? `<div class="methodology-foundations"><p class="figure-title">${esc(m.foundationsTitle || 'The foundations')}</p><div class="dimension-grid${m.foundations.length === 2 ? ' two-columns' : ''}">${m.foundations.map(f => `<article class="theory-card"><h3>${esc(f.title)}</h3><p>${esc(f.text)}</p></article>`).join('')}</div></div>` : '') +
      (m.note ? `<aside class="why"><h3>${esc(m.noteTitle || 'Reflection across the process')}</h3><p>${esc(m.note)}</p></aside>` : ''));
  }

  function projects(p) {
    if (!p.projects?.length) return '';
    return section('projects', heading('Connections / Projects', p.projectsTitle || 'Projects & research connections.', p.projectsIntro || '') +
      `<div class="project-grid">${p.projects.map(project => `<a class="linked-project" href="${url(project.href)}">${project.image ? `<div class="project-image"><img src="${url(project.image)}" alt="${esc(project.imageAlt || project.title)}" loading="lazy"></div>` : ''}<div class="project-copy">${label(project.relationship || 'Related research')}<h3>${esc(project.title)} <span aria-hidden="true">↗</span></h3><p>${esc(project.text)}</p>${project.connection ? `<span class="project-connection">${esc(project.connection)}</span>` : ''}</div></a>`).join('')}</div>`);
  }

  function hardwareSections(p) {
    let html = '';
    if (p.interactions?.length) html += section('interaction', heading('01 / Interaction design', p.interactionsTitle || 'How people meet the robot.', p.interactionsIntro || '') + cards(p.interactions, true));
    if (p.hardware?.length) html += section('hardware', heading('02 / The build', p.hardwareTitle || 'Inside the prototype.', p.hardwareIntro || '') +
      `<div class="hardware-grid">${p.hardware.map((part, i) => `<article class="hardware-card">${label('Component / 0' + (i + 1))}<h3>${esc(part.title)}</h3>${part.component ? `<span class="component-name">${esc(part.component)}</span>` : ''}<p>${esc(part.text)}</p>${part.specs?.length ? `<dl>${part.specs.map(s => `<div><dt>${esc(s.label)}</dt><dd>${esc(s.value)}</dd></div>`).join('')}</dl>` : ''}</article>`).join('')}</div>`);
    if (p.development?.length) html += section('development', heading('03 / The making', p.developmentTitle || 'From people to prototypes.', p.developmentIntro || '') + `<ol class="pipeline">${p.development.map(step => `<li><h3>${esc(step.title)}</h3><p>${esc(step.text)}</p></li>`).join('')}</ol>`);
    if (p.gallery?.length) html += section('gallery', heading('Prototype / Gallery', p.galleryTitle || 'A closer look at the prototype.', p.galleryIntro || '') +
      `<div class="prototype-gallery${p.gallery.length === 1 ? ' single' : ''}">${p.gallery.map(item => `<figure>${item.type === 'video' ? `<video controls playsinline preload="none"${item.poster ? ` poster="${url(item.poster)}"` : ''}><source src="${url(item.src)}" type="video/mp4"></video>` : `<a href="${url(item.src)}" aria-label="${esc('Open image: ' + (item.alt || p.title))}"><img src="${url(item.src)}" alt="${esc(item.alt || p.title)}" loading="lazy"></a>`}${item.caption ? `<figcaption>${esc(item.caption)}</figcaption>` : ''}</figure>`).join('')}</div>`);
    return html;
  }

  function render(p, root) {
    const theoretical = p.layout === 'conceptual';
    const hardware = p.layout === 'system';
    const hero = p.hero || {}, media = p.heroMedia || {}, impact = p.impact || {};
    const displayTitle = hero.displayTitle || p.title;
    const resources = p.resources || [];
    const showResources = resources.length && p.showResources !== false;
    const paper = hardware ? null : resources.find(r => /paper|report|article/i.test(r.label)) || resources[0];
    const navigation = [['overview','Overview'], ...(theoretical && p.dimensions?.length ? [['theory','Theory']] : []), ...(theoretical && p.methodology?.steps?.length ? [['methodology','Methodology']] : []), ...(hardware && p.interactions?.length ? [['interaction','Interaction']] : []), ...(hardware && p.hardware?.length ? [['hardware','Hardware']] : []), ...(hardware && p.development?.length ? [['development','Process']] : []), ...(hardware && p.gallery?.length ? [['gallery','Gallery']] : []), ...(p.advantages?.length ? [['advantages','Advantages']] : []), ...(p.applications?.length ? [['applications','Applications']] : []), ...(p.pipeline?.length ? [['architecture','System']] : []), ...(p.projects?.length ? [['projects','Projects']] : []), ...(!hardware && showResources ? [['resources','Resources']] : [])];
    const visual = theoretical ? theoryMap(p) : p.heroImage ? `<img src="${url(p.heroImage)}" alt="${esc(p.heroImageAlt || p.title)}" fetchpriority="high">` : '';
    const navAction = paper ? {label:'Read the paper',href:paper.href} : hardware && p.hardware?.length ? {label:'Explore the build',href:'#hardware'} : null;
    const actions = [{label:hero.primaryLabel || (hardware ? 'Explore the prototype' : 'Explore the framework'),href:theoretical && p.dimensions?.length ? '#theory' : '#overview',primary:true}];
    if (paper) actions.push({label:paper.label,href:paper.href});
    if (hardware) {
      if (p.hardware?.length) actions.push({label:'See the hardware',href:'#hardware'});
      if (p.gallery?.length) actions.push({label:'View prototype',href:'#gallery'});
    } else if (theoretical && p.projects?.length) actions.push({label:'Explore projects',href:'#projects'});
    else resources.filter(r => r !== paper).slice(0,2).forEach(r => actions.push({label:r.label,href:r.href}));
    let html = OutcomeUI.navigation(hero.navTitle || p.title,navigation,navAction) + '<main>';
    html += OutcomeUI.hero({title:displayTitle,eyebrow:p.eyebrow,subtitle:hero.title || p.subtitle,description:hero.description || p.teaser || p.intro,actions,media,visual,stamp:hardware ? p.prototypeStatus : ''});
    html += `<section class="impact" id="overview"><div class="wrap"><h2>${esc(impact.title || p.title)}${impact.emphasis ? `<span>${esc(impact.emphasis)}</span>` : ''}</h2><p class="impact-intro">${esc(impact.text || p.intro)}</p>${p.challenges?.length ? `<div class="impact-facts">${p.challenges.map(c => `<article><h3>${esc(c.title)}</h3><p>${esc(c.text)}</p></article>`).join('')}</div>` : ''}</div></section>`;
    if (p.advantages?.length) html += section('advantages', heading('01 / The advantages', p.advantagesTitle || ('What changes with ' + p.title + '?'), p.advantagesIntro || '') + cards(p.advantages));
    if (theoretical && p.contributions?.length) html += section('contributions', heading('01 / The contribution', p.contributionsTitle || 'What does the theory bring?', p.contributionsIntro || '') + cards(p.contributions));
    if (theoretical) html += dimensions(p) + methodology(p);
    if (hardware) html += hardwareSections(p);
    if (p.applications?.length) html += section('applications', heading(theoretical ? '03 / Put the ideas to work' : '02 / The possibilities', p.applicationsTitle || (theoretical ? 'From principles to decisions.' : 'What could you build?'), p.applicationsIntro || (theoretical ? 'Ways to use the framework to frame questions, guide design, and structure reflection.' : 'Illustrative uses of the framework. Each deployment depends on its hardware, environment, and configuration.')) + cards(p.applications, true));
    html += projects(p);
    if (p.pipeline?.length) html += section('architecture', heading('03 / How it works', p.architectureTitle || 'From input to interaction.', p.architectureIntro || '') + `<ol class="pipeline">${p.pipeline.map(s => `<li><h3>${esc(s.title)}</h3><p>${esc(s.text)}</p></li>`).join('')}</ol>`);
    if (p.highlights?.length) html += `<div class="wrap"><ul class="chips">${p.highlights.map(h => `<li>${esc(h)}</li>`).join('')}</ul></div>`;
    html += section('framework', heading('04 / A closer look', p.detailsTitle || (hardware ? 'The design story.' : 'Inside the framework.')) + `${p.subtitle ? `<p class="framework-lead">${esc(p.subtitle)}</p>` : ''}<p>${esc(p.intro)}</p>${p.why?.text ? `<aside class="why"><h3>Why this matters</h3><p>${esc(p.why.text)}</p></aside>` : ''}` + (p.sections || []).map((s, i) => `<article class="narrative${s.image ? '' : ' no-image'}"><div>${label('In focus / 0' + (i + 1))}<h3>${esc(s.title)}</h3>${s.image ? `<p>${esc(s.text)}</p>` : ''}</div>${s.image ? `<figure class="figure${/nep7\.png/.test(s.image) ? ' logo' : ''}"><a href="${url(s.image)}" aria-label="${esc('Open figure: ' + s.title)}"><img src="${url(s.image)}" alt="${esc(s.imageAlt || s.title)}" loading="lazy"></a>${s.imageCaption ? `<figcaption>${esc(s.imageCaption)}</figcaption>` : ''}</figure>` : `<p>${esc(s.text)}</p>`}</article>`).join(''));
    if (p.demos?.length) html += section('demonstrations', heading('Demonstrations',hardware ? 'See the prototype in action.' : 'See the framework in action.') + `<div class="demo-grid">${p.demos.map(d => `<figure>${d.type === 'video' ? `<video controls playsinline preload="none"${d.poster ? ` poster="${url(d.poster)}"` : ''}><source src="${url(d.src)}" type="video/mp4"></video>` : `<img src="${url(d.src)}" alt="${esc(d.alt || '')}" loading="lazy">`}<figcaption>${esc(d.caption)}</figcaption></figure>`).join('')}</div>`);
    if (p.results || p.metrics?.length) {
      const r = p.results || {};
      html += section('evidence', heading('Research / Evidence', r.title || 'Evaluation & evidence.') + `<div class="evidence"><p>${esc(r.text)}</p>${r.columns?.length ? `<div class="table-scroll"><table><caption>${esc(r.caption || 'Evaluation results')}</caption><thead><tr>${r.columns.map(c => `<th scope="col">${esc(c)}</th>`).join('')}</tr></thead><tbody>${(r.rows || []).map(row => `<tr>${row.map(c => `<td>${esc(c)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>` : ''}${p.metrics?.length ? `<div class="metric-grid">${p.metrics.map(m => `<div><strong>${esc(m.value)}</strong><p>${esc(m.label)}</p></div>`).join('')}</div>` : ''}${r.note ? `<p class="note">${esc(r.note)}</p>` : ''}</div>`);
    }
    if (showResources) html += section('resources', heading('05 / Explore further', 'Start here. Go deeper.') + `<div class="resource-grid">${resources.map(r => `<a class="resource" href="${url(r.href)}"><strong>${esc(r.label)} <span aria-hidden="true">↗</span></strong><p>${esc(r.description)}</p></a>`).join('')}</div>`);
    if (p.collaborators?.length) html += section('people', heading('People / Collaboration', 'The people behind ' + p.title + '.') + `<div class="people">${p.collaborators.map(c => `<article class="person"><h3>${esc(c.name)}</h3><p>${esc(c.role)}</p><p>${esc(c.affiliation)}</p>${c.period && !/EDIT ME/i.test(c.period) ? `<small>${esc(c.period)}</small>` : ''}</article>`).join('')}</div>`);
    if (p.citation) html += section('citation', heading('Reference / Cite this work', 'Build on this research.') + `<div class="citation-box"><button class="button" type="button" data-copy-citation>Copy BibTeX</button><span class="copy-status" role="status" aria-live="polite"></span><pre>${esc(p.citation)}</pre></div>`);
    html += '</main>' + OutcomeUI.footer(p.title,hardware ? 'Hardware & social robot prototype' : (theoretical ? 'Theoretical' : 'Technical') + ' research framework') + OutcomeUI.returnLink();
    root.innerHTML = html;
    OutcomeUI.enhance(root);
  }

  return {render};
})();
