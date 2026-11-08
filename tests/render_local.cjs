/* Run generated page scripts with network access forbidden.
 * This models the data restrictions of opening an HTML file directly.
 */
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const root = path.resolve(__dirname, '..');
const filename = path.resolve(root, process.argv[2]);
const html = fs.readFileSync(filename, 'utf8');
const requests = [], errors = [], listeners = {};
const attributes = text => Object.fromEntries([...text.matchAll(/([\w-]+)="([^"]*)"/g)].map(match => [match[1], match[2]]));
function node(attrs = {}) {
  return {
    innerHTML: '', textContent: '', value: '', children: [], attrs, events: {},
    dataset: Object.fromEntries(Object.entries(attrs).filter(([key]) => key.startsWith('data-')).map(([key, value]) => [key.slice(5), value])),
    classList: {add() {}, remove() {}, toggle() { return true; }},
    addEventListener(name, handler) { this.events[name] = handler; },
    setAttribute(name, value) { this.attrs[name] = value; },
    getAttribute(name) { return this.attrs[name]; },
    appendChild(child) { this.children.push(child); },
    querySelectorAll(selector) {
      if (selector === '[data-count]') return counters;
      if (selector === '.filter-btn') return filters;
      return [];
    },
    scrollIntoView() {}, focus() {}
  };
}
const nodes = Object.fromEntries([...html.matchAll(/<[^>]+\bid="[^"]+"[^>]*>/g)].map(match => {
  const attrs = attributes(match[0]);
  return [attrs.id, node(attrs)];
}));
const counters = [...html.matchAll(/<[^>]+data-count="[^"]+"[^>]*>/g)].map(match => node(attributes(match[0])));
const filters = [...html.matchAll(/<button\b[^>]*class="[^"]*filter-btn[^>]*>/g)].map(match => node(attributes(match[0])));
const context = vm.createContext({
  URLSearchParams,
  location: {protocol: 'file:', pathname: filename.replaceAll('\\', '/'), search: ''},
  console: {error: (...values) => errors.push(values.map(String).join(' ')), warn() {}, log() {}},
  fetch: value => { requests.push(String(value)); throw new Error('Network is forbidden in local-file verification'); },
  document: {
    getElementById: id => nodes[id],
    createElement: () => node(),
    addEventListener: (name, handler) => { listeners[name] = handler; }
  }
});
context.window = context;
for (const match of html.matchAll(/<script([^>]*)>([\s\S]*?)<\/script>/g)) {
  const attrs = attributes(match[1]);
  if (attrs.src && !/^(https?:)?\/\//.test(attrs.src)) {
    const script = path.resolve(path.dirname(filename), attrs.src);
    if (!script.startsWith(root + path.sep)) throw new Error('Script outside the site');
    if (script.endsWith(path.sep + 'theme.js')) continue; // Presentation-only CDN configuration.
    vm.runInContext(fs.readFileSync(script, 'utf8'), context, {filename: script});
  } else if (!attrs.src && match[2].trim()) {
    vm.runInContext(match[2], context, {filename});
  }
}
const actions = {};
if (nodes['pub-search']) {
  nodes['pub-search'].value = 'NEP+';
  nodes['pub-search'].events.input();
  actions.publicationSearch = nodes['pub-list'].innerHTML;
  nodes['pub-search'].value = '';
  nodes['pub-search'].events.input();
}
for (const [id, key, value, target] of [
  ['pub-filters', 'type', 'conference', 'pub-list'],
  ['funding-filters', 'status', 'completed', 'fundings-list'],
  ['news-filters', 'category', 'Award', nodes['news-grid'] ? 'news-grid' : 'news-container']
]) {
  if (!nodes[id]) continue;
  const button = filters.find(button => button.dataset[key] === value);
  if (!button) throw new Error(`Missing filter ${id}/${value}`);
  const original = nodes[target].innerHTML;
  nodes[id].events.click({target: {closest: () => button}});
  actions[id] = nodes[target].innerHTML;
  nodes[target].innerHTML = original;
}
process.stdout.write(JSON.stringify({requests, errors, nodes, counters, actions}));
