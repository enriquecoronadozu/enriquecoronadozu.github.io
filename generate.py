#!/usr/bin/env python3
"""Maintain the original visual design using shared templates and JSON content.

python generate.py                   Build the site
python generate.py --check           Validate without writing; fail if stale
python generate.py --new KIND SLUG   Create a draft item
"""
import argparse
from datetime import datetime
from html import escape
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
SKIP = {'index.json', 'featured.json'}
LAYOUTS = {'conceptual', 'technical', 'system', 'project'}
OUTCOME_GROUPS = (
    ('social-robots', 'Robots for Social Good and Well-being'),
    ('theoretical-frameworks', 'Responsible and Inclusive Design and Innovation Frameworks'),
    ('robotics-software', 'Robotics Software'),
    ('internship-results', 'Results from Internships'),
)
OUTCOME_LAYOUT_GROUP = {'system': 'social-robots', 'conceptual': 'theoretical-frameworks', 'technical': 'robotics-software', 'project': 'internship-results'}


def outcome_group(item):
    # Category can differ from the detail-page layout, e.g. an internship robot.
    return item.get('category', OUTCOME_LAYOUT_GROUP.get(item.get('layout', 'technical'), 'robotics-software'))


def read_json(path):
    try:
        return json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError) as exc:
        raise ValueError(f'{path.relative_to(ROOT)}: {exc}') from exc


def e(value):
    return escape(str(value or ''), quote=True)


def js(value):
    # Preserve all authored HTML inside data strings without closing a script.
    return json.dumps(value, ensure_ascii=False, indent=2).replace('<', r'\u003c').replace('>', r'\u003e').replace('&', r'\u0026')


def parse_date(value):
    for fmt in ('%B %d, %Y', '%b %d, %Y', '%Y-%m-%d'):
        try:
            return datetime.strptime(str(value).strip(), fmt)
        except ValueError:
            pass
    raise ValueError(f'Invalid news date: {value!r}')


def replace_tokens(source, values):
    def replace(match):
        key = match.group(1)
        if key not in values:
            raise ValueError(f'Unresolved template field: {key}')
        return str(values[key])
    return re.sub(r'__(\w+)__', replace, source)


def source(name):
    path = (ROOT / 'templates' / name).resolve()
    if not path.is_relative_to(ROOT / 'templates'):
        raise ValueError(f'Template outside templates/: {name}')
    return path.read_text(encoding='utf-8')


def shared(config, root, active):
    desktop, mobile = [], []
    for item in config['navigation']:
        href, label = e(root + item['href']), e(item['label'])
        current = ' aria-current="page"' if item['href'] == active else ''
        desktop_class = 'text-blue' if current else 'hover:text-blue transition-colors'
        mobile_class = 'text-blue' if current else 'hover:text-ink'
        if item['href'] == 'interships.html':
            mobile_class = 'text-blue font-semibold'
            mobile_label = label + ' →'
        else:
            mobile_label = label
        desktop.append(f'<a href="{href}" class="{desktop_class}"{current}>{label}</a>')
        mobile.append(f'<a href="{href}" class="{mobile_class}"{current}>{mobile_label}</a>')
    values = dict(ROOT=root, NAME=e(config['name']), AFFILIATION=e(config['affiliation']), FOOTER=e(config['footer']), NAV_DESKTOP='\n'.join(desktop), NAV_MOBILE='\n'.join(mobile))
    return dict(HEADER=replace_tokens(source('header.html'), values), FOOTER_HTML=replace_tokens(source('footer.html'), values), ROOT=root)


def render(config, name, root='', active='', **values):
    out = replace_tokens(source(name), {**shared(config, root, active), **values})
    marker = f'<!-- Generated from templates/{name}; edit source, then run python generate.py. -->'
    return out.replace('</head>', marker + '\n</head>', 1)


def validate_image(value, folder):
    if not value or urlsplit(value).scheme or value.startswith('/'):
        return
    target = (ROOT / folder / value).resolve()
    if not target.is_relative_to(ROOT) or not target.is_file():
        raise ValueError(f'Missing image or media file: {folder}/{value}')


