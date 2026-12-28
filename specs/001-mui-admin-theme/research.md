# Research: Material UI theme for the Django admin

Facts were read from the released packages on 2026-12-28: Django 5.2.9 and 6.1.4, @mui/material 9.6.0,
@mui/icons-material 9.6.0, @emotion/cache 11.14.0.

## R1. Clean Architecture for an admin theme

**Decision**: yes, in a light form. Three layers with an enforced direction, and a Django edge that stays idiomatic.

**Rationale**: an admin theme is mostly templates and CSS, and `ModelAdmin` *is* the framework: hiding it behind
interfaces would add code without a second implementation ever existing. But the parts that go wrong in themes are pure
rules: which navigation item is current, what a user may see, how a colour scale becomes tokens, how actions are
grouped. Those have no reason to know Django, and are quick to test in isolation.

**Alternatives considered**: full ports and adapters around the ORM, forms and templates (rejected: a large surface that
only mirrors Django); no layers (rejected: settings, permissions, URL matching and search would end up in the admin
site, and each rule would need a request to be tested).

## R2. Which versions

**Decision**: Django 5.2, 6.0, 6.1; Python 3.10 to 3.15 and PyPy 3.11; tests on Linux. No upper limits.

**Rationale**: every Python that these releases support themselves: 5.2 from 3.10, the others from 3.12. 5.2 is the only
older release with security support. An upper limit in a library keeps projects from updating, and the resolver would
choose an old version of the package instead of reporting the conflict.

## R3. What changed in the admin between 5.2 and 6.1

| Change | Consequence |
|---|---|
| `{% csp_nonce_attr %}` is built in, `Media.render(attrs=...)` exists | Our own `{% nonce %}` and `{% media_with_nonce %}` tags, the same on every version |
| `InclusionAdminNode` takes a new first argument | We do not subclass it |
| Actions on the change form (`{% change_form_admin_actions %}`) | Rendered when the view supplies `action_form` |
| `admin_filters` (`to_object_display_value`, `truncated_unordered_list`) | Equivalents in our tag library |
| Breadcrumbs became `<ol>`, `coltype` and the title area moved | Our templates own the layout; both breadcrumb forms are styled |
| Pagination and calendars use new markup (`dialog`, `button`) | The CSS targets both forms |

## R4. Styling widgets of admin classes that do not use the theme

**Decision**: leave the widgets alone. Only the template of radio buttons and checkboxes is replaced, while the template
of the form renders.

**Rationale**: our stylesheet styles the elements themselves, so Django's own fields already fit, in any admin class and on
pages of other apps. A text field of Material UI is a tree of six elements, which Django's fields do not have. Django puts
each choice into a `div` of its own with its label beside it; ours are rows of labels.

## R5. Column display

**Decision**: the `display` decorator returns finished, escaped HTML instead of setting attributes a custom list renderer
reads.

**Rationale**: Django's own `result_list` and read-only fields then work unchanged on every version.

## R6. Material UI's look without React

Material UI is a library of React components. Its styles are JavaScript that Emotion turns into rules while a page runs:
there is no stylesheet to take, and `<style>` elements at run time need a weaker Content Security Policy. Three ways
were built far enough to measure them.

| | 1. Render every component, keep Emotion's rules | 2. Write CSS against Material UI's variables | 3. Take the rules apart, write only the fields |
|---|---|---|---|
| Look | Exact, but only with the elements of React: a text field needs six, Django has one | As good as the eye that wrote it | Exact for parts of one element, checked by pictures for the others |
| Size | 218 kB (13 kB compressed) for 31 examples: one full set of rules for each combination of variant, size and colour | Small | 25 kB (3.6 kB compressed) for 30 components in all combinations |
| Update of Material UI | A new file with other class names; what changed cannot be read | Nothing happens; somebody has to notice | The generated file changes, and the diff shows which value |
| Django's own markup | Needs new templates for every widget | Fits | Fits: the rules are written for selectors, not for classes |

**Decision**: the third. `frontend/mui/extract.mjs` renders the real components on the server side of React, for each
combination of their options, and reads the rules that Emotion makes. It keeps one value for each property, finds what all
combinations share and what belongs to one variant, one size or one colour, and writes that for the selectors of this
theme (`frontend/src/generated/mui.css`). Left and right become start and end, and states that React keeps in classes become
attributes and pseudo-classes. `frontend/mui/parts.mjs` is the list of the parts.

Text fields, selects, check boxes, radio buttons, switches and sliders are written by hand (`frontend/src/controls.css`), with
the values of Material UI. The shapes of check boxes and radio buttons come from its icons (`frontend/mui/shapes.mjs`).

