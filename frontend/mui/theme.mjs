// The theme that everything is taken from: Material UI's default one, in both colour schemes.
import { createTheme, getContrastRatio } from '@mui/material/styles';

// Material UI accepts text with a contrast of 3 on a filled part; this theme asks for 4.5.
const onColour = (main) => ['#fff', 'rgba(0, 0, 0, 0.87)', '#000'].find((text) => getContrastRatio(text, main) >= 4.5);

const palette = (mode) => {
  const { palette } = createTheme({ palette: { mode } });
  return Object.fromEntries(
    ['primary', 'secondary', 'error', 'warning', 'info', 'success'].map((name) => [
      name,
      { ...palette[name], contrastText: onColour(palette[name].main) },
    ]),
  );
};

export const theme = createTheme({
  // `nativeColor`: the browser computes every colour that follows from another one. So a page can change the accent
  // with a few variables.
  cssVariables: { colorSchemeSelector: 'class', nativeColor: true },
  colorSchemes: { light: { palette: palette('light') }, dark: { palette: palette('dark') } },
});
