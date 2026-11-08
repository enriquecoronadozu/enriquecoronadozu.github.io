# Enrique Coronado — original design, organized sources

The homepage, biography, and listings retain their established presentation.
Framework outcomes use a shared research landing-page design: navy and blue for
technical work, teal and green for theoretical work, and Material-style black
for hardware and social robot prototypes. Internship project outcomes use a white
variant with the same layout family. All use rounded translucent cards.
Content updates use JSON rather than repeated layout edits.

## Build, preview, and verify

```sh
python generate.py
python -m http.server 8000 --bind 127.0.0.1
```

Open `http://127.0.0.1:8000`, or open the generated HTML files directly from this
repository. The generator includes the content in each page, so News,
Publications, Funding, Outcomes, and research details do not need browser JSON
requests. Keep the accompanying image, CSS, and JavaScript folders with the HTML.

```sh
python generate.py --check
python -m unittest discover -s tests -v
```

The generator validates content before changing output. `--check` writes nothing
and fails when a page or manifest needs rebuilding. Commit the JSON, templates,
shared assets, and generated HTML through the existing GitHub Pages process.

## Where to edit

| What you want to change | Source |
| --- | --- |
| Name, affiliation, navigation, default footer | `site.json` |
| Homepage section order and visibility | `site.json` → `homepage.sections` |
| Main themes, continuing research, and outcome category cards | `site.json` → `homepage.research` / `homepage.continuingResearch` / `homepage.outcomeCategories` |
| Homepage role, affiliation, and research identity | `site.json` → `homepage.hero` |
| Biography, expertise, profile links, institutional journey, collaborator logos | `about.json` |
| News articles | `news/<slug>.json` |
| Research directions | `research/<slug>.json` |
| Outcomes, conceptual frameworks, technical frameworks, robots | `outcomes/<slug>.json` |
| Publications and funding records | `publications.json`, `fundings.json` |
| Hide or restore a funding entry | Set its `visible` field to `false` or `true` in `fundings.json`, then regenerate |
| Original colors and fonts | `js/theme.js` |
| Shared original styles | `assets/site.css` |
| Shared menu and footer markup | `templates/header.html`, `templates/footer.html` |
| Homepage blue footer and Material profile icons | `templates/home/footer.html`; links in `about.json` → `team.enrique.socials` |
| Shared mobile menu behavior | `js/navigation.js` |
| Homepage video, hero layout, links | `templates/home.html` |
| Individual homepage sections | `templates/home/` |
| Biography layout | `templates/about.html` |
| Publication, funding, internship, application, news listing layouts | Matching files in `templates/` |
| Research and news article layouts | `templates/research.html`, `templates/news.html` |
| Outcome layouts | `templates/hardware-prototype.html`, `templates/conceptual-framework.html`, `templates/technical-framework.html`, `templates/project-outcome.html` |
| Shared framework modules | `js/outcome-framework.js` |
| Framework colors, glass cards, responsive layout | `assets/framework.css` |

Run `python generate.py` after changing content (including publications and
funding JSON), templates, or configuration. The generated pages contain a snapshot
of the content from that build.
Shared CSS/JS edits only need a browser reload. Root HTML and collection HTML are
generated outputs: edit their canonical templates instead. There is one canonical
copy of each template; the old mirrored template files are no longer needed.

The homepage footer uses the profile links from the biography. Add the Twitter/X
URL under `team.enrique.socials.twitter.url` in `about.json`, then regenerate.
An empty URL displays a non-interactive footer placeholder and is hidden on About.

## Add a news article

```sh
python generate.py --new news my-announcement
```

Edit `news/my-announcement.json`. Supply `title`, a valid `date` (preferably
`YYYY-MM-DD`), `category`, `summary`, and `img`. Optional fields include `byline`,
`body` (an array of paragraphs), `subtitle1..3`, `description1..3`, `highlight`,
`url`, and `links` (`[{label, href}]`). Existing text and inline formatting are
preserved by the original renderer.

