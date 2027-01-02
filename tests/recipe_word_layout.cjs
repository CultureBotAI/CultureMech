// Run after rendering both page layers. An optional argument selects their pages directory.
const assert = require('node:assert/strict');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');

const root = path.resolve(__dirname, '..');
const pages = path.resolve(process.argv[2] || path.join(root, 'pages'));
const recipes = ['normalized/011430.html', 'normalized/009155.html',
                 'media/006901.html', 'normalized/015655.html'];

// Pages with the longest exposed tokens or widest measured layouts, plus each affected field.
const phoneCases = [
  ...[
    '000037', '000149', '000199', '000343', '000443', '000643', '000718',
    '001076', '001782', '001884', '001981', '002134', '003533', '003534',
    '004018', '005408', '005467', '006403', '006900', '007069', '007070',
    '007184', '007449', '008205', '008226', '010076',
  ].map(id => `normalized/${id}.html`),
  ...[
    '000248', '000254', '000474', '000661', '000871', '001423', '001439',
    '001572', '001640', '001779', '002824', '003811', '003893', '004026',
    '004114', '004354', '004981', '005010', '005034', '005482', '005567',
    '005623', '006073', '006484', '006866', '009459', '015362',
  ].map(id => `media/${id}.html`),
];

function measurePage() {
  const broken = [];
  for (const element of document.querySelectorAll('h1, h2, h3, h4, h5, h6, th, .curation td:nth-child(3)')) {
    const walker = document.createTreeWalker(element, NodeFilter.SHOW_TEXT);
    while (walker.nextNode()) {
      const node = walker.currentNode;
      for (const match of node.data.matchAll(/[\p{L}\p{N}]+/gu)) {
        const range = document.createRange();
        range.setStart(node, match.index);
        range.setEnd(node, match.index + match[0].length);
        if (new Set(Array.from(range.getClientRects(), rect => rect.top)).size > 1) {
          broken.push(match[0]);
        }
      }
    }
  }
  let scrollable = 0;
  for (const table of document.querySelectorAll('table')) {
    const frame = table.parentElement;
    if (frame.scrollWidth <= frame.clientWidth + 1) continue;
    frame.scrollLeft = frame.scrollWidth;
    assertScrollable(frame);
    frame.scrollLeft = 0;
    scrollable++;
  }
  function assertScrollable(frame) {
    if (frame.scrollLeft === 0 || !['auto', 'scroll'].includes(getComputedStyle(frame).overflowX)) {
      throw Error('wide table cannot scroll inside its frame');
    }
  }
  return {broken: [...new Set(broken)], width: document.documentElement.scrollWidth, scrollable};
}

async function main() {
  const browser = await chromium.launch({executablePath: process.env.CHROMIUM_PATH});
  const failures = [];
  let checked = 0;
  try {
    for (const colorScheme of ['light', 'dark']) {
      const page = await browser.newPage({colorScheme, viewport: {width: 390, height: 850}});
      await page.route(/^https?:/, route => route.abort());
      for (const width of [390, 1280]) {
        await page.setViewportSize({width, height: 850});
        const paths = width === 390 ? [...recipes, ...phoneCases] : recipes;
        for (const file of [path.join(root, 'app/index.html'), ...paths.map(p => path.join(pages, p))]) {
          const label = `${path.relative(root, file)} ${width}px ${colorScheme}`;
          await page.goto(pathToFileURL(file).href);
          assert.ok(await page.locator('h1').count(), label);
          assert.equal(await page.evaluate(() => matchMedia('(prefers-color-scheme: dark)').matches),
                       colorScheme === 'dark', label);
          await page.locator('details').evaluateAll(items => items.forEach(item => item.open = true));
          const result = await page.evaluate(measurePage);
          checked++;
          if (result.broken.length || result.width > width ||
              (width === 390 && recipes.some(p => file.endsWith(p)) && !result.scrollable)) {
            failures.push(`${label} ${JSON.stringify(result)}`);
          }
        }
      }
      await page.close();
    }
  } finally {
    await browser.close();
  }
  assert.deepEqual(failures, []);
  console.log(`All ${checked} page, width and theme combinations passed.`);
}
main().catch(error => { console.error(error); process.exitCode = 1; });
