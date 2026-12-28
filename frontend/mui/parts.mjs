// What of the admin looks like which component of Material UI: selectors on one side, components on the other.
import { createElement as h } from 'react';
import {
  Alert, AppBar, Avatar, Breadcrumbs, Button, Chip, DialogActions, DialogContent, DialogContentText, DialogTitle, Divider,
  FormHelperText, IconButton, Link, List, ListItemButton, ListItemIcon, ListSubheader, MenuItem, MenuList, PaginationItem,
  Paper, SvgIcon, Tab, Table, TableBody, TableCell, TableHead, TableRow, Tabs, Toolbar, Typography,
} from '@mui/material';

const without = (...names) => `:not(${names.join(', ')})`;
// The colours, as the attribute `data-variant` names them
const colours = {
  secondary: '[data-variant="secondary"]',
  success: '[data-variant="success"]',
  info: '[data-variant="info"]',
  warning: '[data-variant="warning"]',
  error: '[data-variant="danger"]',
};
const coloured = `:is(${Object.values(colours).join(', ')})`;
const sizes = { small: '.small', medium: ':not(.small, .large)', large: '.large' };

// Buttons of Django's scripts and of parts that do not look like one
const PLAIN = without(
  '.icon-button', '.plain', '[role="menuitem"]', '[role="option"]', '[role="tab"]', '.brand', '.datetimeshortcuts *', '.selector-chooseall', '.selector-clearall',
  '.selector-chooser *', '.calendarbox *', '.clockbox *',
);