Set `draft` to `false` and run the generator. The article enters the news archive
automatically, sorted by its date field. The homepage shows up to three news
cards below the research content, with the same category filters as the full news
page. Each filter shows its three newest matches from the full archive.
Existing filter categories
are `Paper`, `Award`, `Milestone`, `Position`, and `Members`; other categories
remain available under All.

## Add a research direction

```sh
python generate.py --new research my-research-direction
```

Use the existing JSON files as examples. Fields include `type`, `accent`
(`blue`, `plum`, `teal`), `eyebrow`, `title`, `subtitle`, `heroImage`, `intro`,
optional `stats`, `vision` (`{text, image}`), `activities`, and `publications`.
Activities support a flat list (`{title, text, image}`) or grouped sections
(`{section, intro, topics: [{title, text, image}]}`). Publications use
`{title, venue, date, href}`.

Every published direction enters `research/index.html`. To feature one on the
homepage, add its slug to `site.json` → `homepage.research` for a main theme, or
`homepage.continuingResearch` for a compact continuing-area link. The optional
`homeCard` object controls its homepage `title`, `meta`, `description`, `img`,
and `tags`. This preserves the existing card copy independently of the full page.
Without `homeCard`, the generator uses the main topic fields.

## Add framework outcomes and robot prototypes

```sh
python generate.py --new conceptual my-conceptual-framework
python generate.py --new technical my-technical-framework
python generate.py --new system my-robot
python generate.py --new project my-internship-project
```

These create drafts in `outcomes/`. Common fields are `type`, `accent`, `eyebrow`,
`title`, `subtitle`, `intro`, `heroImage`, `teaser`, `cardImage`, `why: {text}`,
`highlights` (text chips), `sections: [{title, text, image}]`, and
`collaborators: [{name, role, period, affiliation}]`. All supplied section images
are rendered; no image-count cap removes later figures.

Each published outcome needs `cardKeywords: ["Topic one", "Topic two"]` with
exactly two relevant topic labels. These appear between its directory card image
and title, replacing type labels such as research or internship project.

Use `layout: "conceptual"` for the teal/green theoretical presentation, with the
same layout family as the technical pages. All three existing conceptual outcomes
use this layout. Optional fields:

- A framework figure (`heroImage`, `heroImageAlt`, `heroCaption`).
- `figureTransparent: true` blends a transparent diagram with the page and
  gives its directory thumbnail a dark green background for legibility.
- `hero: {title, description, primaryLabel, displayTitle, navTitle, mapLabel}`.
  `displayTitle` and `navTitle` provide shorter titles for long framework names.
- `impact: {title, emphasis, text}` and `challenges: [{title, text}]`.
- `contributions: [{title, text}]` to explain the theoretical contribution.
- `dimensions: [{title, shortTitle, text, questions: ["A reflection question?"]}]`.
  These generate the hero concept map and detailed theory cards. `shortTitle`
  keeps map labels brief. Reflection questions expand within each card.
- `applications: [{title, text, example}]` for using the theory in decisions.
- `methodology: {title, intro, steps: [{title, text}], noteTitle, note}` adds a
  dedicated process explanation between the core domains and applications.
  Optional `image`, `imageAlt`, and `imageCaption` add a full-size linked diagram;
  `foundationsTitle` and `foundations: [{title, text}]` explain its supporting ideas.
- `showResources: false` hides the resources section and its navigation entry,
  while retaining article links in the hero and the BibTeX citation.
- `projects: [{title, href, image, relationship, text, connection}]` for linked
  project cards. Use `relationship` to identify a documented application,
  resulting project, or related research accurately. Current entries are labeled
  as related research; they do not assert that a theory was applied or validated.
- `contributionsTitle`, `contributionsIntro`, `dimensionsTitle`, `theoryIntro`,
  `figureTitle`, `applicationsIntro`, `projectsTitle`, and `projectsIntro`
  customize introductions without editing the template.

For example, add a documented project to a theory's `projects` list:

```json
{
  "title": "Project name",
  "href": "project-slug.html",
  "image": "../img/projects/project-image.jpg",
  "relationship": "Application of the framework",
  "text": "Describe what the project built and which principles it applied.",
  "connection": "Explain the connection and link to supporting work in the project."
}
```

