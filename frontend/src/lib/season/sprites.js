/**
 * Ilustraciones pixel art de Navidad y Reyes.
 *
 * Cada sprite se dibuja por capas sobre una cuadrícula con `draw()`: cada letra es
 * un color de su paleta y el punto es transparente. Lo que se pinta después tapa
 * lo de antes, como en un programa de dibujo. `frames` son los fotogramas de la
 * animación (p. ej. las patas al andar).
 */

/** Lienzo w×h: put(fila, columna, 'texto') pinta (los espacios no tocan nada). */
export function draw(w, h, paint) {
  const grid = Array.from({ length: h }, () => Array(w).fill('.'));
  const put = (r, c, s) => {
    for (let i = 0; i < s.length; i++) {
      const ch = s[i];
      if (ch !== ' ' && r >= 0 && r < h && c + i >= 0 && c + i < w) grid[r][c + i] = ch;
    }
  };
  paint(put);
  return grid.map((row) => row.join(''));
}

/** Rectángulos SVG de un fotograma (une las celdas iguales seguidas de cada fila). */
export function toRects(rows, palette) {
  const out = [];
  rows.forEach((row, y) => {
    let x = 0;
    while (x < row.length) {
      const ch = row[x];
      let end = x + 1;
      while (end < row.length && row[end] === ch) end++;
      if (ch !== '.' && palette[ch]) out.push({ x, y, w: end - x, fill: palette[ch] });
      x = end;
    }
  });
  return out;
}

const OUT = '#2b1720'; // contorno: casi negro, cálido

// --- Papá Noel en su trineo -------------------------------------------------------

const SANTA_PALETTE = {
  K: OUT,
  R: '#e23a45',
  r: '#a91f32',
  W: '#ffffff',
  w: '#cfd8e6',
  S: '#f8cba6',
  c: '#f08f8f',
  E: OUT,
  B: '#2b1720',
  G: '#f7c948',
  g: '#c98d1f',
  P: '#b07a42',
  p: '#7d5129',
  L: '#38b357',
  l: '#23803c',
  U: '#4d93e8',
  u: '#2f66b5',
  M: '#2f9e4a',
};

function santaSleigh() {
  return draw(36, 23, (put) => {
    // Saco de regalos (detrás)
    put(3, 8, 'KKKKK');
    put(4, 8, 'KLGLK');
    put(5, 8, 'KGGGK');
    put(6, 8, 'KlGlK');
    put(5, 2, 'KKKKKK');
    put(6, 2, 'KUUWuK');
    put(7, 2, 'KWWWWK');
    put(8, 2, 'KUUWuK');
    put(8, 1, 'KKKKKKKKKKKK');
    put(9, 0, 'KPPPPPPPPPPPK');
    put(10, 0, 'KPpPPPPPPPPPK');
    put(11, 0, 'KPpPPPPPPPPPK');
    put(12, 0, 'KPppPPPPPPPpK');
    put(13, 0, 'KPppPPPPPPppK');
    put(14, 1, 'KpppPPPPpppK');
    // Cuerpo (abrigo rojo y cinturón)
    put(10, 12, 'KRRRRRRRRRRRRRRK');
    put(11, 11, 'KRRRRRRRRRRRRRRRRK');
    put(12, 11, 'KRRRRRRRRRRRRRRRRK');
    put(13, 11, 'KrRRRRRRRRRRRRRRRK');
    put(14, 11, 'KBBBBBBBGGGBBBBBBK');
    put(15, 11, 'KrrrrrrrGBGrrrrrrK');
    // Brazo hacia delante, con la manopla sujetando las riendas
    put(11, 25, 'KRRRRK');
    put(12, 25, 'KRRRRRKK');
    put(13, 26, 'KWWWKMMK');
    put(14, 30, 'KMMK');
    put(15, 31, 'KK');
    // Gorro con pompón
    put(0, 10, 'KKK');
    put(1, 9, 'KWWWK');
    put(2, 9, 'KWWwK');
    put(3, 10, 'KKK');
    put(1, 17, 'KKKKK');
    put(2, 13, 'KKKKRRRRRK');
    put(3, 13, 'KRRRRRRRRRK');
    put(4, 13, 'KRRRRRRRRRRK');
    put(5, 14, 'KrRRRRRRRRK');
    put(2, 12, 'KK');
    // Banda de piel del gorro
    put(6, 13, 'KWWWWWWWWWWWK');
    put(7, 13, 'KwWWWWWWWWWwK');
    // Cara
    put(8, 14, 'KSSSSSSESSK');
    put(9, 14, 'KSSSSSScSSSK');
    // Barba y bigote
    put(10, 13, 'KWWWWSSWWWWWK');
    put(11, 13, 'KWWWWWWWWWWWWK');
    put(12, 14, 'KwWWWWWWWWWK');
    put(13, 15, 'KwWWWWWWwK');
    put(14, 17, 'KwwwK');
    // Trineo (delante)
    put(15, 0, 'KKKKKKKKKKK');
    put(15, 29, 'KKK');
    put(16, 0, 'KGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGK');
    put(17, 0, 'KRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRK');
    put(18, 1, 'KRRRRGGRRRRRRRRRRRRRRRRRRRRRRRRK');
    put(19, 2, 'KrRRRRGRRRRRRRRRRRRRRRRRRRRRRK');
    put(20, 3, 'KKrrrrrrrrrrrrrrrrrrrrrrrrKK');
    // Curva delantera del trineo
    put(12, 32, 'KKK');
    put(13, 31, 'KRGK');
    put(14, 32, 'KRK');
    put(15, 32, 'KRK');
    put(16, 33, 'K');
    // Patines
    put(21, 6, 'KgK');
    put(21, 24, 'KgK');
    put(22, 0, 'KGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGK');
    put(21, 33, 'KGK');
    put(20, 34, 'KK');
  });
}