export const parts = [
  {
    name: 'SvgIcon',
    select: '.icon',
    element: () => h(SvgIcon),
    slots: ['MuiSvgIcon-root'],
  },
  {
    name: 'Button',
    select: `:is(button, .button, input:is([type="submit"], [type="reset"], [type="button"]))${PLAIN}`,
    axes: {
      variant: { contained: without('.outlined', '.text', '.link'), outlined: '.outlined', text: ':is(.text, .link)' },
      size: sizes,
      color: { primary: `:not(${coloured})`, ...colours },
    },
    element: (look) => h(Button, look, 'Save'),
    slots: ['MuiButton-root'],
  },
  {
    name: 'IconButton',
    select: '.icon-button',
    axes: { size: sizes, color: { default: `:not(${coloured})`, ...colours } },
    element: (look) => h(IconButton, look),
    slots: ['MuiIconButton-root'],
  },
  {
    name: 'Chip',
    select: '.chip',
    axes: {
      look: { default: `:not(${coloured}, [data-variant="primary"], [data-variant="outline"])`, primary: '[data-variant="primary"]', outline: '[data-variant="outline"]', ...colours },
    },
    element: ({ look }) =>
      h(Chip, { label: 'Paid', size: 'small', ...(look === 'outline' ? { variant: 'outlined' } : { color: look }) }),
    slots: ['MuiChip-root', ['MuiChip-label', /^padding/]],
  },
  {
    name: 'Alert',
    select: '[role="alert"]',
    axes: {
      severity: {
        success: colours.success,
        info: `:not(${colours.success}, ${colours.warning}, ${colours.error})`,
        warning: colours.warning,
        error: colours.error,
      },
    },
    element: (look) => h(Alert, look, 'Saved'),
    slots: ['MuiAlert-root'],
    states: { '.MuiAlert-icon': '> .icon' },
  },
  {
    name: 'Alert, icon',
    select: '[role="alert"] > .icon',
    element: () => h(Alert, null, 'Saved'),
    slots: ['MuiAlert-icon'],
  },
  {
    name: 'Alert, message',
    select: '[role="alert"] > :not(.icon)',
    element: () => h(Alert, null, 'Saved'),
    slots: ['MuiAlert-message'],
  },
  {
    name: 'Paper',
    select: ':is(.card, .paper, .filter-panel, #changelist-form, [popover], .calendarbox, .clockbox, .sheet, #command, #action-dialog)',
    axes: {
      elevation: {
        1: ':is(.card, .paper, .filter-panel, #changelist-form)',
        8: ':is([popover], .calendarbox, .clockbox)',
        16: '.sheet',
        24: ':is(#command, #action-dialog)',
      },
    },
    element: ({ elevation }) => h(Paper, { elevation: Number(elevation) }),
    slots: ['MuiPaper-root'],
  },
  {
    name: 'AppBar',
    select: '#header',
    element: () => h(AppBar, { position: 'sticky' }, h(Toolbar)),
    slots: ['MuiAppBar-root'],
  },
  {
    name: 'Tab',
    select: ':is(.page-tabs > a, [role="tab"])',
    element: () => h(Tabs, { value: 0 }, h(Tab, { label: 'One' }), h(Tab, { label: 'Two' })),
    slots: ['MuiTab-root'],
  },
  {
    name: 'Tab, indicator',
    select: ':is(.page-tabs > [aria-current="page"], [role="tab"][aria-selected="true"])',
    pseudo: '::after',
    element: () => h(Tabs, { value: 0 }, h(Tab, { label: 'One' })),
    slots: ['MuiTabs-indicator'],
  },
  {
    name: 'ListSubheader',
    select: ':is(#nav-sidebar h3, .nav-heading, #command [role="heading"])',
    element: () => h(List, null, h(ListSubheader, { disableSticky: true }, 'Shop')),
    slots: ['MuiListSubheader-root'],
  },
  {
    name: 'ListItemButton',
    select: ':is(#nav-sidebar li > a, #nav-sidebar li > details > summary)',
    element: () => h('div', null, h(ListItemButton, { dense: true }, 'Orders'), h(Typography, { variant: 'body2' }, 'Orders')),
    slots: ['MuiListItemButton-root', ['MuiTypography-root', /^(?:font|line|letter)/]],
  },
  {
    name: 'MenuItem',
    select: ':is([role="menuitem"], [role="option"])',
    element: () => h(MenuList, null, h(MenuItem, null, 'Edit')),
    slots: ['MuiMenuItem-root'],
  },
  {
    name: 'ListItemIcon',
    select: ':is(#nav-sidebar :is(a, summary), [role="menuitem"], [role="option"]) > .icon:first-child',
    element: () => h(ListItemIcon),
    slots: [['MuiListItemIcon-root', /^(?!min-width|display)/]],
  },
  {
    name: 'TableRow',
    select: ':is(.table > table > tbody > tr)',
    states: { '.Mui-selected': '.selected', '.MuiTableRow-hover': ':not(.row-sections, .add-row)' },
    element: () => h(Table, null, h(TableBody, null, h(TableRow, { hover: true }))),
    slots: ['MuiTableRow-root'],
  },
  {
    name: 'TableCell',
    select: '.table > table > * > tr > :is(th, td)',
    axes: { part: { head: ':where(thead *)', body: ':not(thead *)' } },
    element: ({ part }) => h(Table, null, h(part === 'head' ? TableHead : TableBody, null, h(TableRow, null, h(TableCell)))),
    slots: ['MuiTableCell-root'],
  },
  {
    name: 'PaginationItem',
    select: '.pages > li > :not(.button)',
    element: () => h(PaginationItem, { page: 1 }),
    slots: ['MuiPaginationItem-root'],
  },
  {
    name: 'Breadcrumbs',
    select: '.breadcrumbs',
    element: () => h(Breadcrumbs, null, 'Home'),
    slots: ['MuiBreadcrumbs-root', 'MuiBreadcrumbs-ol'],
  },
  {
    name: 'Link',
    select: 'a:not([class], [role], nav *, .table > table a, h1 *, h2 *, h3 *, .calendarbox *, .clockbox *, .datetimeshortcuts *)',
    element: () => h(Link, { href: '#' }, 'Edit'),
    slots: [['MuiLink-root', /color|decoration|underline/]],
  },
  {
    name: 'DialogTitle',
    select: 'dialog > header > :is(h1, h2)',
    element: () => h(DialogTitle),
    slots: ['MuiDialogTitle-root'],
  },
  {
    name: 'DialogContent',
    select: '#action-dialog > section',
    element: () => h(DialogContent),
    slots: ['MuiDialogContent-root'],
  },
  {
    name: 'DialogContentText',
    select: '#action-dialog > header > p',
    element: () => h(DialogContentText),
    slots: ['MuiDialogContentText-root'],
  },
  {
    name: 'DialogActions',
    select: '#action-dialog > footer',
    element: () => h(DialogActions, { disableSpacing: true }),
    slots: ['MuiDialogActions-root'],
  },
  {
    name: 'Divider',
    select: 'hr',
    element: () => h(Divider),
    slots: ['MuiDivider-root'],
  },
  {
    name: 'Avatar',
    select: '.avatar',
    element: () => h(Avatar, null, 'A'),
    slots: ['MuiAvatar-root'],
  },
  {
    name: 'FormHelperText',
    select: ':is(.help, .helptext, .field-errors, .errorlist)',
    axes: { error: { true: ':is(.field-errors, .errorlist)', false: ':not(.field-errors, .errorlist)' } },
    element: ({ error }) => h(FormHelperText, { error: error === 'true' }, 'Help'),
    slots: [['MuiFormHelperText-root', /^(?!margin)/]],
  },
  {
    name: 'Typography',
    select: ':is(body, h1, h2, h3:not(#nav-sidebar *), h4, h5, h6, .quiet, .component-title)',
    axes: {
      variant: {
        body2: 'body',
        h5: ':is(h1, .component-title)',
        h6: 'h2',
        subtitle1: 'h3',
        subtitle2: ':is(h4, h5, h6)',
        caption: '.quiet',
      },
    },
    element: ({ variant }) => h(Typography, { variant }, 'Orders'),
    slots: ['MuiTypography-root'],
  },
];
