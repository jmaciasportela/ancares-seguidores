<script>
  import { onMount } from 'svelte';
  import PixelArt from '../../components/season/PixelArt.svelte';
  import { api } from '../../lib/api.js';
  import { SPRITES } from '../../lib/season/sprites.js';
  import { toast } from '../../lib/toast.js';

  /** Decoración de Navidad y Reyes: la activa el admin para todo el mundo. */
  let status = $state(null);
  let saving = $state(false);

  const OPTIONS = [
    { id: 'off', title: 'Desactivada', text: 'La app se ve como siempre.' },
    {
      id: 'auto',
      title: 'Activada',
      text: 'Navidad (Papá Noel, nieve y luces) hasta el 25 de diciembre y Reyes (los Reyes Magos y la estrella) del 26 al 6 de enero. Se apaga sola el 7 de enero.',
    },
    { id: 'christmas', title: 'Solo Navidad', text: 'Siempre Papá Noel, sea la fecha que sea. Útil para probarla.' },
    { id: 'kings', title: 'Solo Reyes', text: 'Siempre los Reyes Magos, sea la fecha que sea. Útil para probarla.' },
  ];
  const NOW = { christmas: 'Ahora se ve la Navidad 🎅', kings: 'Ahora se ven los Reyes Magos 👑' };

  onMount(async () => {
    try {
      status = await api('/api/admin/season');
    } catch (err) {
      toast(err.message, 'error');
    }
  });

  async function choose(mode) {
    if (saving || status?.mode === mode) return;
    saving = true;
    try {
      status = await api('/api/admin/season', { method: 'PUT', json: { mode } });
      toast(status.active ? NOW[status.active] : 'Decoración desactivada', 'ok');
    } catch (err) {
      toast(err.message, 'error');
    } finally {
      saving = false;
    }
  }
</script>

<section class="card season">
  <header>
    <div class="art" aria-hidden="true">
      <PixelArt sprite={SPRITES.hat} scale={2} />
      <PixelArt sprite={SPRITES.crown} scale={2} />
    </div>
    <div>
      <h3>Decoración de Navidad y Reyes</h3>
      <p class="muted">Para todo el mundo. No sale en el Marcador, el directo ni aquí.</p>
    </div>
  </header>

  {#if !status}
    <div class="skeleton" style="height:180px"></div>
  {:else}
    <div class="options" role="radiogroup" aria-label="Decoración">
      {#each OPTIONS as o (o.id)}
        <button class="option" role="radio" aria-checked={status.mode === o.id} class:on={status.mode === o.id} disabled={saving} onclick={() => choose(o.id)}>
          <span class="dot"></span>
          <span class="txt"><b>{o.title}</b><span class="muted">{o.text}</span></span>
        </button>
      {/each}
    </div>
    <p class="now" class:off={!status.active}>
      {status.active ? NOW[status.active] : status.mode === 'auto' ? 'Activada, pero hoy no toca: fuera de Navidad y Reyes.' : 'Ahora no se ve ninguna decoración.'}
    </p>
  {/if}
</section>

<style>
  .season {
    padding: 16px;
    display: grid;
    gap: 14px;
  }
  header {
    display: flex;
    gap: 14px;
    align-items: center;
  }
  .art {
    display: flex;
    align-items: flex-end;
    gap: 4px;
    flex: none;
  }
  h3 {
    font-size: 17px;
    font-weight: 800;
  }
  header p {
    margin: 4px 0 0;
    font-size: 13px;
  }
  .options {
    display: grid;
    gap: 8px;
  }
  .option {
    display: flex;
    gap: 12px;
    align-items: flex-start;
    padding: 12px 14px;
    min-height: 52px;
    text-align: left;
    border-radius: var(--radius-sm);
    border: 1px solid var(--line);
    background: var(--surface);
  }
  .option.on {
    border-color: var(--brand);
    background: var(--brand-soft);
  }
  .dot {
    flex: none;
    width: 20px;
    height: 20px;
    margin-top: 1px;
    border-radius: 50%;
    border: 2px solid var(--line);
  }
  .on .dot {
    border: 6px solid var(--brand);
  }
  .txt {
    display: grid;
    gap: 2px;
  }
  .txt .muted {
    font-size: 13px;
  }
  .now {
    margin: 0;
    font-weight: 750;
    color: var(--brand-text);
  }
  .now.off {
    color: var(--muted);
    font-weight: 600;
  }
</style>
