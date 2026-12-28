// Builds everything under src/mui_admin/static/mui_admin that is not written by hand, the styles that come from
// Material UI, the icon data, the colours and the licence notices. `--check` fails when the committed files differ from
// a fresh build.
import { copyFileSync, existsSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { build } from 'esbuild';
import * as colors from '@mui/material/colors';
import { extract, variables } from './mui/extract.mjs';
import { readIcons } from './mui/icons.mjs';
import { looks } from './mui/looks.mjs';
import { parts } from './mui/parts.mjs';
import { shapes } from './mui/shapes.mjs';
import { theme } from './mui/theme.mjs';

const here = dirname(fileURLToPath(import.meta.url));
const modules = join(here, 'node_modules');
const root = join(here, '..');
const PACKAGE = 'src/mui_admin';
const STATIC = `${PACKAGE}/static/mui_admin`;
const check = process.argv.includes('--check');
const out = check ? mkdtempSync(join(tmpdir(), 'mui-admin-')) : root;
const written = [];
// Folders without files that are written by hand
const BUILT = [`${STATIC}/fonts`, `${STATIC}/img`, 'frontend/src/generated', 'tests/e2e/looks'];

const target = (path) => {
  const file = join(out, path);
  mkdirSync(dirname(file), { recursive: true });
  written.push(path);
  return file;
};

// Material UI's rules for the selectors of the theme. The file is in the repository, so that an update of Material UI
// shows what it changes.
const GENERATED = 'frontend/src/generated/mui.css';
function extractStyles() {
  const styles = [shapes(), ...parts.map((part) => extract(part, theme))].join('\n\n');
  const source = join(here, 'src');
  const own = readdirSync(source).filter((file) => file.endsWith('.css')).map((file) => readFileSync(join(source, file), 'utf8'));
  writeFileSync(
    target(GENERATED),
    `/* Taken from Material UI by frontend/mui/extract.mjs; do not edit. */\n${variables(theme, styles + own.join(''))}\n${styles}\n`,
  );
}

async function buildStylesheet() {
  await build({
    entryPoints: [join(here, 'src/mui-admin.css')],
    outfile: target(`${STATIC}/css/mui-admin.css`),
    bundle: true,
    minify: true,
    target: 'esnext',
    external: ['*.svg', '*.woff2'],
    logLevel: 'warning',
    plugins: [
      {
        name: 'generated',
        setup: ({ onResolve }) => onResolve({ filter: /generated\/mui\.css$/ }, () => ({ path: join(out, GENERATED) })),
      },
    ],
  });
}

// Roboto, one file for each script. A browser loads only what a page needs.
const FONT = '@fontsource-variable/roboto';
function buildFonts() {
  const faces = readFileSync(join(modules, FONT, 'wght.css'), 'utf8').match(/@font-face \{[^}]*\}/g);
  const wanted = faces.filter((face) => !/roboto-(?:extra|math|symbols)-/.test(face));
  const css = wanted.map((face) => {
    const file = face.match(/files\/([\w-]+\.woff2)/)[1];
    const name = file.replace('-wght-normal', '');
    copyFileSync(join(modules, FONT, 'files', file), target(`${STATIC}/fonts/${name}`));
    return face
      .replace("'Roboto Variable'", 'Roboto')
      .replace(`url(./files/${file}) format('woff2-variations')`, `url("../fonts/${name}") format("woff2")`);
  });
  writeFileSync(target('frontend/src/generated/fonts.css'), `/* Built by frontend/build.mjs; do not edit. */\n${css.join('\n\n')}\n`);
}

function buildIcons() {
  const icons = readIcons();
  writeFileSync(target(`${PACKAGE}/data/icons.json`), `${JSON.stringify(icons, null, 0).replaceAll('","', '",\n"')}\n`);
  return icons;
}

