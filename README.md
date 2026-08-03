# enriquecoronadozu.github.io

Personal webpage of Enrique Coronado. Static site (GitHub Pages) styled with
Tailwind (CDN). Content for **news**, **research topics**, and **outcomes**
lives in JSON files; `generate.py` turns them into HTML pages.

## How content works

Each content folder holds one JSON file per item plus a template:

| Folder      | Holds                              | Template                          | Listing page          |
|-------------|------------------------------------|-----------------------------------|-----------------------|
| `news/`     | News items                         | `news/news-template.html`         | — (index.html #news)  |
| `research/` | Research **topics** (broad areas)  | `research/research-template.html` | `research/index.html` |
| `outcomes/` | **Outcomes**: frameworks, robots, systems | `outcomes/outcome-template.html` | `outcomes/index.html` |

Naming map (folder ↔ what the visitor sees):

- `research/` → the **"Research Topics"** section of index.html, nav item
  **Research** (e.g. Embodied Agentic AI, People-Centric AI & Robotics, Industry 5.0)
- `outcomes/` → the **"Outcomes"** carousel on index.html, nav item
  **Outcomes** (e.g. NEP+, NAIS, Axobotl)
- `publications.html` (root, not a folder) → nav item **Publications**

`generate.py` copies the template to `<name>.html` for every `<name>.json` it
finds. The page then **fetches its own JSON at runtime** (the HTML file and the
JSON file must share the same name). Redesign a template + re-run the script =
all pages restyled at once.

The listing pages (`research/index.html`, `outcomes/index.html`) are fully
generated — **never edit them by hand**. They use the same glass-effect cards
as the projects grid on index.html.

Master copies of the templates are mirrored in `templates/` — if you edit a
template, keep both copies in sync.

## Generating the static HTML

```bash
python3 generate.py            # generate/refresh everything
python3 generate.py --check    # dry run: report what would change
```

Preview locally (fetch does NOT work from file://):

```bash
python3 -m http.server         # then open http://localhost:8000
```

## Adding a NEWS item

1. Copy an existing JSON, e.g. `news/paper-digital-twins-feb-13-2024.json`,
   to `news/my-article-<date>.json` and edit it. Fields:
   `id`, `date`, `category` ("Paper" | "Award"), `title`, `summary`, `img`,
   `subtitle1..3` / `description1..3`, `highlight`, `url`.
   Image paths are relative to `news/`, so use `../img/...`.
   Include a short `byline` (venue / context line shown on the card).
2. Run `python3 generate.py` → creates `news/my-article-<date>.html` **and**
   rebuilds `news/index.json`, the manifest the home page reads.
3. **That's it.** The home-page News section loads `news/index.json`
   (single source of truth) and orders items automatically by their `date`
   field — no `SITE_NEWS` array to edit, and the date shown on the card is
   derived from the JSON so the two can never diverge. The `id` is taken
   from the file name, so a new item just needs a valid `date`.

   Categories map to filter buttons on the home page: `Paper` → Publications,
   `Award` → Awards, `Milestone` → Milestones (add more categories freely;
   they show under "All" even without a dedicated button).

## Adding a RESEARCH TOPIC (folder `research/`)

Broad research areas, shown in the "Research Topics" section of the home page.

1. Copy an existing JSON, e.g. `research/agentic-physical-ai.json`, to
   `research/my-topic.json` and edit it. Fields:
   `type`, `accent` ("plum" | "blue" | "teal"), `eyebrow`, `title`,
   `subtitle`, `heroImage`, `intro`, and optional `stats`, `vision`,
   `activities` (flat card list **or** grouped sections with subsections)
   and `publications` (see the template header comment for exact shapes).
   Image paths are relative to `research/`, so use `../img/...`.
2. Run `python3 generate.py` → creates `research/my-topic.html` and
   rebuilds `research/index.html` (the "all topics" listing) automatically.
3. **Show it on the home page:** add an entry to the `SITE_PROJECTS` array in
   `index.html` (Research Topics grid). Only topics listed there appear on the
   home page; all topics always appear on `research/index.html`.

## Adding an OUTCOME (folder `outcomes/`)

Outcome pages are lighter than topic pages — they explain one concrete
framework, robot, or system for a general audience (e.g. NEP+, NAIS, Axobotl).

1. Copy an existing JSON, e.g. `outcomes/nep-plus.json`, to
   `outcomes/my-outcome.json` and edit it. Fields:
   `type`, `accent` ("plum" | "blue" | "teal"), `eyebrow`, `title`,
   `subtitle`, `intro`, `why` (`{text}` — the "Why it matters" callout),
   `highlights` (chips), `sections` (`[{title, text, image?}]`, **max 2
   images render**), and `collaborators`
   (`[{name, role, period, affiliation}]` — the collaborators table).
   `heroImage` is used only for the home-page card and the listing, not on
   the page itself. Optional card-only fields: `teaser` and `cardImage`.
   Image paths are relative to `outcomes/`: `../img/...`.
2. Run `python3 generate.py` → creates `outcomes/my-outcome.html` and rebuilds
   `outcomes/index.html` (the "all outcomes" listing) automatically.
3. **Show it in the home-page Outcomes carousel:** add the slug to
   `outcomes/featured.json`:

   ```json
   { "featured": ["nep-plus", "nice", "axobotl"] }
   ```

   Order in this list = order in the carousel (most relevant first,
   3–5 recommended). `index.html` fetches this file at runtime, so no
   regeneration and no HTML editing is needed. Outcomes not listed here are
   still reachable from `outcomes/index.html` ("More on Research" button).

   `featured.json` is data, not a page — `generate.py` skips it.

## Selecting what appears on index.html — summary

| Section          | Controlled by                          | Needs regenerate? |
|------------------|----------------------------------------|-------------------|
| News             | `news/index.json` (generated)          | yes               |
| Outcomes         | `outcomes/featured.json`               | no                |
| Research Topics  | `SITE_PROJECTS` array in `index.html`  | no                |
| Listing pages    | all JSON files in the folder           | yes (`generate.py`) |

## Fundings page

`fundings.html` renders entirely from **`fundings.json`** (site root) — edit
that file to add, remove, or reorder fundings; no HTML editing and no
generator run needed. Each entry: `title`, `program`, `period`,
`status` ("active" | "completed" — shown as a badge on the image),
`description`, `objective` (highlighted callout), `image` (your explanatory
figure in `img/`), `universities`, `agencies`, optional `amount`/`href`, and
optional `results` — the Top Results list (`{ type, text, href }`, e.g.
Prize / Article / Workshop; empty `href` shows the result without a link).
Display order = order in the file. Preview needs a local server (fetch).

## Heart animation (home page background)

The breathing heart on index.html is configured by **`heart-config.json`**
(site root). Design it visually with **`animation.html`** — open it in a
browser, tune the sliders (inner density, edge nodes, outliers, link reach,
edge scatter, jitter, breath amplitude, animation mode), then press
**💾 Save design**: it downloads a new `heart-config.json`. Move that file to
the site root (replacing the old one) and index.html picks it up on the next
load. If the file is missing, index.html falls back to built-in defaults.

The guided-breathing phase durations (inhale/hold/exhale/rest) are saved in
the JSON too and can be hand-edited there.

## Design notes

- Design tokens (colors, fonts, `max-w-site`) are defined in the
  `tailwind.config` block of `index.html` and duplicated in every template
  and standalone page — keep them in sync when changing the palette.
- Fonts: Inter (sans) + IBM Plex Mono (`.meta` labels).
- Background: shared gradient `#F4F6FB → #EAEFF8 → #F1F4FA`
  (index.html draws it on the animated heart canvas instead).
- Standalone pages (`about.html`, `interships.html`, `join.html`, ...) follow
  the same shell: nav bar, gradient, footer, mobile-menu script.
