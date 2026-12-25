// Make favicon-32.png and apple-touch-icon.png from build/icons/favicon.svg. Run after changing the logo: node build/icons.js
const fs = require('fs'), path = require('path'), { chromium } = require('playwright');
const D = path.join(__dirname, 'icons'), svg = fs.readFileSync(path.join(D, 'favicon.svg'), 'utf8');
// phones round the corners themselves, so the phone icon is a full square with the drawing set in a little
const m = svg.match(/^(<svg [^>]*>)<rect [^>]*fill="(#\w+)"\/>([\s\S]*)<\/svg>/);
const phone = `${m[1]}<rect width="32" height="32" fill="${m[2]}"/><g transform="translate(16 16) scale(.86) translate(-16 -16)">${m[3]}</g></svg>`;
(async () => {
  const b = await chromium.launch();
  for (const [file, size, art, clear] of [['favicon-32.png', 32, svg, true], ['apple-touch-icon.png', 180, phone, false]]) {
    const p = await b.newPage({ viewport: { width: size, height: size } });
    await p.setContent(`<body style="margin:0">${art.replace('<svg ', `<svg width="${size}" height="${size}" style="display:block" `)}`);
    await p.screenshot({ path: path.join(D, file), omitBackground: clear });
    console.log(file, size);
  }
  await b.close();
})();
