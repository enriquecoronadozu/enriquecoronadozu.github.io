/* Student content stays concise; its presentation uses the shared outcome components. */
window.StudentProject = (() => {
  const {esc,url,heading,section,cards} = OutcomeUI;
  function render(p, root) {
    const media = p.video || {}, result = p.results || {};
    const navigation = [['abstract','Abstract'],['novelty','Novelty'],['approach','Approach'],['results','Results'],['citation','BibTeX']];
    const table = result.columns?.length ? `<div class="table-scroll"><table><caption>${esc(result.caption || 'Reported results')}</caption><thead><tr>${result.columns.map(c => `<th scope="col">${esc(c)}</th>`).join('')}</tr></thead><tbody>${(result.rows || []).map(row => `<tr>${row.map(value => `<td>${esc(value)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>` : '';
    let html = OutcomeUI.navigation(p.title,navigation) + '<main>';
    html += OutcomeUI.hero({title:p.title,eyebrow:p.eyebrow,subtitle:p.hero?.title || p.subtitle,description:p.subtitle,authors:p.authors,media,pendingVideo:!media.src,actions:[{label:'Read the abstract',href:'#abstract',primary:true},{label:'Results',href:'#results'},{label:'BibTeX',href:'#citation'}]});
    html += `<section class="impact" id="abstract"><div class="wrap"><h2>Abstract</h2><p class="impact-intro">${esc(p.intro)}</p>${p.highlights?.length ? `<ul class="chips" aria-label="Project highlights">${p.highlights.map(item => `<li>${esc(item)}</li>`).join('')}</ul>` : ''}</div></section>`;
    html += section('novelty',heading('01 / Contribution','Novelty') + cards(p.novelty || []));
    html += section('approach',heading('02 / Method','Approach') + cards(p.approach || []));
    html += section('architecture',heading('03 / System','System architecture') + `<figure class="framework-figure architecture-figure"><img src="${url(p.heroImage)}" alt="${esc(p.heroImageAlt)}" width="1200" height="360" loading="lazy"></figure>`);
    html += section('results',heading('04 / Findings','Results') + `<p>${esc(result.text)}</p>${result.findings?.length ? cards(result.findings,false) : ''}${table}${result.note ? `<p class="study-note">${esc(result.note)}</p>` : ''}`);
    html += section('citation',heading('05 / Reference','BibTeX') + `<div class="citation-box"><button type="button" class="button" data-copy-citation>Copy BibTeX</button><span class="copy-status" role="status" aria-live="polite"></span><pre>${esc(p.citation)}</pre></div>`);
    html += '</main>' + OutcomeUI.footer(p.title,'Internship research project') + OutcomeUI.returnLink();
    root.innerHTML=html;
    OutcomeUI.enhance(root);
  }
  return {render};
})();
