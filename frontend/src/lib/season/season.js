/**
 * Decoración de temporada que activa el admin para todo el mundo: 'christmas'
 * (Papá Noel, nieve y luces), 'kings' (los Reyes Magos y la estrella) o null.
 * Llega con /api/home, así que también funciona con los datos guardados.
 */
import { derived } from 'svelte/store';
import { resource } from '../api.js';

export const season = derived(resource('/api/home'), ($h) => $h.data?.season ?? null);

/** Páginas con decoración: nunca en el Marcador, el visor en directo ni la administración. */
export const DECORATED = ['home', 'categories', 'category', 'club'];

export const GREETING = { christmas: '¡Feliz Navidad!', kings: '¡Felices Reyes!' };

/** Línea de píxeles entre dos puntos (Bresenham): para las riendas. */
export function pixelLine(x0, y0, x1, y1) {
  const out = [];
  const dx = Math.abs(x1 - x0);
  const dy = -Math.abs(y1 - y0);
  const sx = x0 < x1 ? 1 : -1;
  const sy = y0 < y1 ? 1 : -1;
  let err = dx + dy;
  for (;;) {
    out.push([x0, y0]);
    if (x0 === x1 && y0 === y1) return out;
    const e2 = 2 * err;
    if (e2 >= dy) {
      err += dy;
      x0 += sx;
    }
    if (e2 <= dx) {
      err += dx;
      y0 += sy;
    }
  }
}

/** Alambre de la guirnalda: cuelga entre ganchos cada `span` píxeles (y de cada x). */
export function garlandWire(width, span = 24, sag = 4) {
  return Array.from({ length: width }, (_, x) => {
    const t = (x % span) / span;
    return Math.round(1 + sag * 4 * t * (1 - t));
  });
}