def validate_media(item, folder):
    if isinstance(item, dict):
        for key, value in item.items():
            if key in {'image', 'img', 'heroImage', 'cardImage', 'logo', 'poster'} and isinstance(value, str):
                validate_image(value, folder)
            elif key == 'src' and isinstance(value, str):
                validate_image(value, folder)
            elif key != 'homeCard':
                validate_media(value, folder)
    elif isinstance(item, list):
        for value in item:
            validate_media(value, folder)


def load_collection(folder):
    items = []
    for path in sorted((ROOT / folder).glob('*.json')):
        if path.name in SKIP:
            continue
        data = read_json(path)
        if data.get('draft'):
            continue
        if not data.get('title'):
            raise ValueError(f'{folder}/{path.name}: title is required')
        if folder == 'news':
            parse_date(data.get('date'))
        if folder == 'outcomes' and data.get('layout', 'technical') not in LAYOUTS:
            raise ValueError(f'{path.name}: layout must be conceptual, technical, system or project')
        if folder == 'outcomes' and outcome_group(data) not in {group[0] for group in OUTCOME_GROUPS}:
            raise ValueError(f'{path.name}: unknown outcome category {outcome_group(data)!r}')
        if folder == 'outcomes':
            keywords = data.get('cardKeywords')
            if not isinstance(keywords, list) or len(keywords) != 2 or not all(isinstance(keyword, str) and keyword.strip() for keyword in keywords):
                raise ValueError(f'{path.name}: cardKeywords must contain exactly two non-empty topic labels')
        validate_media(data, folder)
        if data.get('homeCard'):
            validate_media(data['homeCard'], '')
        items.append({**data, 'slug': path.stem})
    if folder == 'news':
        items.sort(key=lambda item: parse_date(item['date']), reverse=True)
    return items