Use `layout: "technical"` for the dedicated navy/blue research landing page,
inspired by the AIRoA A-0 reference. Its content is still embedded for local HTML
viewing. NEP+ and NAIS are working examples. Optional fields:

- `hero: {title, description, primaryLabel}` for the short human-readable pitch.
- `heroMedia: {src, poster, caption}` for the faded, half-width background video.
  Both current pages use `../test.mp4` as explicitly labeled temporary footage.
  Replace `src`, `poster`, and `caption` with your actual framework footage later.
  Muted playback has a pause control and respects reduced-motion preferences.
- `impact: {title, emphasis, text}` for the blue impact band below the title.
- `challenges: [{title, text}]` for technical, human, and opportunity statements.
- `advantages: [{title, text}]` and `applications: [{title, text, example}]`.
- `advantagesIntro`, `applicationsIntro`, `architectureTitle`, `architectureIntro`
  customize section introductions without changing the layout.
- `pipeline: [{title, text}]` for architecture stages.
- `metrics: [{value, label}]` for verified measurements.
- `demos: [{type: "video", src, poster, caption}]` or
  `{type: "image", src, alt, caption}` for demonstrations.
- `results: {title, text, caption, columns: ["Method", "Measure"], rows:
  [["Method name", "Measured result"]], note}` for evaluation and tables.

Use `layout: "system"` for hardware and social robot prototypes. Axobotl is the
working example. The template uses Material-style black `#121212`, charcoal
surfaces, silver accents, and the shared rounded glass cards. Create a draft with
`python generate.py --new system my-robot`. Optional fields:

- `hero: {title, description, primaryLabel, navTitle, displayTitle}`, `heroImage`,
  and `heroImageAlt` introduce the robot with a prominent project photograph.
- `prototypeStatus` identifies the stage, such as "Research prototype".
- `impact: {title, emphasis, text}` and `challenges: [{title, text}]` explain the
  human need, hardware constraints, and design opportunity.
- `interactions: [{title, text, example}]` describe how people engage with it.
- `hardware: [{title, component, text, specs: [{label, value}]}]` describe the
  components and their roles. Include specifications only when verified.
- `development: [{title, text}]` shows design and prototyping activities.
- `gallery: [{type: "image", src, alt, caption}]` or
  `{type: "video", src, poster, caption}` adds prototype photographs or clips.
- `hardwareTitle`, `hardwareIntro`, `interactionsTitle`, `interactionsIntro`,
  `developmentTitle`, `developmentIntro`, `galleryTitle`, and `galleryIntro`
  customize introductions. Existing `sections` and `collaborators` remain visible.
- Section images can include `imageAlt` and `imageCaption` to distinguish
  prototype photographs from illustrations.

Use `layout: "project"` for concise white student outcome pages, as used by
TeleSign and MRTwin. New project drafts enter Results from Internships by default.
The page contains one video, an abstract, a few novelty and approach points,
highlights, one original architecture image, results, and BibTeX.

- `intro` is the abstract; `authors` is a list of author names.
- `video: {src: "", poster: "", caption}` defines the single hero video. Leave
  `src` empty until the clip is ready; the page displays a labeled placeholder.
  Set it later to a local video path or URL, e.g. `../videos/telesign.mp4`.
  Every populated hero uses the same play/pause and full-screen controls, muted
  playback, reduced-motion behavior, and fading as the other outcome pages.
- `novelty` and `approach` each use `[{title, text}]`. Keep these brief.
- `highlights` is a short list of relevant technologies or study details.
- `heroImage` is the single static system-architecture SVG, with descriptive
  `heroImageAlt` text. It has no caption or image-opening links. Use `cardImage`
  for a separate directory thumbnail, such as a frame captured from the video.
  Architecture artwork uses a transparent canvas with module boxes and flow
  arrows. MRTwin also includes a feedback connection. There is no outer frame
  or decorative icon set.
  The TeleSign and MRTwin diagrams were created for these pages, rather than
  copied from the papers. Their editable drawing source is
  `tools/draw_project_architectures.py`; rerun it after diagram changes.
