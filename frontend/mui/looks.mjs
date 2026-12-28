// Components of Material UI and the same parts of this theme, as two pages. A browser test compares their pictures.
import { createElement as h } from 'react';
import { renderToString } from 'react-dom/server';
import createCache from '@emotion/cache';
import { CacheProvider } from '@emotion/react';
import * as M from '@mui/material';
import { ThemeProvider } from '@mui/material/styles';
import Add from '@mui/icons-material/Add';
import Edit from '@mui/icons-material/Edit';
import Home from '@mui/icons-material/Home';
import InfoOutlined from '@mui/icons-material/InfoOutlined';
import Search from '@mui/icons-material/Search';
import { readIcons } from './icons.mjs';

const icons = readIcons();
const icon = (name, more = '') => `<svg class="icon${more}" viewBox="0 0 24 24" aria-hidden="true">${icons[name]}</svg>`;
const same = (Icon, props) => h(Icon, props);

const COLOURS = { primary: '', secondary: 'secondary', success: 'success', error: 'danger', warning: 'warning', info: 'info' };
const variant = (name) => (name ? ` data-variant="${name}"` : '');
const row = (...items) => h(M.Stack, { direction: 'row', spacing: 1, sx: { alignItems: 'center' } }, ...items);
const ROW = (html) => `<div class="specimen-row">${html}</div>`;
const each = (names, make) => names.map((name, index) => make(name, index));

// Outlined and text buttons for warnings and hints have darker letters here.
const named = (look, list) => (look === 'contained' ? list : list.slice(0, 4));

const buttons = (look) => [
  row(...each(named(look, Object.keys(COLOURS)), (color) => h(M.Button, { key: color, variant: look, color }, 'Save'))),
  ROW(
    each(named(look, Object.values(COLOURS)), (name) => {
      const css = look === 'contained' ? '' : ` class="${look}"`;
      return `<button type="button"${css}${variant(name)}>Save</button>`;
    }).join(''),
  ),
];

const field = (props) =>
  h(M.TextField, { size: 'small', fullWidth: true, label: 'Title', slotProps: { inputLabel: { shrink: true } }, ...props });
const FIELD = (control, more = '', css = '') =>
  `<div class="form-field${css}"><label for="f">Title</label><div class="control">${control}</div>${more}</div>`;

// Without the room for the ripple
const labelled = (control, label) => h('div', { className: 'specimen-row' }, h(M.FormControlLabel, { control, label, sx: { ml: '-9px', my: '-9px' } }));
const stack = (...items) => h('div', { className: 'specimen-stack' }, ...items);
const LABELLED = (attributes) => `<div class="choices"><label><input ${attributes}> Active</label></div>`;

const paper = (elevation, sx, ...children) => h(M.Paper, { elevation, sx }, ...children);

