"""Integration checks for publishing and maintaining the static content."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from html import escape
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]


class Document(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.links = []
        self.h1s = 0

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get('id'):
            self.ids.append(attrs['id'])
        if tag == 'h1':
            self.h1s += 1
        for key in ('href', 'src', 'poster'):
            if attrs.get(key):
                self.links.append(attrs[key])


class SiteChecks(unittest.TestCase):
    def test_content_and_filters_work_without_network_requests(self):
        def run(page):
            result = subprocess.run(['node', 'tests/render_local.cjs', page], cwd=ROOT, capture_output=True, text=True, encoding='utf-8')
            self.assertEqual(result.returncode, 0, result.stderr)
            rendered = json.loads(result.stdout)
            self.assertEqual(rendered['requests'], [], page + ': content must not require fetch')
            self.assertEqual(rendered['errors'], [], page + ': rendering must not silently fail')
            return rendered

        publications = json.loads((ROOT / 'publications.json').read_text(encoding='utf-8'))
        result = run('publications.html')
        for publication in publications:
            self.assertIn(publication['title'], result['nodes']['pub-list']['innerHTML'])
        self.assertEqual(result['actions']['publicationSearch'].count('<article'), sum('nep+' in ' '.join([p['title'], p.get('venue', ''), p.get('publisher', ''), *p.get('author', [])]).lower() for p in publications))
        self.assertNotIn('From Large Language Models to Agentic AI', result['actions']['pub-filters'])

        funding = json.loads((ROOT / 'fundings.json').read_text(encoding='utf-8'))['fundings']
        result = run('fundings.html')
        for item in funding:
            if item.get('visible') is False:
                self.assertNotIn(item['title'], result['nodes']['fundings-list']['innerHTML'])
                self.assertNotIn(item['title'], (ROOT / 'fundings.html').read_text(encoding='utf-8'))
                continue
            for key in ('title', 'description', 'objective', 'image'):
                self.assertIn(item[key], result['nodes']['fundings-list']['innerHTML'])
        for item in funding:
            if item['status'] != 'completed':
                self.assertNotIn(item['title'], result['actions']['funding-filters'])

        news = json.loads((ROOT / 'news/index.json').read_text(encoding='utf-8'))
        result = run('news.html')
        for item in news:
            self.assertIn(item['title'], result['nodes']['news-grid']['innerHTML'])
        self.assertNotIn('Four new Interns', result['actions']['news-filters'])

        config = json.loads((ROOT / 'site.json').read_text(encoding='utf-8'))
        result = run('index.html')
        categories = result['nodes']['outcome-categories-container']['innerHTML']
        self.assertEqual(categories.count('<a href='), 3)
        for card in config['homepage']['outcomeCategories']:
            self.assertIn(card['title'], categories)
            self.assertIn(f'outcomes/index.html#{card["category"]}', categories)
        self.assertNotIn('<img', categories)
        self.assertNotIn('internship-outcomes-container', result['nodes'])
        self.assertIn('href="outcomes/index.html#internship-results"', (ROOT / 'index.html').read_text(encoding='utf-8'))
        self.assertNotIn('research-carousel', (ROOT / 'index.html').read_text(encoding='utf-8'))
        homepage = (ROOT / 'index.html').read_text(encoding='utf-8')
        self.assertIn(f'>{config["name"]}</h1>', homepage)
        for value in config['homepage']['hero'].values():
            self.assertIn(escape(value, quote=True), homepage)
        self.assertLess(homepage.index('<section id="research"'), homepage.index('<section id="outcomes"'))
        self.assertLess(homepage.index('<section id="outcomes"'), homepage.index('<section id="news"'))
        for title in ('Social Robotics & HRI', 'Physical AI & World Models', 'People-Centric AI & Robotics'):
            self.assertIn(title, result['nodes']['projects-container']['innerHTML'])
        for title in ('Teleoperation & Shared Autonomy', 'Industry 5.0'):
            self.assertIn(title, result['nodes']['continuing-projects-container']['innerHTML'])
            self.assertNotIn(title, result['nodes']['projects-container']['innerHTML'])
        highlights = result['nodes']['news-container']['innerHTML']
        self.assertEqual(highlights.count('<a href="news/'), 3)
        for item in news[:3]:
            self.assertIn(item['title'], highlights)
        for item in news[3:]:
            self.assertNotIn(f'news/{item["id"]}.html', highlights)
        awards = result['actions']['news-filters']
        self.assertLessEqual(awards.count('<a href="news/'), 3)
        recent_awards = [item for item in news if item['category'] == 'Award'][:3]
        for item in news:
            if item in recent_awards:
                self.assertIn(item['title'], awards)
            else:
                self.assertNotIn(item['title'], awards)
        self.assertIn('href="news.html"', homepage)
        self.assertNotIn('id="pagination-controls"', homepage)
        for folder in ('news', 'research', 'outcomes'):
            for page in (ROOT / folder).glob('*.html'):
                if page.name != 'index.html':
                    rendered = run(page.relative_to(ROOT).as_posix())
                    target = 'article-content' if folder == 'news' else 'app'
                    self.assertTrue(rendered['nodes'][target]['innerHTML'], str(page))
                    if folder == 'outcomes':
                        item = json.loads(page.with_suffix('.json').read_text(encoding='utf-8'))
                        if item.get('layout') in ('technical', 'conceptual', 'system', 'project'):
                            body = rendered['nodes'][target]['innerHTML']
                            for text in (item['subtitle'], item['intro'], item.get('why', {}).get('text', '')):
                                self.assertIn(escape(text, quote=True).replace('&#x27;', '&#39;'), body)
                            for block in item.get('sections', []):
                                for key in ('title', 'text', 'image', 'imageAlt', 'imageCaption'):
                                    if block.get(key):
                                        self.assertIn(escape(block[key], quote=True).replace('&#x27;', '&#39;'), body)
                            modules = {
                                'technical': ('overview', 'advantages', 'applications', 'architecture', 'resources'),
                                'conceptual': ('overview', 'contributions', 'theory', 'applications', 'projects', 'resources'),
                                'system': ('overview', 'interaction', 'hardware', 'development', 'gallery', 'framework', 'people'),
                                'project': ('abstract', 'novelty', 'approach', 'architecture', 'results', 'citation'),
                            }[item['layout']]
                            for module in modules:
                                if (module == 'projects' and not item.get('projects')) or (module == 'resources' and item.get('showResources') is False):
                                    self.assertNotIn('id="' + module + '"', body)
                                    self.assertNotIn('href="#' + module + '"', body)
                                    continue
                                self.assertIn('id="' + module + '"', body)
                            if item.get('methodology'):
                                self.assertLess(body.index('id="theory"'), body.index('id="methodology"'))
                                self.assertLess(body.index('id="methodology"'), body.index('id="applications"'))
                                for step in item['methodology']['steps']:
                                    self.assertIn(step['title'], body)
                                    self.assertIn(escape(step['text'], quote=True).replace('&#x27;', '&#39;'), body)
                                for field in ('image', 'imageAlt', 'imageCaption'):
                                    if item['methodology'].get(field):
                                        self.assertIn(escape(item['methodology'][field], quote=True).replace('&#x27;', '&#39;'), body)
                                for foundation in item['methodology'].get('foundations', []):
                                    self.assertIn(foundation['title'], body)
                                    self.assertIn(escape(foundation['text'], quote=True).replace('&#x27;', '&#39;'), body)
                            if item['layout'] == 'technical':
                                self.assertIn('Illustrative robotics footage', body)
                            elif item['layout'] == 'conceptual':
                                self.assertIn('class="theoretical"', page.read_text(encoding='utf-8'))
                                for value in (item['heroImage'], item['heroCaption'], item.get('figureTitle', '')):
                                    self.assertIn(escape(value, quote=True).replace('&#x27;', '&#39;'), body)
                                for dimension in item['dimensions']:
                                    for value in (dimension['title'], dimension['text'], *dimension.get('questions', [])):
                                        self.assertIn(escape(value, quote=True).replace('&#x27;', '&#39;'), body)
                                for project in item.get('projects', []):
                                    self.assertIn(project['href'], body)
                                    self.assertIn(project['relationship'], body)
                            elif item['layout'] == 'project':
                                self.assertIn('class="project-outcome student-project"', page.read_text(encoding='utf-8'))
                                if item.get('video', {}).get('src'):
                                    self.assertEqual(body.count('<video '), 1)
                                    self.assertIn(item['video']['src'], body)
                                    self.assertNotIn('Coming soon', body)
                                else:
                                    self.assertIn('Demonstration video', body)
                                    self.assertIn('Coming soon', body)
                                    self.assertNotIn('<video', body)
                                self.assertEqual(body.count('<img '),1,'Student pages must show one architecture image')
                                for finding in item['results']['findings']:
                                    for value in finding.values():
                                        self.assertIn(escape(value, quote=True).replace('&#x27;', '&#39;'), body)
                            else:
                                self.assertIn('class="hardware"', page.read_text(encoding='utf-8'))
                                self.assertNotIn('Read the paper', body)
                                for part in item['hardware']:
                                    for key in ('title', 'component', 'text'):
                                        self.assertIn(escape(part[key], quote=True).replace('&#x27;', '&#39;'), body)
                                for visual in item['gallery']:
                                    for key in ('src', 'alt', 'caption'):
                                        self.assertIn(escape(visual[key], quote=True).replace('&#x27;', '&#39;'), body)
                                for person in item['collaborators']:
                                    self.assertIn(escape(person['name']), body)
                                    self.assertIn(escape(person['role']), body)

    def test_all_generated_links_assets_and_anchors_resolve(self):
        paths = [ROOT / 'index.html', ROOT / 'news.html']
        paths += [p for folder in ('news', 'research', 'outcomes') for p in (ROOT / folder).glob('*.html')]
        documents = {}
        for path in paths:
            doc = Document()
            doc.feed(path.read_text(encoding='utf-8'))
            if path.parent.name == 'outcomes' and path.with_suffix('.json').is_file():
                item = json.loads(path.with_suffix('.json').read_text(encoding='utf-8'))
                if item.get('layout') in ('technical', 'conceptual', 'system', 'project'):
                    result = subprocess.run(['node', 'tests/render_local.cjs', path.relative_to(ROOT).as_posix()], cwd=ROOT, capture_output=True, text=True, encoding='utf-8', check=True)
                    doc.feed(json.loads(result.stdout)['nodes']['app']['innerHTML'])
            documents[path.resolve()] = doc
            # Detail pages retain the original browser-rendered article layout.
            self.assertLessEqual(doc.h1s, 1, str(path))
            self.assertEqual(len(doc.ids), len(set(doc.ids)), f'Duplicate id in {path}')
        for path, doc in documents.items():
            for value in doc.links:
                parsed = urlsplit(value)
                if parsed.scheme or value.startswith('//'):
                    continue
                target = (ROOT / unquote(parsed.path).lstrip('/')) if parsed.path.startswith('/') else (path.parent / unquote(parsed.path) if parsed.path else path)
                target = target.resolve()
                self.assertTrue(target.is_file(), f'{path.name}: missing {value}')
                if parsed.fragment and target in documents:
                    self.assertIn(unquote(parsed.fragment), documents[target].ids, f'{path.name}: missing anchor {value}')

    def test_real_build_is_current(self):
        result = subprocess.run([sys.executable, 'generate.py', '--check'], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_outcome_directory_groups_every_project_once(self):
        page = (ROOT / 'outcomes/index.html').read_text(encoding='utf-8')
        self.assertIn('Explore my recent results from collaborations, internships, and personal projects.', page)
        self.assertIn('Robots for Social Good and Well-being', page)
        self.assertIn('Responsible and Inclusive Design and Innovation Frameworks', page)
        expected = {
            'social-robots': ['axobotl'],
            'theoretical-frameworks': ['innovator-5', 'responsible-agentic-robotics', 'participatory-design-hri'],
            'robotics-software': ['nep-plus'],
            'internship-results': ['telesign', 'mrtwin'],
        }
        for ident, slugs in expected.items():
            section = page.split(f'<section id="{ident}"', 1)[1].split('</section>', 1)[0]
            for slug in slugs:
                self.assertIn(f'href="{slug}.html"', section)
                self.assertEqual(page.count(f'href="{slug}.html"'), 1)
            if not slugs:
                self.assertIn('Coming soon', section)
        self.assertNotIn('href="nice.html"', page)

    def test_project_video_can_be_added_from_one_field(self):
        runtime = r'''
          const fs = require('node:fs'), vm = require('node:vm');
          const context = vm.createContext({}); context.window = context;
          vm.runInContext(fs.readFileSync('js/outcome-ui.js','utf8'), context);
          vm.runInContext(fs.readFileSync('js/student-project.js','utf8'), context);
          const results = [];
          for (const slug of ['telesign','mrtwin']) {
            context.data = JSON.parse(fs.readFileSync('outcomes/' + slug + '.json','utf8'));
            context.data.video.src = '../test.mp4';
            context.root = {innerHTML:'',querySelectorAll:()=>[]};
            vm.runInContext('StudentProject.render(data,root)',context);
            results.push({videos:(context.root.innerHTML.match(/<video\b/g)||[]).length,
            controls:context.root.innerHTML.includes('data-video-toggle'),
              placeholder:context.root.innerHTML.includes('Coming soon')});
          }
          process.stdout.write(JSON.stringify(results));
        '''
        result = subprocess.run(['node','-e',runtime],cwd=ROOT,capture_output=True,text=True,encoding='utf-8')
        self.assertEqual(result.returncode,0,result.stderr)
        for rendered in json.loads(result.stdout):
            self.assertEqual(rendered,dict(videos=1,controls=True,placeholder=False))

    def test_content_lifecycle_and_validation(self):
        # Exercise a separate complete checkout fixture, never real content.
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory)
            for name in ('generate.py', 'site.json', 'about.json', 'publications.json', 'fundings.json'):
                shutil.copy2(ROOT / name, work / name)
            for folder in ('templates', 'news', 'research', 'outcomes', 'assets', 'js'):
                shutil.copytree(ROOT / folder, work / folder)
            (work / 'test.mp4').touch()
            # Content image validation needs real files, but not their bytes.
            for original in [*(ROOT / 'img').rglob('*'), *(ROOT / 'videos').rglob('*')]:
                if original.is_file():
                    target = work / original.relative_to(ROOT)
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.touch()

            def run(*args):
                return subprocess.run([sys.executable, 'generate.py', *args], cwd=work, capture_output=True, text=True)

            self.assertEqual(run().returncode, 0)
            self.assertEqual(run('--new', 'conceptual', 'new-framework').returncode, 0)
            self.assertEqual(run('--new', 'technical', 'new-technical').returncode, 0)
            self.assertEqual(run('--new', 'system', 'new-robot').returncode, 0)
            self.assertEqual(run('--new', 'project', 'new-internship').returncode, 0)
            project = json.loads((work / 'outcomes/new-internship.json').read_text(encoding='utf-8'))
            self.assertEqual(project['category'], 'internship-results')
            self.assertTrue(project['draft'])
            self.assertEqual(project['video']['src'], '')
            self.assertTrue(project['novelty'])
            prototype = json.loads((work / 'outcomes/new-robot.json').read_text(encoding='utf-8'))
            self.assertTrue(prototype['draft'])
            for key in ('hero', 'impact', 'interactions', 'hardware', 'development'):
                self.assertTrue(prototype[key])
            technical = json.loads((work / 'outcomes/new-technical.json').read_text(encoding='utf-8'))
            self.assertTrue(technical['draft'])
            for key in ('hero', 'impact', 'challenges', 'advantages', 'applications', 'pipeline'):
                self.assertTrue(technical[key])
            self.assertNotEqual(run('--new', 'conceptual', 'new-framework').returncode, 0, 'Must refuse to overwrite')
            draft = work / 'outcomes/new-framework.json'
            item = json.loads(draft.read_text(encoding='utf-8'))
            self.assertTrue(item['draft'])
            self.assertEqual(run().returncode, 0)
            output = draft.with_suffix('.html')
            self.assertFalse(output.exists(), 'Drafts must not create pages')
            item.update(draft=False, title='Research <script>alert(1)</script> & Society', category='internship-results')
            draft.write_text(json.dumps(item), encoding='utf-8')
            self.assertEqual(run('--check').returncode, 1, 'Check must fail when a listing or page is stale')
            self.assertEqual(run().returncode, 0)
            rendered = output.read_text(encoding='utf-8')
            self.assertIn('Research &lt;script&gt;', rendered)
            self.assertNotIn('<script>alert(1)</script>', rendered)
            self.assertIn('new-framework.html', (work / 'outcomes/index.html').read_text(encoding='utf-8'))
            directory_page = (work / 'outcomes/index.html').read_text(encoding='utf-8')
            internship_group = directory_page.split('<section id="internship-results"', 1)[1].split('</section>', 1)[0]
            self.assertIn('new-framework.html', internship_group)
            stable = (work / 'index.html').read_bytes()
            item['category'] = 'misspelled-category'
            draft.write_text(json.dumps(item), encoding='utf-8')
            self.assertEqual(run().returncode, 2, 'Unknown categories must fail rather than hide a project')
            self.assertEqual((work / 'index.html').read_bytes(), stable)
            item['category'] = 'internship-results'
            item['heroImage'] = '../img/does-not-exist.jpg'
            draft.write_text(json.dumps(item), encoding='utf-8')
            self.assertEqual(run().returncode, 2)
            self.assertEqual((work / 'index.html').read_bytes(), stable, 'Invalid content must not partially update the site')
            item.update(heroImage='../img/projects/interaction2.jpg', draft=True)
            draft.write_text(json.dumps(item), encoding='utf-8')
            self.assertEqual(run().returncode, 0)
            self.assertFalse(output.exists(), 'Unpublishing must remove the generated page')
            self.assertEqual(run('--check').returncode, 0)

    def test_about_runtime_preserves_every_biography_and_image(self):
        # Execute the real page scripts against their declared DOM targets.
        # This catches missing shared-footer targets aborting all later rendering.
        runtime = r'''
          const fs = require('node:fs');
          const vm = require('node:vm');
          const html = fs.readFileSync('about.html', 'utf8');
          const nodes = Object.fromEntries([...html.matchAll(/\bid="([^"]+)"/g)].map(match => [match[1], {
            innerHTML:'', textContent:'', src:'', alt:'',
            addEventListener(){}, setAttribute(){},
            classList:{toggle(){return true},add(){},remove(){}}
          }]));
          const context = vm.createContext({document:{getElementById:id=>nodes[id]}, location:{search:''}, URLSearchParams, console});
          for (const match of html.matchAll(/<script(?:\s[^>]*)?>([\s\S]*?)<\/script>/g)) {
            if (match[1].trim()) vm.runInContext(match[1], context);
          }
          process.stdout.write(JSON.stringify(nodes));
        '''
        result = subprocess.run(['node', '-e', runtime], cwd=ROOT, capture_output=True, text=True, encoding='utf-8')
        self.assertEqual(result.returncode, 0, result.stderr)
        nodes = json.loads(result.stdout)
        data = json.loads((ROOT / 'about.json').read_text(encoding='utf-8'))
        member = data['team']['enrique']
        for paragraph in member['bio']:
            self.assertIn('<p>' + paragraph + '</p>', nodes['bio-paragraphs']['innerHTML'])
        self.assertEqual(nodes['bio-paragraphs']['innerHTML'].count('<p>'), len(member['bio']))
        self.assertEqual(nodes['member-img']['src'], member['image'])
        self.assertEqual(nodes['footer-text']['textContent'], member['footer'])
        self.assertTrue(data['journey'])
        self.assertTrue(data['collaborators'])
        for item in data['journey']:
            self.assertIn(item['logo'], nodes['journey-grid']['innerHTML'])
            self.assertIn(item['name'], nodes['journey-grid']['innerHTML'])
        for item in data['collaborators']:
            self.assertIn(item['logo'], nodes['collab-grid']['innerHTML'])
        for item in member['socials'].values():
            self.assertIn(item['url'], nodes['social-links-container']['innerHTML'])
        for item in member['expertise']:
            self.assertIn(item, nodes['expertise-list']['innerHTML'])


if __name__ == '__main__':
    unittest.main()