**Check**: `frontend/mui/looks.mjs` puts 31 real components and the same parts of the theme on two pages.
`tests/e2e/test_looks.py` compares their pictures in light and dark, in three browsers. It counts what is drawn, not the empty space
around it. 22 parts look the same, two differ in less than 0.5 percent (slider, progress bar), and up to seven kinds of fields
in 3 to 12 percent, at the edges of lines and small letters: the label of a field is scaled down by a transform there and set
in a smaller size here. The same test hides icons, texts, fields and round corners to see that it notices.

**Where the theme differs on purpose**

| | Material UI | Here | Reason |
|---|---|---|---|
| Text on filled parts | A contrast of 3 is enough | 4.5 | WCAG AA |
| Outlined and text buttons for warnings and hints | The main colour | The colour of the text in alerts | The main colour has 3.1 on white |
| Text in empty and disabled fields | Black with 42 and 38 percent | The secondary text colour | It carries meaning |
| Red under the pointer and in dialogs, in dark mode | The main colour | The colour of the text in alerts | The main colour has less than 4.5 there |
| Filled parts under the pointer | The dark tone | A lighter one if the text on it is black | It would have 2.7 |
| Focus | A pulsing ripple | A ring | Needs no script, and stays in forced colours |
| Lines of the table | 53 pixels | 52 | The data grid's rows |

**Licences**: Material UI is MIT, and so is what is taken from it. Its icons are Google's Material Icons (Apache 2.0), Roboto is
under the SIL Open Font License. `THIRD_PARTY_NOTICES.md` contains all of them.

## R7. Delivering CSS

**Decision**: one minified file in three cascade layers: a small reset, the rules from Material UI, the theme. The rules from
Material UI have no specificity (`:where()`), so every rule of the theme can change them. A theme from settings is served as a
small versioned stylesheet by the admin site.

**Rationale**: no Node.js for users; no inline `<style>`, so a strict policy works. The reset leaves out elements in `.contents`,
where text of a project keeps its spaces.

## R8. JavaScript

**Decision**: one own file; no React, no Alpine.js, no HTMX. Menus use the Popover API, dialogs are `<dialog>` opened by
`commandfor`, tabs follow the pattern of the ARIA Authoring Practices.

**Rationale**: the browser does most of the work: focus, Escape and the top layer. Alpine's standard build evaluates strings,
which needs `unsafe-eval`. Conditional fields have expressions in the same style, read by a small parser that never evaluates
code.

**Ripple**: a circle that a script adds and moves with the Web Animations API, which a strict policy allows. Without a
pointer, and with reduced motion, there is none.

## R9. The page scrolls, not the main area

**Decision**: header, drawer and content are areas of a grid; the page scrolls, and header and drawer keep their place with
`position: sticky`. On narrow screens the drawer lies over the page.

**Rationale**: when only the `main` element scrolls, a long list prints only its first page, a phone never hides its address
bar, and the browser does not restore the position when going back.

## R10. Icons

**Decision**: inline SVG from a data file with the icons of `@mui/icons-material`, filled and outlined. A name is found in both
spellings, `MenuBook` and `menu_book`. An unknown name becomes a circle and a warning of `check`.

**Rationale**: it is what Material UI does. A page carries only the icons it shows, and nothing jumps while a font loads. The
data file has 1.2 MB on the server and 0 in the browser. The rounded, sharp and two-tone styles would add three times as much.

**Alternatives considered**: the font Material Symbols (rejected: another drawing than Material UI's, and 460 kB for each
visitor); a sprite (rejected: one more request for all icons).

## R11. Fields

**Decision**: outlined fields of the small size with the label on the frame, always small. No label that moves.

**Rationale**: it is the look of Material UI's `TextField` with a value. A label that moves into the field looks like a value.
Django writes the label before the field, so it can stand on the frame without another element: it covers the line with the
colour of the paper below. Fields that are groups keep an ordinary label above them.

## R12. Colours

**Decision**: Material UI's own variables, with the names of its `cssVariables`. It is asked for `nativeColor`, so that the
browser derives the other colours, such as the tint of a selected row, with relative colours. An accent then is eight
values: main, light, dark and the text on it, for each scheme. Python chooses them from a scale of Material UI's colours, or
computes them from one colour.

**Rationale**: the steps are those of Material UI's default theme (700, 400 and 800 in light, 200, 50 and 400 in dark). In
light the first of 700, 800 and 900 with a contrast of 4.5 on the page is taken, and a darker tone of the hue if there is none, as
for yellow. So text is readable whatever the accent is, and blue gives exactly Material UI's default theme.

**Consequence**: relative colours need Chrome 119, Firefox 128 or Safari 18.

## R13. The name

"MUI" and "Material UI" name the project whose look this is. The project publishes no rules for the use of its name in other
packages; only the terms of its store forbid it in domain names and accounts of social media. The README says that the two
projects are not connected.

[MUI CSS](https://www.muicss.com/) is another project and has nothing to do with this one.
