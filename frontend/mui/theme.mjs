// The theme that everything is taken from: Material UI's default one, in both colour schemes.
import { createTheme, darken, getContrastRatio, lighten } from '@mui/material/styles';

// Material UI accepts text with a contrast of 3 on a filled part; this theme asks for 4.5.
const BLACK = 'rgba(0, 0, 0, 0.87)';
const isReadable = (text, colour) => getContrastRatio(text === BLACK ? darken(colour, 0.87) : text, colour) >= 4.5;
const onColour = (main) => ['#fff', BLACK, '#000'].find((text) => isReadable(text, main));

// Under the pointer a filled part gets the colour `dark`. Where black text could not be read on it, it gets lighter instead.
const readable = (colour) => {
  const contrastText = onColour(colour.main);
  return { ...colour, contrastText, dark: isReadable(contrastText, colour.dark) ? colour.dark : lighten(colour.main, 0.15) };
};

const palette = (mode) => {
  const { palette } = createTheme({ palette: { mode } });
  return Object.fromEntries(
    ['primary', 'secondary', 'error', 'warning', 'info', 'success'].map((name) => [
      name,
      readable(palette[name]),
    ]),
  );
};

export const theme = createTheme({
  // `nativeColor`: the browser computes every colour that follows from another one. So a page can change the accent
  // with a few variables.
  cssVariables: { colorSchemeSelector: 'class', nativeColor: true },
  colorSchemes: { light: { palette: palette('light') }, dark: { palette: palette('dark') } },
});