def build(config, collections):
    outputs = {}
    publications = read_json(ROOT / 'publications.json')
    funding_document = read_json(ROOT / 'fundings.json')
    if not isinstance(publications, list):
        raise ValueError('publications.json must contain a list')
    if not isinstance(funding_document, dict) or not isinstance(funding_document.get('fundings'), list):
        raise ValueError('fundings.json must contain a fundings list')
    fundings = [item for item in funding_document['fundings'] if item.get('visible', True)]
    validate_media(fundings, '')
    about = read_json(ROOT / 'about.json')
    validate_media(about, '')
    manifest = [{"id": p['slug'], **{key: p.get(key, '') for key in ('date', 'category', 'byline', 'title')}, 'img': p.get('img', '').removeprefix('../')} for p in collections['news']]
    home = config['homepage']
    research = {p['slug']: p for p in collections['research']}
    for slug in [*home['research'], *home.get('continuingResearch', [])]:
        if slug not in research:
            raise ValueError(f'Homepage references unknown or draft research: {slug}')
    for card in home['outcomeCategories']:
        if card['category'] not in {group[0] for group in OUTCOME_GROUPS}:
            raise ValueError(f'Homepage references unknown outcome category: {card["category"]}')
    def research_cards(slugs):
        cards = []
        for slug in slugs:
            p = research[slug]
            card = p.get('homeCard', dict(title=p['title'], meta=p.get('eyebrow', ''), description=p.get('subtitle', ''), img=p.get('heroImage', '').removeprefix('../'), tags=[]))
            cards.append({'id': slug, **card, 'href': f'research/{slug}.html'})
        return cards
    sections, ids = [], set()
    for settings in home['sections']:
        if settings.get('enabled', True) is False:
            continue
        if settings['id'] in ids:
            raise ValueError(f'Duplicate homepage section: {settings["id"]}')
        ids.add(settings['id'])
        sections.append(source(settings['template']))
    outcome_cards = [{**card, 'href': f'outcomes/index.html#{card["category"]}'} for card in home['outcomeCategories']]
    hero = home['hero']
    profile_links = []
    profile_icons = {'scholar': 'school', 'orcid': 'badge', 'twitter': 'forum', 'linkedin': 'work'}
    for key, social in about['team']['enrique']['socials'].items():
        content = f'<span class="material-symbols-rounded" aria-hidden="true">{profile_icons.get(key, "open_in_new")}</span><span>{e(social["label"])}</span>'
        classes = 'inline-flex items-center gap-2.5 rounded-full border border-white/40 px-4 py-3 text-sm font-medium'
        if social.get('url'):
            profile_links.append(f'<a href="{e(social["url"])}" target="_blank" rel="noopener noreferrer" class="{classes} hover:bg-white/10 transition-colors">{content}</a>')
        else:
            profile_links.append(f'<span aria-disabled="true" class="{classes} opacity-60">{content}</span>')
    homepage_footer = replace_tokens(source('home/footer.html'), dict(NAME=e(config['name']), ROLE=e(hero['role']),
        AFFILIATION=e(hero['affiliation']), FOOTER=e(config['footer']), PROFILE_LINKS='\n'.join(profile_links)))
    outputs['index.html'] = render(config, 'home.html',
        FOOTER_HTML=homepage_footer,
        HERO_NAME=e(config['name']), HERO_ROLE=e(hero['role']), HERO_AFFILIATION=e(hero['affiliation']),
        HERO_STATEMENT=e(hero['statement']), HERO_DESCRIPTION=e(hero['description']),
        RESEARCH_CARDS=js(research_cards(home['research'])),
        CONTINUING_RESEARCH_CARDS=js(research_cards(home.get('continuingResearch', []))),
        OUTCOME_CATEGORIES=js(outcome_cards),
        NEWS_DATA=js(manifest), HOME_SECTIONS='\n'.join(sections))
    outputs['about.html'] = render(config, 'about.html', active='about.html', TEAM_DATA=js(about['team']), JOURNEY_DATA=js(about['journey']), COLLABORATORS_DATA=js(about['collaborators']))
    # Every biography rendering target must survive shared component changes.
    for ident in re.findall(r"getElementById\('([^']+)'\)", outputs['about.html']):
        if f'id="{ident}"' not in outputs['about.html']:
            raise ValueError(f'About page is missing its rendering target: {ident}')
    outputs['publications.html'] = render(config, 'publications.html', active='publications.html', PUBLICATIONS_DATA=js(publications))
    outputs['fundings.html'] = render(config, 'fundings.html', active='fundings.html', FUNDINGS_DATA=js(fundings))
    for name in ('interships', 'join'):
        outputs[f'{name}.html'] = render(config, f'{name}.html', active=f'{name}.html')
    outputs['news.html'] = render(config, 'news-index.html', active='news.html', NEWS_DATA=js(manifest))
    titles = {
        'research': ('Research Topics', 'Explore the research areas and active projects of the lab.'),
        'outcomes': ('Outcomes', 'Explore my recent results from collaborations, internships, and personal projects.')
    }
    for folder, items in collections.items():
        active = 'news.html' if folder == 'news' else f'{folder}/index.html'
        for item in items:
            name = f'{folder}.html'
            if folder == 'outcomes':
                name = {'conceptual': 'conceptual-framework.html', 'technical': 'technical-framework.html', 'system': 'hardware-prototype.html', 'project': 'project-outcome.html'}.get(item.get('layout'), 'outcome.html')
            out = render(config, name, root='../', active=active, PAGE_DATA=js(item))
            out = re.sub(r'<title>.*?</title>', lambda m: f'<title>{e(item["title"])} — {e(config["name"])}</title>', out, count=1)
            outputs[f'{folder}/{item["slug"]}.html'] = out
        if folder in titles:
            title, intro = titles[folder]
            cards = {}
            for item in items:
                metadata = ' · '.join(item['cardKeywords']) if folder == 'outcomes' else f'{item.get("type", "Project")} · {item.get("eyebrow", "")}'
                cards[item['slug']] = source('card.html').format(
                    slug=e(item['slug']), img=e(item.get('cardImage') or item.get('heroImage', '')),
                    image_background=' bg-[#061f22]' if item.get('figureTransparent') else '',
                    accent_cls={'plum': 'text-plum-via', 'teal': 'text-teal'}.get(item.get('accent'), 'text-blue'),
                    metadata=e(metadata), title=e(item['title']), subtitle=e(item.get('subtitle', '')))
            if folder == 'outcomes':
                groups = []
                for ident, label in OUTCOME_GROUPS:
                    members = sorted((item for item in items if outcome_group(item) == ident and item.get('showInDirectory', True)), key=lambda item: item['title'].casefold())
                    empty_text = 'Internship projects and research results will be added here.' if ident == 'internship-results' else 'New outcomes in this category will be added here.'
                    content = '<div class="grid md:grid-cols-2 lg:grid-cols-3 gap-6">' + ''.join(cards[item['slug']] for item in members) + '</div>' if members else f'<div class="rounded-3xl border border-dashed border-line bg-white/20 backdrop-blur-[2px] p-8 md:p-10"><p class="text-lg font-medium text-ink mb-2">More to come</p><p class="text-body leading-relaxed">{e(empty_text)}</p></div>'
                    groups.append(replace_tokens(source('outcome-group.html'), dict(ID=e(ident), TITLE=e(label), CONTENT=content)))
                outputs[f'{folder}/index.html'] = render(config, 'outcomes-index.html', root='../', active=active, TITLE=e(title), INTRO=e(intro), GROUPS=''.join(groups))
            else:
                outputs[f'{folder}/index.html'] = render(config, 'listing.html', root='../', active=active, TITLE=e(title), INTRO=e(intro), CARDS=''.join(cards.values()))
    outputs['news/index.json'] = json.dumps(manifest, ensure_ascii=False, indent=2) + '\n'
    return outputs


