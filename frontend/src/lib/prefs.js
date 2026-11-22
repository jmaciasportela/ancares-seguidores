/**
 * Preferencias de cada familia: se guardan solo en este móvil (localStorage) y
 * nunca se envían al servidor. Sin cuentas ni registros.
 *
 * - theme: 'auto' (lo que diga el sistema) | 'light' | 'dark'
 * - contrast: 'auto' (lo que diga el sistema) | 'high' | 'normal'
 * - cats: ids de «Mis categorías», o null para ver todas
 */
import { writable } from 'svelte/store';

const KEY = 'ancares:prefs';
const DEFAULTS = { theme: 'auto', contrast: 'auto', cats: null, catsHint: true };
const THEMES = ['auto', 'light', 'dark'];
const CONTRASTS = ['auto', 'high', 'normal'];

export function sanitize(raw) {
  const p = { ...DEFAULTS, ...(raw && typeof raw === 'object' ? raw : {}) };
  if (!THEMES.includes(p.theme)) p.theme = 'auto';
  if (!CONTRASTS.includes(p.contrast)) p.contrast = 'auto';
  p.cats = Array.isArray(p.cats) ? p.cats.filter((x) => Number.isInteger(x)) : null;
  if (p.cats && !p.cats.length) p.cats = null;
  p.catsHint = p.catsHint !== false;
  return p;
}

function load() {
  try {
    return sanitize(JSON.parse(localStorage.getItem(KEY) || 'null'));
  } catch {
    return { ...DEFAULTS };
  }
}

/** Atributos en <html> que leen los estilos (app.css): data-theme y data-contrast. */
export function applyTheme(p, root = document.documentElement) {
  if (p.theme === 'auto') delete root.dataset.theme;
  else root.dataset.theme = p.theme;
  if (p.contrast === 'auto') delete root.dataset.contrast;
  else root.dataset.contrast = p.contrast;
}

export const prefs = writable(load());

prefs.subscribe((p) => {
  if (typeof document === 'undefined') return;
  applyTheme(p);
  try {
    localStorage.setItem(KEY, JSON.stringify(p));
  } catch {
    /* modo privado o almacenamiento lleno: se aplica igual en esta sesión */
  }
});

export const setPref = (patch) => prefs.update((p) => sanitize({ ...p, ...patch }));

/** Categorías que se ven en Inicio: las elegidas (en el orden de la app) o todas. */
export function visibleCategories(categories, cats) {
  if (!cats) return categories;
  const mine = categories.filter((c) => cats.includes(c.id));
  return mine.length ? mine : categories; // si las elegidas ya no existen, todas
}

/** ¿Pide el sistema más contraste? (para mostrar el interruptor como activado en modo automático) */
export const systemWantsContrast = () =>
  typeof matchMedia !== 'undefined' && matchMedia('(prefers-contrast: more)').matches;
