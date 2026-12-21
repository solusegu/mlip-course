// Write the deck's colour palette and theme name into ppt/theme/theme*.xml.
// pptxgenjs sets the theme fonts but keeps Office's default colours, so scheme colours would
// otherwise resolve to Office blue and orange.
const fs = require('fs');
const JSZip = require(require.resolve('jszip', { paths: [require.resolve('pptxgenjs')] }));
const SLOTS = ['dk1', 'lt1', 'dk2', 'lt2', 'accent1', 'accent2', 'accent3', 'accent4', 'accent5', 'accent6', 'hlink', 'folHlink'];
async function applyTheme(file, theme) {
  for (const k of SLOTS) if (!/^[0-9A-Fa-f]{6}$/.test(theme.colors[k] || '')) throw new Error('theme colour ' + k + ' must be six hex digits');
  const zip = await JSZip.loadAsync(fs.readFileSync(file));
  const name = String(theme.name || 'Theme').replace(/[<>&"]/g, '');
  for (const f of Object.keys(zip.files).filter(n => /^ppt\/theme\/theme\d+\.xml$/.test(n))) {
    const xml = await zip.file(f).async('string');
    const scheme = '<a:clrScheme name="' + name + '">' + SLOTS.map(k => '<a:' + k + '><a:srgbClr val="' + theme.colors[k].toUpperCase() + '"/></a:' + k + '>').join('') + '</a:clrScheme>';
    const out = xml.replace(/<a:clrScheme\b[^>]*>[\s\S]*?<\/a:clrScheme>/, scheme).replace(/(<a:theme\b[^>]*\bname=")[^"]*"/, '$1' + name + '"').replace(/<a:fontScheme name="[^"]*"/, '<a:fontScheme name="' + name + '"');
    if (!out.includes(scheme)) throw new Error('no colour scheme found in ' + f);
    zip.file(f, out);
  }
  const clean = new JSZip(); // copy the files only, without folder entries, in their original order
  for (const n of Object.keys(zip.files)) { const e = zip.files[n]; if (!e.dir) clean.file(n, await e.async('nodebuffer'), { createFolders: false }); }
  fs.writeFileSync(file, await clean.generateAsync({ type: 'nodebuffer', compression: 'DEFLATE' }));
}
module.exports = { applyTheme };