export const specimens = {
  'button-contained': buttons('contained'),
  'button-outlined': buttons('outlined'),
  'button-text': buttons('text'),
  'button-sizes': [
    row(...each(['small', 'medium', 'large'], (size) => h(M.Button, { key: size, size, variant: 'outlined' }, 'Save'))),
    ROW('<button class="outlined small">Save</button><button class="outlined">Save</button><button class="outlined large">Save</button>'),
  ],
  'button-icon': [
    row(h(M.Button, { variant: 'contained', startIcon: same(Add) }, 'Add'), h(M.Button, { variant: 'contained', disabled: true }, 'Save')),
    ROW(`<button type="button">${icon('add')}Add</button><button type="button" disabled>Save</button>`),
  ],
  'icon-button': [
    row(...each(['small', 'medium'], (size) => h(M.IconButton, { key: size, size }, h(Edit, { fontSize: size === 'small' ? 'small' : 'medium' })))),
    ROW(`<button class="icon-button small">${icon('edit')}</button><button class="icon-button">${icon('edit')}</button>`),
  ],
  chip: [
    row(
      ...each(['default', ...Object.keys(COLOURS)], (color) => h(M.Chip, { key: color, color, size: 'small', label: 'Paid' })),
      h(M.Chip, { size: 'small', label: 'Paid', variant: 'outlined' }),
    ),
    ROW(
      ['', 'primary', 'secondary', 'success', 'danger', 'warning', 'info', 'outline']
        .map((name) => `<span class="chip"${variant(name)}>Paid</span>`)
        .join(''),
    ),
  ],
  'text-field': [
    field({ defaultValue: 'Emma', helperText: 'As on the cover' }),
    FIELD('<input id="f" value="Emma">', '<div class="help">As on the cover</div>'),
  ],
  'text-field-error': [
    field({ defaultValue: 'Emma', error: true, helperText: 'Too short' }),
    FIELD('<input id="f" value="Emma" aria-invalid="true">', '<div class="field-errors">Too short</div>', ' errors'),
  ],
  'text-area': [
    field({ defaultValue: 'Emma\nWoodhouse', multiline: true, rows: 3 }),
    FIELD('<textarea id="f" rows="3">Emma\nWoodhouse</textarea>'),
  ],
  select: [
    h(
      M.FormControl,
      { size: 'small', fullWidth: true },
      h(M.InputLabel, { shrink: true }, 'Title'),
      h(M.NativeSelect, { input: h(M.OutlinedInput, { notched: true, label: 'Title' }), defaultValue: 'a' }, h('option', { value: 'a' }, 'Emma')),
    ),
    FIELD('<select id="f"><option>Emma</option></select>'),
  ],
  checkbox: [
    stack(
      labelled(h(M.Checkbox, { size: 'small', defaultChecked: true }), 'Active'),
      labelled(h(M.Checkbox, { size: 'small' }), 'Active'),
    ),
    `<div class="specimen-stack">${LABELLED('type="checkbox" checked')}${LABELLED('type="checkbox"')}</div>`,
  ],
  radio: [
    stack(
      labelled(h(M.Radio, { size: 'small', defaultChecked: true }), 'Active'),
      labelled(h(M.Radio, { size: 'small' }), 'Active'),
    ),
    `<div class="specimen-stack">${LABELLED('type="radio" name="a" checked')}${LABELLED('type="radio" name="b"')}</div>`,
  ],
  switch: [
    h('div', { className: 'specimen-row' }, h(M.Switch, { defaultChecked: true, sx: { m: '-9px' } }), h(M.Switch, { sx: { m: '-9px' } })),
    ROW('<input type="checkbox" role="switch" checked><input type="checkbox" role="switch">'),
  ],
  slider: [
    h('div', { style: { padding: '0 10px' } }, h(M.Slider, { defaultValue: 40, sx: { my: '-5px', display: 'block' } })),
    '<input type="range" min="0" max="100" value="40" style="--part: 0.4">',
  ],
  tabs: [
    h(M.Box, { sx: { borderBottom: 1, borderColor: 'divider' } }, h(M.Tabs, { value: 0 }, h(M.Tab, { label: 'Book' }), h(M.Tab, { label: 'Sale' }))),
    '<div role="tablist"><button type="button" role="tab" aria-selected="true">Book</button><button type="button" role="tab" aria-selected="false">Sale</button></div>',
  ],
  table: [
    h(
      M.TableContainer,
      { component: M.Paper },
      h(
        M.Table,
        null,
        h(M.TableHead, null, h(M.TableRow, null, h(M.TableCell, null, 'Title'), h(M.TableCell, null, 'Price'))),
        h(
          M.TableBody,
          null,
          h(M.TableRow, null, h(M.TableCell, null, 'Emma'), h(M.TableCell, null, '10.00')),
          h(M.TableRow, { selected: true }, h(M.TableCell, null, 'Dracula'), h(M.TableCell, null, '8.00')),
        ),
      ),
    ),
    '<div class="paper"><div class="table results"><table><thead><tr><th>Title</th><th>Price</th></tr></thead><tbody><tr><td>Emma</td><td>10.00</td></tr><tr class="selected"><td>Dracula</td><td>8.00</td></tr></tbody></table></div></div>',
  ],
  ...Object.fromEntries(
    Object.entries({ success: 'success', info: 'info', warning: 'warning', error: 'danger' }).map(([severity, name]) => [
      `alert-${severity}`,
      [
        h(M.Alert, { severity, icon: same(InfoOutlined, { fontSize: 'inherit' }) }, 'The book was saved.'),
        `<div role="alert" data-variant="${name}">${icon('infooutlined')}<strong>The book was saved.</strong></div>`,
      ],
    ]),
  ),
  dialog: [
    paper(
      24,
      null,
      h(M.DialogTitle, null, 'Delete the book?'),
      h(M.DialogContent, null, h(M.DialogContentText, null, 'Its copies go with it.')),
      h(M.DialogActions, null, h(M.Button, null, 'Cancel'), h(M.Button, { color: 'error' }, 'Delete')),
    ),
    `<dialog id="action-dialog" open><header><h2>Delete the book?</h2><p>Its copies go with it.</p></header><section></section>
<footer><button class="text">Cancel</button><button class="text" data-variant="danger">Delete</button></footer></dialog>`,
  ],
  menu: [
    paper(
      8,
      { width: 200 },
      h(
        M.MenuList,
        null,
        h(M.MenuItem, { selected: true }, h(M.ListItemIcon, null, same(Edit)), 'Change'),
        h(M.MenuItem, null, h(M.ListItemIcon, null, same(Add)), 'Copy'),
      ),
    ),
    `<div class="dropdown"><div popover class="specimen-menu" role="menu"><a role="menuitem" aria-current="true">${icon('edit')}Change</a><a role="menuitem">${icon('add')}Copy</a></div></div>`,
  ],
  'app-bar': [
    h(
      M.AppBar,
      { position: 'static' },
      h(M.Toolbar, null, h(M.IconButton, { edge: 'start', color: 'inherit', sx: { mr: 1.5 } }, same(Home)), h(M.Typography, { variant: 'h6' }, 'Bookshop')),
    ),
    `<header id="header"><button class="icon-button" id="toggle-nav-sidebar">${icon('home')}</button><span class="brand"><span class="brand-text"><strong>Bookshop</strong></span></span></header>`,
  ],
  drawer: [
    h(
      M.Box,
      { sx: { width: 240, borderRight: 1, borderColor: 'divider', bgcolor: 'background.paper' } },
      h(
        M.List,
        { dense: true, disablePadding: true, subheader: h(M.ListSubheader, null, 'Library') },
        h(M.ListItemButton, { selected: true, sx: { minHeight: 36 } }, h(M.ListItemIcon, { sx: { minWidth: 40 } }, same(Home)), h(M.ListItemText, { primary: 'Home' })),
        h(M.ListItemButton, { sx: { minHeight: 36 } }, h(M.ListItemIcon, { sx: { minWidth: 40 } }, same(Edit)), h(M.ListItemText, { primary: 'Books' })),
      ),
    ),
    `<div id="sidebar" class="specimen-drawer"><nav id="nav-sidebar"><div role="group"><h3>Library</h3><ul><li><a href="#" aria-current="page">${icon('home')}<span>Home</span></a></li><li><a href="#">${icon('edit')}<span>Books</span></a></li></ul></div></nav></div>`,
  ],
  pagination: [
    h(M.Pagination, { count: 5, page: 2, hidePrevButton: true, hideNextButton: true }),
    `<nav class="paginator"><ul class="pages specimen-start">${[1, 2, 3, 4, 5].map((page) => `<li><a href="#"${page === 2 ? ' aria-current="page"' : ''}>${page}</a></li>`).join('')}</ul></nav>`,
  ],
  breadcrumbs: [
    h(
      M.Breadcrumbs,
      null,
      h(M.Link, { underline: 'hover', color: 'inherit', href: '#' }, 'Home'),
      h(M.Link, { underline: 'hover', color: 'inherit', href: '#' }, 'Library'),
      h(M.Typography, { sx: { color: 'text.primary' } }, 'Books'),
    ),
    '<ol class="breadcrumbs"><li><a href="#">Home</a></li><li><a href="#">Library</a></li><li><span aria-current="page">Books</span></li></ol>',
  ],
  card: [
    h(
      M.Card,
      null,
      h(
        M.CardContent,
        { sx: { p: 3 } },
        h(M.Typography, { variant: 'h6', component: 'h2' }, 'Revenue'),
        h(M.Typography, { variant: 'body2', sx: { color: 'text.secondary' } }, 'All orders'),
      ),
    ),
    '<div class="card"><header><h2>Revenue</h2><p>All orders</p></header></div>',
  ],
  progress: [
    ['primary', 'success', 'error', 'warning'].map((color) =>
      h(M.LinearProgress, { key: color, variant: 'determinate', value: 40, color }),
    ),
    ['primary', 'success', 'danger', 'warning']
      .map(
        (tone) =>
          `<div class="progress" role="progressbar" data-tone="${tone}"><svg width="100%" height="100%" aria-hidden="true"><rect x="0%" width="40%" height="100%"></rect></svg></div>`,
      )
      .join(''),
  ],
  avatar: [
    h(M.Avatar, { sx: { bgcolor: 'primary.main', color: 'primary.contrastText' } }, 'A'),
    '<span class="avatar">A</span>',
  ],
  search: [
    h(M.OutlinedInput, { size: 'small', fullWidth: true, defaultValue: 'Emma', startAdornment: h(M.InputAdornment, { position: 'start' }, same(Search)) }),
    `<div class="search-field">${icon('search')}<input type="text" value="Emma"></div>`,
  ],
};

