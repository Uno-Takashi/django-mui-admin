// Renders components of Material UI and writes their styles for the selectors of this theme.
//
// Emotion gives every instance of a component one flat list of rules. A family of instances, such as all buttons, is
// taken apart into the declarations that all have in common, those of one variant, those of one size, and so on. The
// selectors of a family exclude each other, so no rule has to undo another one.
import { createElement } from 'react';
import { renderToString } from 'react-dom/server';
import createCache from '@emotion/cache';
import { CacheProvider } from '@emotion/react';
import { ThemeProvider } from '@mui/material/styles';
import { compile } from 'stylis';

// The state of a component is a class in React and an attribute or a pseudo-class here.
const STATES = {
  '.Mui-disabled': ':is(:disabled, [aria-disabled="true"])',
  '.Mui-focusVisible': ':focus-visible',
  '.Mui-selected': ':is([aria-selected="true"], [aria-current="page"], [aria-current="true"])',
};
const LOGICAL = {
  left: 'inset-inline-start',
  right: 'inset-inline-end',
  'margin-left': 'margin-inline-start',
  'margin-right': 'margin-inline-end',
  'padding-left': 'padding-inline-start',
  'padding-right': 'padding-inline-end',
};
const OLD = /^-(?:moz|ms|webkit)-(?!tap-highlight)/;
// Parts and states that this theme does not have, or writes by hand
const LEFT_OUT = new RegExp(
  [
    '::-moz-focus-inner',
    'MuiChip-(?:avatar|clickable|deleteIcon|icon)',
    'MuiDialogTitle-root\\+',
    'Mui-error',
    'MuiIconButton-loading',
    'MuiListItem(?:Icon-root|Text-inset|Text-root)',
    'MuiDivider-(?:inset|root)',
  ].join('|'),
);

function render(element, theme) {
  const cache = createCache({ key: 'x', stylisPlugins: [] });
  cache.compat = true;
  const html = renderToString(
    createElement(CacheProvider, { value: cache }, createElement(ThemeProvider, { theme }, element)),
  );
  return { html, styles: cache.inserted };
}

// The rules of the element with the class `slot`, as [at-rules, selector with "&", declarations].
function rulesOf({ html, styles }, slot, states) {
  const tag = html.match(new RegExp(`<[^>]*class="(?:[^"]* )?${slot}(?: [^"]*)?"[^>]*>`))?.[0];
  const name = tag?.match(/x-([\w-]+)/)?.[1];
  if (!name) throw new Error(`${slot} is not in ${html}`);

  const rules = [];
  const visit = (nodes, conditions) => {
    for (const node of nodes) {
      if (node.type === 'rule') {
        const declarations = node.children.filter(({ type }) => type === 'decl').map(({ props, children }) => [props, children]);
        for (const selector of node.props) rules.push([conditions, selector.replaceAll(`.x-${name}`, '&'), declarations]);
      } else if (node.type === '@media') {
        visit(node.children, [...conditions, node.value]);
      } else if (node.type.startsWith('@')) {
        throw new Error(`${slot} has a rule of a kind that nobody reads: ${node.value}`);
      }
    }
  };
  visit(compile(styles[name]), []);
  // Values that a component sets on the element itself
  const own = tag.match(/style="([^"]*)"/)?.[1].split(';').map((pair) => pair.split(/:(.*)/s).slice(0, 2)) ?? [];
  if (own.length) rules.push([[], '&', own]);

  return rules.flatMap(([conditions, selector, declarations]) => {
    for (const [from, to] of Object.entries({ ...STATES, ...states })) selector = selector.replaceAll(from, to);
    if (LEFT_OUT.test(selector)) return [];
    if (/\.(?:Mui|Private)|::?-(?:moz|ms|webkit)-/.test(selector)) throw new Error(`${slot} has an unknown part: ${selector}`);
    return [[conditions.join(' and ').replaceAll(' and @media', ' and'), selector.replace('*:where', ':where'), declarations]];
  });
}

const isPartOf = (name, shorthand) =>
  name.startsWith(`${shorthand}-`) && !/^border-(?:radius|collapse|spacing)|^font-(?:feature|variation)/.test(name);

// One value for each property: the last one, as in a browser.
function flatten(rules) {
  const blocks = new Map();
  for (const [condition, selector, declarations] of rules) {
    const key = `${condition}|${selector}`;
    const properties = blocks.get(key) ?? new Map();
    blocks.set(key, properties);
    for (let [name, value] of declarations) {
      if (OLD.test(name)) continue;
      name = LOGICAL[name] ?? (name === 'color-adjust' ? 'print-color-adjust' : name);
      if (name === 'text-align') value = value.replace('left', 'start').replace('right', 'end');
      if (name === 'font-family') value = 'var(--font-family)';
      if (name === 'text-transform') value = value.replace('uppercase', 'var(--capitals)');
      for (const other of [...properties.keys()]) if (other === name || isPartOf(other, name)) properties.delete(other);
      properties.set(name, value);
    }
  }
  return blocks;
}