def scaffold(kind, slug):
    if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', slug):
        raise ValueError('Use a lowercase slug with letters, numbers and hyphens')
    folder = {'news': 'news', 'research': 'research'}.get(kind, 'outcomes')
    path = ROOT / folder / f'{slug}.json'
    if path.exists() or path.with_suffix('.html').exists():
        raise ValueError(f'Refusing to overwrite {folder}/{slug}')
    item = dict(draft=True, title='New research title')
    if kind == 'news':
        item.update(date=datetime.now().strftime('%Y-%m-%d'), category='News', byline='', summary='Write a short introduction.', body=['Write the story here.'], img='../img/projects/interaction2.jpg')
    else:
        item.update(type='Research', accent='blue', eyebrow='Research area', subtitle='Explain the contribution in one sentence.', intro='Explain the problem and approach.', heroImage='../img/projects/interaction2.jpg', sections=[], resources=[])
        if kind != 'research':
            item.update(layout=kind, category=OUTCOME_LAYOUT_GROUP[kind], cardKeywords=['Topic one', 'Topic two'], collaborators=[])
        if kind == 'conceptual':
            item.update(
                hero=dict(title='Explain the purpose of the theory.', description='Introduce its perspective in plain language.', navTitle='New framework', mapLabel='Core idea'),
                impact=dict(title='The question you open.', emphasis='Why it matters.', text='Explain the conceptual contribution.'),
                challenges=[dict(title='The challenge', text='Explain the situation the theory addresses.')],
                contributions=[dict(title='The theoretical contribution', text='Explain the new perspective or structure.')],
                applications=[dict(title='Put the theory to work', text='Explain a practical use without claiming unverified results.')],
                projects=[],
            )
            item['dimensions'] = [dict(title='First dimension', text='Explain the concept.', questions=['What should a designer consider?'])]
        if kind == 'technical':
            item.update(
                hero=dict(title='Explain what people can do with this framework.', description='Introduce the approach in plain language.'),
                impact=dict(title='The change you enable.', emphasis='Why that change matters.', text='Explain the potential impact.'),
                challenges=[dict(title='The technical problem', text='Describe the technical barrier.'), dict(title='The human problem', text='Describe who is affected and how.'), dict(title='The opportunity', text='Explain what the framework enables.')],
                advantages=[dict(title='First advantage', text='Explain the benefit and its basis.')],
                applications=[dict(title='Possible application', text='Describe a possible use, distinguishing it from demonstrated deployments.', example='Give a concrete example.')],
            )
            item['pipeline'] = [dict(title='Input', text='Describe the input.'), dict(title='Processing', text='Describe the method.'), dict(title='Output', text='Describe the output.')]
        if kind == 'system':
            item.update(
                type='Hardware prototype', eyebrow='Hardware & Social Robotics',
                hero=dict(title='Explain who the prototype is for and what it enables.', description='Introduce the robot and its purpose in plain language.', primaryLabel='Explore the prototype'),
                prototypeStatus='Research prototype',
                impact=dict(title='The need you address.', emphasis='The experience you want to create.', text='Explain the human purpose of the prototype.'),
                challenges=[dict(title='The human need', text='Describe the people and setting.'), dict(title='The design challenge', text='Explain the practical barriers.')],
                interactions=[dict(title='An interaction', text='Describe a supported interaction or label it as a design goal.')],
                hardware=[dict(title='A hardware role', component='Component name', text='Explain what the component does; add verified specifications only.')],
                development=[dict(title='Understand', text='Describe the participatory or technical design process.'), dict(title='Prototype', text='Describe how the physical design is explored.')],
                gallery=[],
            )
        if kind == 'project':
            for unused in ('sections', 'resources', 'collaborators'):
                item.pop(unused, None)
            item.update(
                type='Internship research project', eyebrow='Research Project',
                intro='Write a concise abstract: problem, approach, contribution, and main finding.',
                heroImage='../img/outcomes/your-project-architecture.svg', heroImageAlt='Describe the architecture.',
                video=dict(src='', poster='', caption='Project demonstration'), authors=[],
                novelty=[dict(title='The contribution', text='Explain what this project introduces.')],
                approach=[dict(title='Input', text='Describe the input.'), dict(title='Process', text='Explain the method.'), dict(title='Output', text='Describe what the system does.')],
                highlights=['Add a relevant highlight'],
                results=dict(text='Summarize documented results.', findings=[], note='State study size and material limitations.'),
                citation='@misc{project,\n  title = {Project title},\n  author = {Project authors}\n}',
            )
    path.write_text(json.dumps(item, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'Created {folder}/{slug}.json as a draft. Edit it, set draft to false, then run python generate.py.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--new', nargs=2, metavar=('KIND', 'SLUG'))
    args = parser.parse_args()
    if args.new:
        if args.check or args.new[0] not in {'news', 'research', *LAYOUTS}:
            raise ValueError('Use --new news|research|conceptual|technical|system|project SLUG without --check')
        scaffold(*args.new)
        return 0
    config = read_json(ROOT / 'site.json')
    collections = {folder: load_collection(folder) for folder in ('news', 'research', 'outcomes')}
    outputs = build(config, collections)
    changed = [path for path, content in outputs.items() if not (ROOT / path).exists() or (ROOT / path).read_text(encoding='utf-8') != content]
    removals = []
    for folder in collections:
        for target in (ROOT / folder).glob('*.html'):
            relative = target.relative_to(ROOT).as_posix()
            if relative not in outputs and '<!-- Generated from templates/' in target.read_text(encoding='utf-8'):
                removals.append(target)
    if not args.check:
        # Build and validate everything before updating any generated file.
        for path in changed:
            (ROOT / path).write_text(outputs[path], encoding='utf-8', newline='\n')
        for path in removals:
            path.unlink()
    for path in changed:
        print(f'{"STALE" if args.check else "Updated"} {path}')
    for path in removals:
        print(f'{"STALE" if args.check else "Removed"} {path.relative_to(ROOT)}')
    print(f'{sum(map(len, collections.values()))} published items; {len(changed) + len(removals)} {"stale" if args.check else "updated"} files.')
    return int(args.check and bool(changed or removals))


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (ValueError, KeyError, TypeError, OSError) as exc:
        print(f'Content error: {exc}', file=sys.stderr)
        sys.exit(2)