// --- Reno (con la nariz roja) ----------------------------------------------------------

const DEER_PALETTE = {
  K: OUT,
  B: '#a8703f',
  D: '#77482a',
  T: '#ead0a6',
  A: '#d9b37c',
  N: '#ff3b4a',
  n: '#ffb3b8',
  E: OUT,
  C: '#e23a45',
  G: '#f7c948',
};

function reindeer(legs) {
  return draw(25, 19, (put) => {
    // Cornamenta
    put(0, 15, 'A A   A');
    put(1, 15, 'AAA  AA');
    put(2, 16, 'AA AA');
    put(3, 17, 'AAA');
    // Cabeza
    put(4, 16, 'KKKKK');
    put(5, 14, 'KDKBBBBK');
    put(6, 15, 'KBBBBEBKK');
    put(7, 15, 'KBBBBBBTTK');
    put(8, 15, 'KBBBBBBTTnN');
    put(9, 15, 'KBBBBKKKKN');
    // Collar con cascabel
    put(10, 14, 'KCCCGCCK');
    // Cuerpo
    put(8, 4, 'KKKKKKKKKKK');
    put(9, 3, 'KBBBBBBBBBBBK');
    put(10, 2, 'KBBBBBBBBBBBBK');
    put(11, 2, 'KBBBBBBBBBBBBBBBK');
    put(12, 2, 'KDBBBBBBBBBBBBBBK');
    put(13, 2, 'KDBTTTTTTTTTTBBK');
    put(14, 3, 'KDDTTTTTTTTDDK');
    put(15, 4, 'KKKKKKKKKKKK');
    // Cola
    put(8, 1, 'KK');
    put(9, 0, 'KTK');
    legs(put);
  });
}

// Galope en el aire: patas estiradas y recogidas
const legsOut = (put) => {
  put(15, 13, 'KBK');
  put(16, 14, 'KBK');
  put(17, 15, 'KDK');
  put(18, 16, 'KK');
  put(15, 11, 'KBK');
  put(16, 11, 'KBK');
  put(17, 12, 'KK');
  put(15, 5, 'KDK');
  put(16, 4, 'KDK');
  put(17, 3, 'KDK');
  put(18, 2, 'KK');
  put(15, 7, 'KBK');
  put(16, 7, 'KK');
};
const legsIn = (put) => {
  put(15, 12, 'KBBK');
  put(16, 13, 'KBBK');
  put(17, 14, 'KK');
  put(15, 4, 'KDDK');
  put(16, 5, 'KDDK');
  put(17, 6, 'KK');
};

// --- Reyes Magos en camello ----------------------------------------------------------

const CAMEL = {
  K: OUT,
  C: '#dcae70',
  c: '#b3814a',
  S: '#f8cba6',
  E: OUT,
  G: '#f7c948',
  g: '#c98d1f',
  W: '#ffffff',
  R: '#e23a45',
  J: '#4d93e8', // joya de la corona
};

/** Los tres reyes: misma figura con otros colores (manto, capa, piel, barba). */
export const KINGS = [
  { name: 'Melchor', O: '#8e44ad', o: '#5e2a78', H: '#ffffff', h: '#cfd8e6', S: '#f8cba6', T: '#e23a45' },
  { name: 'Gaspar', O: '#2f9e4a', o: '#1f6e33', H: '#c77a32', h: '#9a5a22', S: '#f8cba6', T: '#f7c948' },
  { name: 'Baltasar', O: '#e0702a', o: '#a84b17', H: '#2b1720', h: '#2b1720', S: '#8a5432', T: '#4d93e8' },
];

