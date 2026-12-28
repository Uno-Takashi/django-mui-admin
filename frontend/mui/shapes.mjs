// The pictures inside of Material UI's controls, as shapes for `clip-path`. A picture in a file would need a rule of
// its own in the Content Security Policy of a project with another server for its files.
import { createElement as h } from 'react';
import { renderToStaticMarkup } from 'react-dom/server';
import { Checkbox, Radio } from '@mui/material';
import ExpandMore from '@mui/icons-material/ExpandMore';

const pathsOf = (element) => [...renderToStaticMarkup(element).matchAll(/ d="([^"]+)"/g)].map(([, path]) => path);

export function shapes() {
  const [ring, dot] = pathsOf(h(Radio));
  const all = {
    checkbox: pathsOf(h(Checkbox))[0],
    'checkbox-checked': pathsOf(h(Checkbox, { checked: true, readOnly: true }))[0],
    'checkbox-mixed': pathsOf(h(Checkbox, { indeterminate: true }))[0],
    radio: ring,
    'radio-dot': dot,
    expand: pathsOf(h(ExpandMore))[0],
  };
  return `/* Shapes */\n:root {\n${Object.entries(all).map(([name, path]) => `  --shape-${name}: path("${path}");`).join('\n')}\n}`;
}
