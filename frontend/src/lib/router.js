import { tick } from 'svelte';
import { get, writable } from 'svelte/store';

function parse() {
  const hash = location.hash.slice(1) || '/';
  const [path, qs] = hash.split('?');
  return { path, parts: path.split('/').filter(Boolean), query: new URLSearchParams(qs || '') };
}

export const route = writable(parse());
let internalSteps = 0; // navegaciones dentro de la app (para saber si "atrás" sale de ella)

/**
 * Transición suave entre pantallas (View Transitions: Chrome 111+, Safari 18+). Solo al
 * cambiar de pantalla, no de pestaña (?t=), y nunca con «reducir movimiento».
 */
export const viewTransitions =
  typeof document !== 'undefined' &&
  'startViewTransition' in document &&
  !matchMedia('(prefers-reduced-motion: reduce)').matches;

function show(next) {
  if (!viewTransitions || next.path === get(route).path || document.visibilityState !== 'visible') {
    route.set(next);
    return;
  }
  try {
    document.startViewTransition(async () => {
      route.set(next);
      await tick();
    });
  } catch {
    route.set(next);
  }
}

addEventListener('hashchange', () => {
  internalSteps++;
  show(parse());
});

export function go(path, { replace = false } = {}) {
  if (replace) {
    history.replaceState(null, '', '#' + path);
    show(parse());
  } else {
    location.hash = path;
  }
}

export function back(fallback = '/') {
  if (internalSteps > 0) history.back();
  else go(fallback, { replace: true });
}