- `results: {text, findings: [{title, text}], note}` summarizes documented findings.
  Optional `columns`, `rows`, and `caption` add a compact table.
- `citation` supplies the BibTeX. MRTwin is cited as a research manuscript without
  inventing a publication venue, DOI, or year.
- `sourceNotes` records the manuscript basis. Full reference PDFs have not been
  added as public downloads.

All outcome types use the shared hero, video controls, cards, navigation, and
footer in `js/outcome-ui.js`, styled by `assets/framework.css`. The student
content renderer is `js/student-project.js`; the fuller content renderer is
`js/outcome-framework.js`. Only theme color tokens differ between types.

All outcomes can include `resources: [{label, href, description}]` and `citation`
(verified BibTeX). Optional modules disappear when their fields are absent. Existing
outcomes retain their narrative text, figures, and collaborator details. All four
layouts share `assets/framework.css` and `js/outcome-ui.js`. The full framework
and robot templates use `js/outcome-framework.js`; student pages use their
shorter content renderer. Theme
overrides are scoped to `body.theoretical`, `body.hardware`, and
`body.project-outcome`, so these changes do not affect other pages. Hardware resource links use their own labels
and do not imply that a prototype already has a paper or public source release.

After publishing the JSON, run the generator. It enters `outcomes/index.html`.
The Outcomes directory uses a simple heading-and-card layout like the Research
listing, with these categories: Robots for Social Good and Well-being (`system`),
Responsible and Inclusive Design and Innovation Frameworks (`conceptual`),
Robotics Software (`technical`), and Results from Internships (`project`).
The underlying category IDs below remain stable when display labels change.

Set `category` in an outcome JSON to explicitly choose its directory section:
`social-robots`, `theoretical-frameworks`, `robotics-software`, or
`internship-results`. Category and detail-page layout are independent. For an
internship software project, create a technical draft and set
`"category": "internship-results"`; its detail page keeps the technical layout
while its card appears in the internship section. Empty sections show a short
coming-soon message. Unknown category names fail validation rather than hiding
content. Directory layout lives in `templates/outcomes-index.html` and
`templates/outcome-group.html`.

Set `showInDirectory: false` on an outcome to hide its directory card while
keeping its detail page available at the same URL.

The homepage presents three category cards linking to the corresponding outcome
directory sections. These cards show only a title and description; edit them in
`site.json` → `homepage.outcomeCategories`. A single Results from Internships
button below the cards links to the internship section of the outcome directory.
See RAR and NEP+ for working framework examples.

## Reorder or add homepage sections

`site.json` → `homepage.sections` is an ordered list:

```json
[
  { "id": "news", "template": "home/news.html" },
  { "id": "outcomes", "template": "home/outcomes.html" },
  { "id": "research", "template": "home/research.html" },
  { "id": "internships", "template": "home/internships.html" }
]
```

Reorder entries to reorder sections; add `"enabled": false` to hide one.
For a new section, add a fragment under `templates/home/` and add its entry here.
The existing homepage content and order are retained by default. News and project
updates require only their data files, not section-template edits.

## Paths, drafts, and compatibility

- Collection image paths are relative to their folder, usually `../img/...`.
  About-page and `homeCard.img` paths are relative to the site root.
- Resource links are relative to the generated detail page, or use full URLs.
- Published filenames are permanent URL slugs; keep them stable.
- Set `draft` to `false` to publish an item. Drafting or deleting a previously
  generated item removes its HTML on the next build; remove it from featured
  selections too. Draft JSON is still publicly accessible in a public repository.
- `outcomes/featured.json` has been consolidated into `site.json`.
- About's `footer-text` target is preserved. The build and regression test verify
  the biography rendering targets so shared footer changes cannot silently hide
  biography text, images, journey entries, or collaborator logos again.
- A no-network regression test executes all generated content pages and checks
  publication search, collection filters, news, and homepage outcome cards without
  allowing data requests. Local HTML previews therefore retain their content.
- Older experimental pages, `content/`, `content.js`, and `projects-data.js` remain
  available for historical uses and are not generator inputs. Existing media and
  the heart-animation editor/configuration are retained.
