const THEME_KEY = 'theme';

const THEMES = ['system', 'light', 'dark'];

function systemThemeListener(event: MediaQueryListEvent) {
  const isDark = event.matches;
  if (isDark) {
    document.documentElement.classList.add('dark');
  } else {
    document.documentElement.classList.remove('dark');
  }
}

function setSystemTheme() {
  if (!window.matchMedia) {
    document.documentElement.classList.remove('dark');
    return;
  }
  const mediaQueryList = window.matchMedia('(prefers-color-scheme: dark)');
  const isDark = mediaQueryList.matches;
  if (isDark) {
    document.documentElement.classList.add('dark');
  } else {
    document.documentElement.classList.remove('dark');
  }
  mediaQueryList.addEventListener('change', systemThemeListener);
}

function removeSystemThemeListener() {
  if (!window.matchMedia) {
    return;
  }
  const mediaQueryList = window.matchMedia('(prefers-color-scheme: dark)');
  mediaQueryList.removeEventListener('change', systemThemeListener);
}

export function themeInitializer() {
  setTheme(getTheme());
}

export function setTheme(theme: string) {
  if (!THEMES.includes(theme) || theme === 'system') {
    setSystemTheme();
    localStorage.setItem(THEME_KEY, 'system');
    return;
  }
  removeSystemThemeListener();
  localStorage.setItem(THEME_KEY, theme);

  if (theme === 'dark') {
    document.documentElement.classList.add('dark');
  } else {
    document.documentElement.classList.remove('dark');
  }
}

export function getTheme(): 'system' | 'light' | 'dark' {
  const storedTheme = localStorage.getItem(THEME_KEY);
  if (!storedTheme || !THEMES.includes(storedTheme)) {
    setTheme('system');
    return 'system';
  }
  return storedTheme as 'system' | 'light' | 'dark';
}
