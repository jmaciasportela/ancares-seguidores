import { afterEach, beforeAll, describe, expect, it, vi } from 'vitest';

// api.js toca `document` y `localStorage` al cargarse: en Node se simulan
beforeAll(() => {
  globalThis.document = { addEventListener() {}, visibilityState: 'visible' };
  globalThis.localStorage = { getItem: () => null, setItem() {} };
});
afterEach(() => vi.useRealTimers());

describe('resource', () => {
  it('nunca toca el estado de forma síncrona (se llama dentro de $derived)', async () => {
    let calls = 0;
    globalThis.fetch = vi.fn(async () => ({ ok: true, json: async () => ({ n: ++calls }) }));
    const { resource } = await import('./api.js');

    const r = resource('/api/x');
    const seen = [];
    r.subscribe((s) => seen.push(s));
    await vi.waitFor(() => expect(seen.at(-1).data).toEqual({ n: 1 }));

    // 16 s después, volver a la página: hay que revalidar, pero sin avisar a nadie todavía
    vi.useFakeTimers({ toFake: ['Date'] });
    vi.setSystemTime(Date.now() + 16000);
    const before = seen.length;
    expect(resource('/api/x')).toBe(r);
    expect(seen.length).toBe(before); // antes avisaba aquí mismo y Svelte lanzaba state_unsafe_mutation
    await vi.waitFor(() => expect(seen.at(-1).data).toEqual({ n: 2 }));
  });
});