function camelKing(step) {
  return draw(32, 33, (put) => {
    // Corona
    put(0, 10, 'G G G');
    put(1, 10, 'GGJGG');
    put(2, 9, 'KGGGGGK');
    // Cabeza (mira a la derecha) y barba
    put(3, 9, 'KSSSSSK');
    put(4, 9, 'KSSSESK');
    put(5, 9, 'KHSSSSK');
    put(6, 9, 'KHHHHHK');
    put(7, 10, 'KhHHK');
    // Manto y capa al viento
    put(7, 6, 'KoK');
    put(8, 5, 'KooKOOOOOK');
    put(9, 4, 'KoooKOOOOOOK');
    put(10, 4, 'KoooKOOOOOOSK');
    put(11, 3, 'KooooKOOOOKGGK');
    put(12, 3, 'KooooKOOOOKggK');
    put(13, 4, 'KoooKOOOOOKK');
    // Manta de la montura con flecos
    put(14, 5, 'KTTTTTTTTTK');
    put(15, 5, 'KGTGTGTGTGK');
    // Camello: joroba, cuerpo, cuello y cabeza
    put(13, 3, 'KK');
    put(14, 2, 'KCK');
    put(15, 1, 'KCCK');
    put(13, 15, 'KK');
    put(14, 15, 'KCK');
    put(15, 15, 'KCCK');
    put(16, 1, 'KCCCCCCCCCCCCCCCCCK');
    put(17, 1, 'KCCCCCCCCCCCCCCCCCCK');
    put(18, 1, 'KcCCCCCCCCCCCCCCCCCK');
    put(19, 2, 'KccCCCCCCCCCCCCCccK');
    put(20, 3, 'KKccccccccccccccKK');
    put(16, 0, 'K');
    put(17, 0, 'KcK');
    put(18, 0, 'K');
    // Cuello hacia delante y arriba, y cabeza con el hocico a la derecha
    put(17, 18, 'KCCK');
    put(16, 19, 'KCCCK');
    put(15, 20, 'KCCCK');
    put(14, 21, 'KCCCK');
    put(13, 22, 'KCCCK');
    put(12, 22, 'KCCCK');
    put(11, 22, 'KCCCCKKK');
    put(10, 22, 'KCCCCCCcK');
    put(9, 22, 'KCCCECCCcK');
    put(8, 23, 'KCCCCCCK');
    put(7, 23, 'KcKKKKK');
    put(6, 23, 'KK');
    // Patas largas: zancada y paso (las del fondo, más oscuras)
    const leg = (top, from, to, near) => {
      for (let r = 21; r < 31; r++) {
        const x = Math.round(from + ((to - from) * (r - 21)) / 9);
        put(r, x, near ? 'KCK' : 'KcK');
      }
      put(31, Math.round(to) - 1, 'KKKKK');
    };
    if (step === 0) {
      leg(21, 5, 3, false);
      leg(21, 14, 12, false);
      leg(21, 9, 11, true);
      leg(21, 18, 20, true);
    } else {
      leg(21, 5, 6, false);
      leg(21, 14, 15, false);
      leg(21, 9, 9, true);
      leg(21, 18, 18, true);
    }
  });
}

// --- Estrella de Oriente ------------------------------------------------------------------

const STAR_PALETTE = { G: '#ffd84a', g: '#f2a516', W: '#fffbe6', Y: '#fff0a8' };

function star(big) {
  return draw(15, 15, (put) => {
    put(7, 0, big ? 'Y     Y       ' : '');
    put(0, 7, 'Y');
    put(1, 7, 'G');
    put(2, 6, 'YGY');
    put(3, 6, 'GWG');
    put(4, 5, 'YGWGY');
    put(5, 3, 'YGGGWGGGY');
    put(6, 1, 'YGGGGWWWGGGGY');
    put(7, 0, 'GGWWWWWWWWWWWGG');
    put(8, 1, 'YGGGGWWWGGGGY');
    put(9, 3, 'YGGGWGGGY');
    put(10, 5, 'YGWGY');
    put(11, 6, 'GWG');
    put(12, 6, 'YGY');
    put(13, 7, 'G');
    put(14, 7, 'Y');
    if (big) {
      put(2, 2, 'Y');
      put(2, 12, 'Y');
      put(12, 2, 'Y');
      put(12, 12, 'Y');
    } else {
      put(7, 0, 'Y');
      put(7, 14, 'Y');
    }
  });
}

