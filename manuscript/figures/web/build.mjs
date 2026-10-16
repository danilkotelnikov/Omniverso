// Render an HTML figure to PDF (vector, live text) and PNG with headless Chrome.
// Usage: node build.mjs <name> [widthMm]     reads figs/<name>.html, writes out/<name>.{html,pdf,png}
// The page must contain an element with class "fig". Tokens come from ../src/design_tokens.json.
// Icons used as icon:'name' or data-icon="name" are inlined from @tabler/icons (outline, MIT).
import fs from 'node:fs';
import path from 'node:path';
import { chromium } from 'playwright-core';

const name = process.argv[2];
const widthMm = Number(process.argv[3] || 178);
const tokenFile = process.argv[4] || 'design_tokens.json';
const here = path.dirname(new URL(import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, '$1'));
const iconDir = path.join(here, 'node_modules', '@tabler', 'icons', 'icons', 'outline');
const tokens = JSON.parse(fs.readFileSync(path.join(here, '..', 'src', tokenFile), 'utf8'));
let html = fs.readFileSync(path.join(here, 'figs', `${name}.html`), 'utf8');

const inlineSvg = (src) => {
  const f = path.resolve(here, 'figs', src);
  if (!fs.existsSync(f)) throw new Error(`INLINE_SVG not found: ${src}`);
  let s = fs.readFileSync(f, 'utf8').replace(/<\?xml[^>]*\?>\s*/g, '').replace(/<!DOCTYPE[^>]*>\s*/g, '');
  return `<div class="plots" style="position:absolute;left:0;top:0;pointer-events:none">${s}</div>`;
};
const svgOf = (icon) => {
  const f = path.join(iconDir, `${icon}.svg`);
  if (!fs.existsSync(f)) throw new Error(`icon not found: ${icon}`);
  return fs.readFileSync(f, 'utf8').replace(/<svg[^>]*>/, '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round">').replace(/\s*\n\s*/g, '');
};
html = html.replace(/<i data-icon="([\w-]+)"([^>]*)><\/i>/g, (_, icon, rest) => `<span class="ic"${rest}>${svgOf(icon)}</span>`);
html = html.replace(/<!--INLINE_SVG ([^>]+?)-->/g, (_, p) => inlineSvg(p.trim()));
const used = new Set(['device-desktop', 'flask', 'arrow-narrow-right'].concat([]));
for (const m of html.matchAll(/icon:\s*'([\w-]+)'/g)) used.add(m[1]);
const usedUnused = new Set([...html.matchAll(/icon:\s*'([\w-]+)'/g)].map((m) => m[1]));
const icons = Object.fromEntries([...used].map((i) => [i, svgOf(i)]));

