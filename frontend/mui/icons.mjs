// The icons of Material UI: the filled ones by their name, the outlined ones with "outlined" at the end. Each is what
// stands between <svg> and </svg>.
import { readdirSync } from 'node:fs';
import { createRequire } from 'node:module';
import { dirname, join } from 'node:path';
import { createElement } from 'react';
import { renderToStaticMarkup } from 'react-dom/server';

const require = createRequire(import.meta.url);
const folder = dirname(require.resolve('@mui/icons-material/package.json'));

export function readIcons() {
  const icons = {};
  for (const file of readdirSync(folder).sort()) {
    const name = file.match(/^([A-Z0-9]\w*)\.js$/)?.[1];
    if (!name || /(?:Rounded|Sharp|TwoTone)$/.test(name)) continue;
    const svg = renderToStaticMarkup(createElement(require(join(folder, file)).default));
    icons[name.toLowerCase()] = svg.replace(/^.*<svg[^>]*>|<\/svg>$/g, '').replaceAll('></path>', '/>').replaceAll('></circle>', '/>');
  }
  return icons;
}
