<script>
  import BottomSheet from './BottomSheet.svelte';
  import Icon from './Icon.svelte';
  import { prefs, setPref } from '../lib/prefs.js';

  /** «Mis categorías»: qué equipos se ven en Inicio. Se guarda solo en este móvil. */
  let { open = false, categories = [], onClose } = $props();

  const chosen = $derived(new Set($prefs.cats || []));
  const all = $derived(!$prefs.cats);

  function toggle(id) {
    // Desde «todas», tocar una es quedarse solo con esa
    const next = all ? [id] : chosen.has(id) ? [...chosen].filter((x) => x !== id) : [...chosen, id];
    setPref({ cats: next.length && next.length < categories.length ? next : null, catsHint: false });
  }
</script>

<BottomSheet {open} {onClose}>
  <h2 class="title">Mis categorías</h2>
  <p class="muted intro">Elige las que sigues y en Inicio verás solo esas. Se guarda en este móvil: no hace falta registrarse.</p>
  <div class="options" role="group" aria-label="Categorías">
    <button class="option" class:on={all} aria-pressed={all} onclick={() => setPref({ cats: null, catsHint: false })}>
      <span class="mark">{#if all}<Icon name="check" size={18} />{/if}</span>
      <span class="name">Todas</span>
    </button>
    {#each categories as c (c.id)}
      {@const on = !all && chosen.has(c.id)}
      <button class="option" class:on aria-pressed={on} onclick={() => toggle(c.id)}>
        <span class="mark">{#if on}<Icon name="check" size={18} />{/if}</span>
        <span class="name ellipsis">{c.name}</span>
        {#if c.our_position}<span class="muted pos">{c.our_position}º</span>{/if}
      </button>
    {/each}
  </div>
  <button class="btn primary done" onclick={() => onClose?.()}>Listo</button>
</BottomSheet>

<style>
  .title {
    font-size: 20px;
    font-weight: 800;
    margin: 4px 0 4px;
  }
  .intro {
    margin: 0 0 14px;
    font-size: 14px;
  }
  .options {
    display: grid;
    gap: 8px;
  }
  .option {
    display: flex;
    align-items: center;
    gap: 12px;
    min-height: 52px;
    padding: 0 14px;
    border-radius: var(--radius-sm);
    border: 1px solid var(--line);
    background: var(--surface);
    text-align: left;
    font-weight: 650;
    transition: background 0.15s, border-color 0.15s;
  }
  .option.on {
    border-color: var(--brand);
    background: var(--brand-soft);
  }
  .mark {
    flex: none;
    width: 26px;
    height: 26px;
    border-radius: 8px;
    display: grid;
    place-items: center;
    border: 2px solid var(--line);
    color: #fff;
  }
  .on .mark {
    border-color: var(--brand);
    background: var(--brand);
  }
  .name {
    flex: 1;
    min-width: 0;
  }
  .pos {
    font-size: 13px;
  }
  .done {
    width: 100%;
    margin-top: 16px;
  }
</style>
