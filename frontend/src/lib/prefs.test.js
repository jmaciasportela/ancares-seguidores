import { describe, expect, it } from 'vitest';
import { applyTheme, sanitize, visibleCategories } from './prefs.js';

describe('preferencias guardadas en el móvil', () => {
  it('descarta valores raros o de versiones antiguas', () => {
    expect(sanitize(null)).toEqual({ theme: 'auto', contrast: 'auto', cats: null, catsHint: true });
    expect(sanitize({ theme: 'rosa', contrast: 9, cats: ['x', 3, 2.5], catsHint: false })).toEqual({
      theme: 'auto', contrast: 'auto', cats: [3], catsHint: false,
    });
    expect(sanitize({ cats: [] }).cats).toBeNull(); // ninguna elegida = todas
  });

  it('Mis categorías: solo las elegidas, en el orden de la app, o todas si ya no existen', () => {
    const cats = [{ id: 1 }, { id: 2 }, { id: 3 }];
    expect(visibleCategories(cats, null)).toBe(cats);
    expect(visibleCategories(cats, [3, 1]).map((c) => c.id)).toEqual([1, 3]);
    expect(visibleCategories(cats, [99])).toBe(cats);
  });

  it('el tema y el contraste se aplican como atributos de <html>', () => {
    const root = { dataset: {} };
    applyTheme({ theme: 'dark', contrast: 'high' }, root);
    expect(root.dataset).toEqual({ theme: 'dark', contrast: 'high' });
    applyTheme({ theme: 'auto', contrast: 'auto' }, root);
    expect(root.dataset).toEqual({});
  });
});
