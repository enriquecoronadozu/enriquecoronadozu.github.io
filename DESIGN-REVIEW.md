# Preserve the original design; improve organization

The user's preferred design is the original site: the video hero, soft background
gradient, rounded glass cards, blue/teal/plum palette, Inter and IBM Plex Mono,
original navigation, outcome carousel, and existing page compositions.

The earlier replacement design has been removed. The current work improves
maintainability while retaining the existing information. The homepage, biography,
and listings retain their established presentation; dedicated framework designs
reflect the author's subsequent requests described below.

## What is preserved

- All six biography paragraphs, their original inline emphasis, profile photo,
  four expertise chips, and three professional profile links.
- All six institutional journey entries and nine collaborator logos.
- Original homepage hero, video, news section, outcome carousel, research card
  descriptions/tags, internship invitation, and section order.
- Existing news stories, research topic text/figures, outcome descriptions,
  collaborator tables, publication records, funding, and opportunity pages.
- Existing public article and collection URLs and image files.

## What is reorganized

| Concern | Canonical source |
| --- | --- |
| Navigation, affiliation, footer, homepage selection/order | `site.json` |
| Biography and associated people/institutions/images | `about.json` |
| Theme colors/fonts | `js/theme.js` |
| Shared original styles | `assets/site.css` |
| Shared menu/footer markup | `templates/header.html`, `templates/footer.html` |
| Shared menu behavior | `js/navigation.js` |
| Page and section layouts | `templates/`, including `templates/home/` |
| Research content | Existing `news/`, `research/`, and `outcomes/` JSON files |
| Homepage card-specific research text | `homeCard` inside each topic JSON |
| Shared theoretical/technical modules | `js/outcome-framework.js` |
| Framework palette, rounded glass cards, and responsive layout | `assets/framework.css` |

The generator assembles these sources, validates content and featured references,
rebuilds collection listings/news manifests, and reports stale output with
`--check`. Draft scaffolds support adding news, research, frameworks, and robots.

## About-page regression and correction

The previous shared-footer replacement removed `id="footer-text"`. The existing
biography renderer attempted to update that element before inserting biography
paragraphs, expertise, profiles, institutional entries, and collaborator images.
The missing element threw an error and prevented those later sections rendering.

The shared footer now retains that target and its original appearance. The build
checks every biography rendering target. A regression test executes the actual
About-page scripts and verifies every configured paragraph, image, institution,
expertise item, and profile link appears in the rendered output. Browser checks
also confirm the full About page renders.

## Dedicated framework pages

The two requested types share a presentation system. Theoretical pages support
contributions, a figure, dimensions, reflection prompts, applications, linked
projects, resources, and citation. Technical pages support architecture stages,
media, measured results, resources, and citation. All retain existing narrative
sections, figures, and collaborator information.

