import { describe, expect, it, vi } from 'vitest';

vi.mock('../api.js', () => ({ resource: () => ({ subscribe: (fn) => (fn({ data: null }), () => {}) }) }));
const { garlandWire, pixelLine } = await import('./season.js');
const { KINGS, SPRITES, kingPalette, toRects } = await import('./sprites.js');

describe('sprites pixel art', () => {
  for (const [name, sp] of Object.entries(SPRITES)) {
    it(`${name}: fotogramas del mismo tamaño y todos los colores en la paleta`, () => {
      const palettes = name === 'camel' ? KINGS.map(kingPalette) : [sp.palette];
      for (const rows of sp.frames) {
        expect(rows).toHaveLength(sp.h);
        for (const row of rows) expect(row).toHaveLength(sp.w);
        const used = new Set(rows.join('').replaceAll('.', ''));
        for (const pal of palettes) for (const ch of used) expect(pal[ch], `${name}: falta el color «${ch}»`).toBeTruthy();
      }
    });
  }

  it('toRects une los píxeles iguales seguidos', () => {
    expect(toRects(['.AAB'], { A: 'red', B: 'blue' })).toEqual([
      { x: 1, y: 0, w: 2, fill: 'red' },
      { x: 3, y: 0, w: 1, fill: 'blue' },
    ]);
  });
});

describe('dibujo', () => {
  it('pixelLine va de punto a punto sin huecos', () => {
    const line = pixelLine(0, 0, 4, 2);
    expect(line[0]).toEqual([0, 0]);
    expect(line.at(-1)).toEqual([4, 2]);
    for (let i = 1; i < line.length; i++) {
      expect(Math.abs(line[i][0] - line[i - 1][0])).toBeLessThanOrEqual(1);
      expect(Math.abs(line[i][1] - line[i - 1][1])).toBeLessThanOrEqual(1);
    }
  });

  it('la guirnalda cuelga entre ganchos', () => {
    const wire = garlandWire(52, 26, 4);
    expect(wire[0]).toBe(1);
    expect(wire[13]).toBe(5); // el punto más bajo, a mitad de tramo
    expect(wire[26]).toBe(1);
  });
});