const c = tokens.color;
// Palette tokens (design F1, F2) remap the design-E colours of a page by hex, so pages written against E need no change:
// every family fill and edge of the E tokens that appears in the page, in the inlined plot SVG or in the script is replaced.
const tag = tokens.meta?.tag || '';
const sfx = tag ? `.${tag}` : '';
if (tokens.meta?.remapFrom) {
  const E = JSON.parse(fs.readFileSync(path.join(here, '..', 'src', tokens.meta.remapFrom), 'utf8')).color;
  const map = new Map();
  for (const [k, v] of Object.entries(E.family)) { const n = c.family[k]; if (!n) continue; map.set(v.fill.toLowerCase(), n.fill); map.set(v.edge.toLowerCase(), n.edge); }
  html = html.replace(/#[0-9a-fA-F]{6}\b/g, (h) => map.get(h.toLowerCase()) ?? h);
}
// Okabe-Ito data colours written into older pages (text colours, inline SVG) are mapped to the palette's data tones (tokens.meta.oiMap)
if (tokens.meta?.oiMap) {
  const om = new Map(Object.entries(tokens.meta.oiMap).map(([k, v]) => [k.toLowerCase(), v]));
  html = html.replace(/#[0-9a-fA-F]{6}\b/g, (h) => om.get(h.toLowerCase()) ?? h);
}
let css = `:root{--ink:${c.ink};--sub:${c.sub};--line:${c.line};--rule:${c.rule}}\n`;
for (const [k, v] of Object.entries(c.family)) {
  css += `.fam-${k}{background:${v.fill};border-color:${v.edge};--edge:${v.edge}}\n`;
  if (v.dash) css += `.fam-${k}{border-style:dashed}\n`;
}
for (const [a, k] of Object.entries(c.alias)) css += `.fam-${a}{background:${c.family[k].fill};border-color:${c.family[k].edge};--edge:${c.family[k].edge}}\n`;
css += '.dashed{background:#fff !important}\n';
const kitCss = fs.readFileSync(path.join(here, 'kit', 'kit.css'), 'utf8');
const kitJs = fs.readFileSync(path.join(here, 'kit', 'kit.js'), 'utf8') + String.fromCharCode(10) + fs.readFileSync(path.join(here, 'kit', 'kit_nd.js'), 'utf8');
let katexTag = '';
if (html.includes('<!--KATEX-->')) {
  const kd = path.join(here, 'node_modules', 'katex', 'dist');
  let kcss = fs.readFileSync(path.join(kd, 'katex.min.css'), 'utf8');
  kcss = kcss.replace(/src:url\(fonts\/([\w-]+)\.woff2\) format\("woff2"\),url\([^)]*\) format\("woff"\),url\([^)]*\) format\("truetype"\)/g, (_, n) => `src:url(data:font/woff2;base64,${fs.readFileSync(path.join(kd, 'fonts', n + '.woff2')).toString('base64')}) format("woff2")`);
  katexTag = `<style>${kcss}</style><script>${fs.readFileSync(path.join(kd, 'katex.min.js'), 'utf8')}</script>`;
}
// every struct/out/index*.json (one per render group, written by struct/trim.py) is merged into window.ART
const artName = tag && fs.existsSync(path.join(here, 'struct', `out_${tag}`)) ? `out_${tag}` : 'out';   // renders recoloured for a palette live in struct/out_<tag>
const artDir = path.join(here, 'struct', artName);
const artObj = {};
if (fs.existsSync(artDir)) for (const fn of fs.readdirSync(artDir).filter((n) => /^index.*\.json$/.test(n))) Object.assign(artObj, JSON.parse(fs.readFileSync(path.join(artDir, fn), 'utf8')));
const art = JSON.stringify(artObj);
// a replacer function: the kit source contains "$'" and other patterns that String.replace would expand in a plain replacement string
html = html.replace('</head>', () => `${katexTag}<style>${css}${kitCss}${tokens.css || ''}</style><script>window.ICONS=${JSON.stringify(icons)};window.ART=${art};window.ART_DIR='../struct/${artName}';</script><script>${kitJs}</script></head>`);

fs.mkdirSync(path.join(here, 'out'), { recursive: true });
const outHtml = path.join(here, 'out', `${name}${sfx}.html`);
fs.writeFileSync(outHtml, html);

const exe = 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const browser = await chromium.launch({ executablePath: exe, headless: true });
const MM = 96 / 25.4;
const page = await browser.newPage({ viewport: { width: Math.round(widthMm * MM), height: 800 }, deviceScaleFactor: 600 / 96 });
const errors = [];
page.on('pageerror', (e) => errors.push(String(e)));
await page.goto('file:///' + outHtml.replace(/\\/g, '/'));
await page.evaluate(() => document.fonts.ready);
const box = await page.evaluate(() => { const r = document.querySelector('.fig').getBoundingClientRect(); return { w: r.width, h: r.height }; });
await page.setViewportSize({ width: Math.round(box.w), height: Math.ceil(box.h) });
await page.pdf({ path: path.join(here, 'out', `${name}${sfx}.pdf`), width: `${(box.w / MM).toFixed(2)}mm`, height: `${(box.h / MM).toFixed(2)}mm`, printBackground: true, margin: { top: 0, right: 0, bottom: 0, left: 0 }, pageRanges: '1' });
await page.screenshot({ path: path.join(here, 'out', `${name}${sfx}.png`), clip: { x: 0, y: 0, width: box.w, height: box.h } });
const info = await page.evaluate(() => {
  const sizes = new Set(); const over = [];
  document.querySelectorAll('body *').forEach((e) => {
    if (!e.closest('.katex') && [...e.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim())) sizes.add(+(parseFloat(getComputedStyle(e).fontSize) * 0.75).toFixed(2));
    if (e.classList.contains('card') && (e.scrollHeight > e.clientHeight + 1 || e.scrollWidth > e.clientWidth + 1)) over.push(e.id);
  });
  return { textPt: [...sizes].sort((a, b) => a - b), overflowingCards: over };
});
console.log(JSON.stringify({ name, widthMm: +(box.w / MM).toFixed(1), heightMm: +(box.h / MM).toFixed(1), ...info, errors }));
await browser.close();