const product = (axes) =>
  Object.entries(axes).reduce(
    (found, [axis, values]) => found.flatMap((one) => Object.keys(values).map((value) => ({ ...one, [axis]: value }))),
    [{}],
  );

// The fewest boxes (one set of values for each axis) that hold exactly these combinations.
function boxes(combinations, axes) {
  const names = Object.keys(axes);
  const box = Object.fromEntries(names.map((axis) => [axis, [...new Set(combinations.map((one) => one[axis]))]]));
  if (names.reduce((size, axis) => size * box[axis].length, 1) === combinations.length) return [box];
  return names
    .filter((axis) => box[axis].length > 1)
    .map((axis) => box[axis].flatMap((value) => boxes(combinations.filter((one) => one[axis] === value), axes)))
    .sort((one, other) => one.length - other.length)[0];
}

// What a box adds to the selector of the family: `:where()` keeps it weak, so that any rule of the theme can change it.
function selectorOf(box, axes) {
  const parts = Object.entries(box)
    .filter(([axis, values]) => values.length < Object.keys(axes[axis]).length)
    .map(([axis, values]) => {
      const join = (keys, name) => `:${name}(${keys.map((value) => axes[axis][value]).join(', ')})`;
      const others = Object.keys(axes[axis]).filter((value) => !values.includes(value));
      if (values.length === 1) return axes[axis][values[0]];
      return [join(values, 'is'), join(others, 'not')].sort((one, other) => one.length - other.length)[0];
    });
  return parts.length ? `&:where(${parts.join('')})` : '&';
}

const indent = (lines) => lines.map((line) => line.replace(/^/gm, '  '));
const block = (head, lines) => `${head} {\n${indent(lines).join('\n')}\n}`;

// The styles of a family: { name, select, axes, element, slots, states, pseudo }. A slot is the class of a part of the
// component, or that class and a pattern for the properties that count.
export function extract({ name, select, axes = {}, element, slots, states = {}, pseudo = '' }, theme) {
  const facts = new Map();
  for (const one of product(axes)) {
    const rendered = render(element(one), theme);
    const rules = slots.flatMap((slot) => {
      const [part, only] = Array.isArray(slot) ? slot : [slot, /./];
      return rulesOf(rendered, part, states).map(([condition, selector, all]) => [condition, selector, all.filter(([key]) => only.test(key))]);
    });
    for (const [key, properties] of flatten(rules)) {
      for (const [property, value] of properties) {
        const fact = `${key}|${property}|${value}`;
        if (!facts.has(fact)) facts.set(fact, { key, property, value, combinations: [] });
        facts.get(fact).combinations.push(one);
      }
    }
  }

  const own = [];
  const nested = [];
  for (const key of new Set([...facts.values()].map((fact) => fact.key))) {
    const [condition, selector] = key.split('|');
    const groups = new Map();
    for (const fact of facts.values()) {
      if (fact.key !== key) continue;
      for (const box of boxes(fact.combinations, axes)) {
        const target = selector.replaceAll('&', selectorOf(box, axes));
        groups.set(target, [...(groups.get(target) ?? []), `${fact.property}: ${fact.value};`]);
      }
    }
    const rules = [...groups].flatMap(([target, lines]) => {
      if (target !== '&') return block(target, lines);
      if (condition) return lines;
      own.push(...lines);
      return [];
    });
    nested.push(...(condition && rules.length ? [block(condition, rules)] : rules));
  }
  return `/* ${name} */\n${block(`:where(${select})${pseudo}`, [...own, ...nested])}`;
}

// The variables of the theme for each colour scheme, without those that nothing uses.
export function variables(theme, css) {
  const sheets = theme.generateStyleSheets().flatMap((sheet) => Object.entries(sheet));
  const all = new Map(sheets.flatMap(([, values]) => Object.entries(values)));
  const used = new Set();
  const use = (text) => {
    for (const [name] of String(text).matchAll(/--[\w-]+/g)) {
      if (used.has(name)) continue;
      used.add(name);
      for (const [, values] of sheets) if (name in values) use(values[name]);
    }
  };
  use(css);
  // The colours that a project may set
  for (const name of all.keys()) if (/^--mui-palette-(?:[a-z]+-(?:main|light|dark|contrastText)|text-|background-)/.test(name)) use(name);

  return sheets
    .map(([selector, values]) => {
      const lines = Object.entries(values)
        .filter(([name]) => name === 'colorScheme' || used.has(name))
        .map(([name, value]) => `  ${name === 'colorScheme' ? 'color-scheme' : name}: ${value};`);
      const target = selector.includes('.dark') ? ':root.dark' : ':root';
      return lines.length ? `${target} {\n${lines.join('\n')}\n}\n` : '';
    })
    .join('');
}