The reference roles remain useful: [Making Sense of Public Space](https://robotsinpublic.org/making-space-framework/)
illustrates explaining conceptual dimensions, while [AIRoA-0](https://a-0.airoa.io/)
illustrates technical methods and evidence. The original Stanford HAI-inspired
presentation is retained on the other pages.

## Content questions for a separate editorial pass

The existing citation milestone title says 300 while its summary/highlight say
100, and some filename dates differ from their date fields. Some collaborator
metadata still contains `EDIT ME`. Those factual values have been preserved for
the author to review. They are not removed or silently rewritten during generation.

Changes remain local to the existing GitHub Pages repository. See `README.md`
for the updated editing guide.

## Direct local-file preview correction

News, Publications, Funding, the homepage outcome carousel, and detail pages
previously fetched their content JSON in the browser. Direct `file://` previews
can block those requests, leaving the content empty even though the records exist.
The generator now embeds the corresponding data in every generated page. The
original renderers, layouts, filters, publication search, and carousel are retained.
Authoring still happens in the canonical JSON files followed by a generator run.

The no-network regression executes the actual generated scripts with data requests
forbidden, checks all publication/funding/news records and featured outcome cards,
exercises filters/search, and renders every generated detail page. Browser visual
checks use an HTTP preview because the in-app browser does not permit file URLs.

## Dedicated technical outcome presentation

At the author's request, NEP+ and NAIS now use a dedicated layout based on
[AIRoA A-0](https://a-0.airoa.io/): navy `#071430`, blue `#1e50a2`, cyan
`#9fd3ec`, large Manrope titles, outlined resource links, and a half-width video
that fades into the text and page background. This is isolated to technical
outcomes; the homepage, biography, and listings retain their existing
presentation. Theoretical outcomes use the matching teal variant, and hardware
prototypes use the black variant described below.

The reading order is impact and problems, advantages, possible applications,
system pipeline, original narrative and figures, research resources, people,
and citation. Existing narrative text and images remain available. Unknown
collaborator dates stay in the data but their `EDIT ME` placeholders are hidden
from the public page. No benchmark numbers were introduced.

The existing local robotics clip is temporarily used on both pages and visibly
labeled as illustrative. Replace each JSON file's `heroMedia` when actual
framework videos are ready. Background playback is muted, can be paused, and
does not start automatically for visitors requesting reduced motion.

## Theoretical presentation and shared glass cards

Responsible Agentic Robotics, Innovator 5.0, and Participatory Design in HRI now
use the same layout family with deep teal `#061f22`, green-teal `#136a61`, and
mint `#afe4c9`. Their hero concept maps are generated from the dimension data.
Original diagrams, captions, narrative text, and citations remain available.
The content emphasizes theoretical contributions and practical reflection;
no empirical findings or effectiveness measures have been added.

Linked project cards describe the relationship between each theory and related
work. The data model supports documented applications and resulting projects
through an explicit `relationship` field. Current connections are labeled as
related work, without asserting an undocumented derivation or validation.

Both theoretical and technical pages share 26px rounded, translucent panels,
subtle borders, and background blur, echoing the homepage and biography cards.
Theme tokens and layout live in `assets/framework.css`; shared modules live in
`js/outcome-framework.js`. New conceptual drafts include the theory-focused fields
so future frameworks can be added without copying page layouts.

## Hardware and social robot prototypes

Axobotl now uses `templates/hardware-prototype.html` for `layout: "system"`.
This matches the framework layout family with a Material-style black `#121212`
background, charcoal surfaces, silver accents, and the same rounded glass cards.
The hero features the existing smartphone-face photograph. The existing generic
robot graphic remains in the design story, labeled as an illustration.

The prototype presentation separates human purpose, interaction design, hardware
roles, development activities, and a photo/video gallery. Components and design
copy are based on the existing Axobotl content. No prices, performance measures,
hardware versions, efficacy claims, or public releases have been invented.
All original narrative text, section images, and collaborators remain visible.
New system drafts include the relevant fields, and the shared editing guide
documents future photographs, specifications, and demonstration videos.

## White internship project outcomes

TeleSign and MRTwin use `layout: "project"` and
`templates/project-outcome.html`. The white `#fbfcfd` theme retains the shared
large titles, rounded glass cards, and floating return link. The student version
is deliberately compact: one video, abstract, novelty and approach points,
highlights, one system-architecture image, results, and BibTeX.

The summaries are based on the supplied manuscripts. TeleSign's summary
distinguishes gesture-classifier checks from its small teleoperation pilot.
MRTwin's summary reports task-dependent limitations and the pilot's SUS scores,
and its BibTeX identifies a research manuscript without an invented venue or year.

Each architecture image is an original, simplified vector illustration drawn for
the webpage, with editable source in `tools/draw_project_architectures.py`. No
paper figure or cropped paper image is used. A blank `video.src` shows the pending
video space; adding it later enables exactly one player. The full reference PDFs
remain outside the public site. Both outcomes appear under Results from Internships.

## Unified outcome presentation and simpler directory

All eight detail pages now share `js/outcome-ui.js` for the hero, video controls,
card component, navigation, footer, and floating return link. Hero dimensions,
video fades, card geometry, and typography use the same CSS rules. Palette tokens
provide blue, teal, black, or white. Content remains specific to each outcome;
student pages retain one video and one original architecture image with their
shorter abstract, novelty, approach, highlights, results, and BibTeX structure.

The Outcomes directory follows the simpler Research listing style, without
category navigation pills, counts, or explanatory text for each category. Its
subtitle is “Explore my recent results from collaborations, internships, and
personal projects.” Categories are Robots for Social Good and Well-being;
Responsible and Inclusive Design and Innovation Frameworks; Robotics Software;
and Results from Internships. Internal category IDs remain stable.