const LAYOUT = `
  body { margin: 0; }
  [data-specimen] { box-sizing: border-box; inline-size: 34rem; padding: 1.5rem; }
  .specimen-row { display: flex; align-items: center; gap: 0.5rem; }
  .specimen-stack { display: grid; gap: 0.5rem; }
  .specimen-stack > * { min-block-size: 1.5rem; margin: 0; }
`;
// The parts that a page would place itself
const PLACES = `
  dialog { position: static; inline-size: auto; max-inline-size: none; }
  [popover].specimen-menu { display: block; position: static; inline-size: 200px; margin: 0; }
  #sidebar.specimen-drawer { inline-size: 240px; }
  .specimen-drawer nav { padding: 0; }
  #header { position: static; }
  .dropdown { display: block; }
  .pages.specimen-start, .breadcrumbs { margin: 0; }
  textarea { resize: none; }
`;
const page = (title, head, body) =>
  `<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<title>${title}</title>\n${head}\n</head>\n<body>\n${body}\n</body>\n</html>\n`;
const sections = (part) =>
  Object.entries(specimens)
    .map(([name, pair]) => `<section data-specimen="${name}">${part(pair)}</section>`)
    .join('\n');

// The page with the real components, and the one with the theme
export function looks(theme, stylesheet, fonts) {
  const cache = createCache({ key: 'mui' });
  cache.compat = true;
  const real = sections(([element]) =>
    renderToString(h(CacheProvider, { value: cache }, h(ThemeProvider, { theme }, h(M.CssBaseline), h(M.Box, null, element)))),
  );
  const variables = theme
    .generateStyleSheets()
    .flatMap((sheet) => Object.entries(sheet))
    .map(([selector, values]) => `${selector.replace(/^\.(?:dark|light)/, ':root$&')} { ${Object.entries(values).map(([name, value]) => `${name === 'colorScheme' ? 'color-scheme' : name}: ${value};`).join(' ')} }`)
    .join('\n');
  const styles = Object.values(cache.inserted).filter((css) => typeof css === 'string').join('\n');
  return {
    'material-ui.html': page('Material UI', `<style>\n${fonts}\n${variables}\n${styles}\n${LAYOUT}</style>`, real),
    'theme.html': page('The theme', `<link rel="stylesheet" href="${stylesheet}">\n<style>${LAYOUT}${PLACES}</style>`, sections(([, html]) => html)),
  };
}