// --- Gorro de Papá Noel y corona para el escudo -----------------------------------------

function santaHat() {
  return draw(20, 14, (put) => {
    put(0, 1, 'KKK');
    put(1, 0, 'KWWWK');
    put(2, 0, 'KWWwK');
    put(3, 1, 'KKKK');
    put(2, 4, 'KKKRRK');
    put(3, 4, 'KRRRRRK');
    put(1, 8, 'KKKK');
    put(2, 9, 'RRRK');
    put(3, 9, 'RRRRK');
    put(4, 4, 'KRRRRRRRRRK');
    put(5, 4, 'KRRRRRRRRRRK');
    put(6, 3, 'KrRRRRRRRRRRK');
    put(7, 3, 'KrrRRRRRRRRRRK');
    put(8, 2, 'KKKKKKKKKKKKKKK');
    put(9, 1, 'KWWWWWWWWWWWWWWK');
    put(10, 1, 'KWWWWWWWWWWWWWWWK');
    put(11, 1, 'KwWWWWWWWWWWWWWwK');
    put(12, 2, 'KKKKKKKKKKKKKKK');
  });
}

function crown() {
  return draw(17, 11, (put) => {
    put(0, 1, 'K       K       K'.slice(0, 16));
    put(0, 1, 'K');
    put(0, 8, 'K');
    put(0, 15, 'K');
    put(1, 0, 'KGK    KGK    KGK');
    put(2, 0, 'KGGK  KGGGK  KGGK');
    put(3, 0, 'KGGGKKGGGGGKKGGGK');
    put(4, 0, 'KGGGGGGGGGGGGGGGK');
    put(5, 0, 'KGgGGGRGGGUGGGgGK'.replace('U', 'J'));
    put(6, 0, 'KGgGGRRRGJJJGGgGK');
    put(7, 0, 'KGgGGGRGGGJGGGgGK');
    put(8, 0, 'KggggggggggggggggK'.slice(0, 17));
    put(9, 0, 'KKKKKKKKKKKKKKKKK');
  });
}

// --- Regalo que suelta Papá Noel y estrellitas de la guirnalda de Reyes ---------------

function gift() {
  return draw(11, 11, (put) => {
    put(0, 2, 'KK   KK');
    put(1, 1, 'KGGK KGGK');
    put(2, 2, 'KKGKGKK');
    put(3, 0, 'KKKKKKKKKKK');
    put(4, 0, 'KRRRRGRRRRK');
    put(5, 0, 'KRRRRGRRRRK');
    put(6, 0, 'KGGGGGGGGGK');
    put(7, 0, 'KRRRRGRRRRK');
    put(8, 0, 'KrRRRGRRRrK');
    put(9, 0, 'KrrrrgrrrrK');
    put(10, 0, 'KKKKKKKKKKK');
  });
}

function twinkle() {
  return draw(5, 5, (put) => {
    put(0, 2, 'G');
    put(1, 1, 'GWG');
    put(2, 0, 'GWWWG');
    put(3, 1, 'GWG');
    put(4, 2, 'G');
  });
}

const HAT_PALETTE = { K: OUT, R: '#e23a45', r: '#a91f32', W: '#ffffff', w: '#cfd8e6' };
const CROWN_PALETTE = { K: OUT, G: '#f7c948', g: '#c98d1f', R: '#e23a45', J: '#4d93e8' };

const sprite = (palette, frames) => ({ w: frames[0][0].length, h: frames[0].length, palette, frames });

export const SPRITES = {
  sleigh: sprite(SANTA_PALETTE, [santaSleigh()]),
  reindeer: sprite(DEER_PALETTE, [reindeer(legsOut), reindeer(legsIn)]),
  camel: sprite(CAMEL, [camelKing(0), camelKing(1)]),
  star: sprite(STAR_PALETTE, [star(true), star(false)]),
  hat: sprite(HAT_PALETTE, [santaHat()]),
  crown: sprite(CROWN_PALETTE, [crown()]),
  gift: sprite({ K: OUT, R: '#e23a45', r: '#a91f32', G: '#f7c948', g: '#c98d1f' }, [gift()]),
  twinkle: sprite({ G: '#ffd84a', W: '#fffbe6' }, [twinkle()]),
};

/** Paleta del camello para cada rey (manto, capa, barba, piel y manta). */
export const kingPalette = (k) => ({ ...CAMEL, O: k.O, o: k.o, H: k.H, h: k.h, S: k.S, T: k.T });
