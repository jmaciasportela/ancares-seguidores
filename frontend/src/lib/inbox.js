/**
 * Buzón anónimo de este móvil: respuestas del club al feedback y solicitud de ser anotador.
 * Se identifica con el número aleatorio del móvil (el mismo del aviso de uso), que se manda
 * en el cuerpo de un POST; el servidor solo guarda un hash. Sin cuentas ni datos personales.
 */
import { get, writable } from 'svelte/store';
import { api } from './api.js';
import { refreshScorer } from './scorer.js';
import { deviceId } from './usage.js';

/** {loaded, unseen, replies, request: {status, name, message, seen} | null} */
export const inbox = writable({ loaded: false, unseen: 0, replies: [], request: null });
/** Aviso «¡Ya eres anotador/a!»: el nombre mientras esté abierto */
export const activation = writable(null);

const EVERY = 60 * 1000;
let last = 0;
let pending = null;

export function checkInbox({ force = false } = {}) {
  if (pending) return pending;
  if (!force && Date.now() - last < EVERY) return Promise.resolve(get(inbox));
  last = Date.now();
  pending = api('/api/inbox', { method: 'POST', json: { device: deviceId() } })
    .then(async (r) => {
      inbox.set({ loaded: true, unseen: r.unseen, replies: r.replies, request: r.request });
      if (r.activated) await refreshScorer();
      // Aprobado y aún sin ver el aviso (también si se cerró la app antes de verlo)
      if (r.request?.status === 'approved' && !r.request.seen) activation.set(r.request.name);
      return get(inbox);
    })
    .catch(() => get(inbox))
    .finally(() => (pending = null));
  return pending;
}

export function startInbox() {
  checkInbox({ force: true });
  document.addEventListener('visibilitychange', () => document.visibilityState === 'visible' && checkInbox());
}

/** Marca como vistas respuestas (ids) y/o el aviso de la solicitud (aprobada o rechazada). */
export async function markSeen({ replies = [], notice = false }) {
  const state = get(inbox);
  const ids = replies.filter((id) => state.replies.some((r) => r.id === id && !r.seen));
  const noticeNew = notice && state.request && state.request.status !== 'pending' && !state.request.seen;
  if (!ids.length && !noticeNew) return;
  inbox.update((s) => ({
    ...s,
    replies: s.replies.map((r) => (ids.includes(r.id) ? { ...r, seen: true } : r)),
    request: noticeNew ? { ...s.request, seen: true } : s.request,
    unseen: Math.max(0, s.unseen - ids.length - (noticeNew ? 1 : 0)),
  }));
  try {
    await api('/api/inbox/seen', { method: 'POST', json: { device: deviceId(), replies: ids, notice: noticeNew } });
  } catch {
    /* sin conexión: se volverá a marcar la próxima vez */
  }
}

export async function requestScorer({ name, category_id, note }) {
  const r = await api('/api/scorer/request', {
    method: 'POST',
    json: { device: deviceId(), name, category_id: category_id || null, note: note || null },
  });
  inbox.update((s) => ({ ...s, request: r.request }));
  return r;
}