// Scripts from their packages. The source maps are not shipped, and `ManifestStaticFilesStorage` fails on a reference
// to a missing file.
function copyScripts() {
  const script = readFileSync(join(modules, 'chart.js/dist/chart.umd.min.js'), 'utf8').replace(/\n\/\/# sourceMappingURL=.*\s*$/, '');
  writeFileSync(target(`${STATIC}/js/chart.umd.min.js`), `${script.trimEnd()}\n`);
}

// Pictures for markup that only CSS can reach. Their colours fit light and dark pages.
function buildPictures(icons) {
  const grey = '#757575';
  for (const [name, icon, colour] of [
    ['yes', 'checkcircle', '#2e9e4f'],
    ['no', 'cancel', '#dc3c33'],
    ['unknown', 'help', grey],
    ['calendar', 'calendartoday', grey],
    ['clock', 'schedule', grey],
    ['search', 'search', grey],
    ['left', 'chevronleft', grey],
    ['right', 'chevronright', grey],
    ['add', 'add', grey],
    ['change', 'edit', grey],
    ['delete', 'delete', grey],
    ['view', 'visibility', grey],
    ['arrow-down', 'arrowdropdown', '#0000008a'],
    ['arrow-down-dark', 'arrowdropdown', '#fff'],
  ]) {
    writeFileSync(
      target(`${STATIC}/img/${name}.svg`),
      `<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="${colour}">${icons[icon]}</svg>\n`,
    );
  }
}

// Material UI's colours for THEME_ACCENT and THEME_BASE.
function buildPalettes() {
  const python = Object.entries(colors)
    .filter(([name]) => name !== 'common')
    .map(([name, scale]) => {
      const rows = Object.entries(scale).filter(([step]) => !step.startsWith('A')).map(([step, value]) => `        "${step}": "${value}",`);
      return `    "${name}": {\n${rows.join('\n')}\n    },`;
    })
    .join('\n');
  writeFileSync(
    target(`${PACKAGE}/domain/_palettes.py`),
    `"""Material UI's colours. Generated by frontend/build.mjs; do not edit."""\n\nPALETTES: dict[str, dict[str, str]] = {\n${python}\n}\n`,
  );
}

// Pages for the test that compares the theme with the real components
function buildLooks() {
  const fonts = readFileSync(join(out, 'frontend/src/generated/fonts.css'), 'utf8').replaceAll('../fonts/', '/static/mui_admin/fonts/');
  for (const [name, html] of Object.entries(looks(theme, '/static/mui_admin/css/mui-admin.css', fonts))) {
    writeFileSync(target(`tests/e2e/looks/${name}`), html);
  }
}

// The licences of everything that is copied or compiled into the package.
function buildNotices() {
  const version = (name) => JSON.parse(readFileSync(join(modules, name, 'package.json'), 'utf8')).version;
  const text = (name) => {
    const file = readdirSync(join(modules, name)).find((file) => /^licen[cs]e/i.test(file));
    return readFileSync(join(modules, name, file), 'utf8').trim();
  };
  const notices = [
    ['Material UI', version('@mui/material'), 'the stylesheet and of the colours', text('@mui/material')],
    ['Material UI icons', version('@mui/icons-material'), 'the icons', text('@mui/icons-material')],
    ['Material Icons by Google', '', 'the icons', readFileSync(join(here, 'licenses/material-icons.txt'), 'utf8').trim()],
    ['Roboto', version(FONT), 'the fonts', text(FONT)],
    ['Django', '', 'the templates', readFileSync(join(here, 'licenses/django.txt'), 'utf8').trim()],
    ['Chart.js', version('chart.js'), '`chart.umd.min.js`', text('chart.js')],
    ['@kurkle/color', version('@kurkle/color'), '`chart.umd.min.js`', text('@kurkle/color')],
  ].map(([name, number, used, license]) => `## ${`${name} ${number}`.trim()}\n\nPart of ${used}.\n\n\`\`\`text\n${license}\n\`\`\`\n`);
  writeFileSync(
    target('THIRD_PARTY_NOTICES.md'),
    `# Third-party notices\n\nThe package contains code and data from these projects. Generated by frontend/build.mjs.\n\n${notices.join('\n')}`,
  );
}

function failIfStale() {
  const stale = written.filter(
    (path) => !existsSync(join(root, path)) || !readFileSync(join(root, path)).equals(readFileSync(join(out, path))),
  );
  rmSync(out, { recursive: true, force: true });
  for (const folder of BUILT) {
    const paths = readdirSync(join(root, folder)).map((name) => `${folder}/${name}`);
    stale.push(...paths.filter((path) => !written.includes(path)).map((path) => `${path} (not built any more, delete it)`));
  }
  if (stale.length) {
    console.error(`Out of date, run "npm --prefix frontend run build":\n${stale.join('\n')}`);
    process.exit(1);
  }
}

buildFonts();
extractStyles();
await buildStylesheet();
const icons = buildIcons();
copyScripts();
buildPictures(icons);
buildPalettes();
buildLooks();
buildNotices();
if (check) failIfStale();
console.log(`${check ? 'Checked' : 'Built'} ${written.length} files, ${Object.keys(icons).length} icons.`);
