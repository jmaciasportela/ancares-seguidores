<script>
  import { onMount } from 'svelte';
  import Icon from '../../components/Icon.svelte';
  import { api } from '../../lib/api.js';
  import { partialsText, timeAgo } from '../../lib/format.js';
  import { fly, pop } from '../../lib/motion.js';
  import { shareText } from '../../lib/share.js';
  import { toast } from '../../lib/toast.js';
  import LiveHistory from './LiveHistory.svelte';

  let scorers = $state([]);
  let requests = $state([]); // solicitudes hechas desde la app
  let deciding = $state(null); // {id, mode: 'approve' | 'reject', name, message}
  let provisional = $state([]);
  let loading = $state(true);
  let name = $state('');
  let creating = $state(false);
  let fresh = $state(null); // {name, code}: el código solo se ve una vez
  let confirmDelete = $state(null);

  async function load() {
    try {
      [scorers, provisional, requests] = await Promise.all([
        api('/api/admin/scorers'),
        api('/api/admin/provisional'),
        api('/api/admin/scorer-requests'),
      ]);
    } catch (err) {
      toast(err.message, 'error');
    } finally {
      loading = false;
    }
  }
  onMount(load);

  async function create(e) {
    e.preventDefault();
    creating = true;
    try {
      fresh = await api('/api/admin/scorers', { method: 'POST', json: { name } });
      name = '';
      await load();
    } catch (err) {
      toast(err.message, 'error');
    } finally {
      creating = false;
    }
  }

  const pendingRequests = $derived(requests.filter((r) => r.status === 'pending'));
  const decidedRequests = $derived(requests.filter((r) => r.status !== 'pending'));

  async function decide() {
    const d = deciding;
    try {
      if (d.mode === 'approve') {
        await api(`/api/admin/scorer-requests/${d.id}/approve`, { method: 'POST', json: { name: d.name } });
        toast(`${d.name} será anotador/a: su móvil se activará la próxima vez que abra la app`, 'ok', 5000);
      } else {
        await api(`/api/admin/scorer-requests/${d.id}/reject`, { method: 'POST', json: { message: d.message } });
        toast('Solicitud rechazada', 'ok');
      }
      deciding = null;
      await load();
    } catch (err) {
      toast(err.message, 'error');
    }
  }

  async function action(s, what) {
    try {
      const r = await api(`/api/admin/scorers/${s.id}/${what}`, { method: 'POST' });
      if (r.code) fresh = r;
      await load();
    } catch (err) {
      toast(err.message, 'error');
    }
  }

  async function remove(s) {
    if (confirmDelete !== s.id) {
      confirmDelete = s.id;
      return;
    }
    await api(`/api/admin/scorers/${s.id}`, { method: 'DELETE' });
    confirmDelete = null;
    await load();
  }

  async function confirmProvisional(p) {
    try {
      await api(`/api/admin/provisional/${p.id}/confirm`, { method: 'POST' });
      toast('Resultado del torneo confirmado', 'ok');
      await load();
    } catch (err) {
      toast(err.message, 'error');
    }
  }

  async function removeProvisional(p) {
    await api(`/api/admin/provisional/${p.id}`, { method: 'DELETE' });
    toast('Resultado provisional borrado', 'ok');
    await load();
  }

  function shareCode() {
    shareText(
      `Hola ${fresh.name}: este es tu código de anotador de Ancares Seguidores: ${fresh.code}\n` +
        'Ábrelo en la app → Club → Funciones extra, e introdúcelo para publicar resultados provisionales desde el Marcador.',
    );
  }

  async function copyCode() {
    try {
      await navigator.clipboard.writeText(fresh.code);
      toast('Código copiado', 'ok');
    } catch {
      toast('No se pudo copiar', 'error');
    }
  }
</script>

<p class="muted hint">
  Las familias pueden pedir ser anotador/a desde la app. Al aprobar la solicitud, su móvil queda activado solo (con un
  aviso). También puedes crear un anotador a mano y pasarle el código, que introduce en Club → Funciones extra. Revocar a
  un anotador lo desactiva al momento en todos sus móviles.
</p>

<h3 class="section-title">Solicitudes desde la app{pendingRequests.length ? ` (${pendingRequests.length})` : ''}</h3>
{#if !loading && !pendingRequests.length}
  <p class="muted small req-empty">No hay solicitudes pendientes. Las familias las envían desde Club → Funciones extra, o desde el aviso del Marcador.</p>
{/if}
<div class="list">
  {#each pendingRequests as r (r.id)}
    <article class="card item request" in:fly={{ y: 10 }}>
      <div class="head">
        <span class="avatar pending"><Icon name="key" size={18} /></span>
        <div class="info">
          <b class="ellipsis">{r.name}</b>
          <span class="muted small">{r.category || 'Sin equipo'} · {timeAgo(r.created_at)}</span>
        </div>
      </div>
      {#if r.note}<p class="note">«{r.note}»</p>{/if}
      {#if deciding?.id === r.id}
        {#if deciding.mode === 'approve'}
          <label class="small muted" for="ap-{r.id}">Nombre que verán las familias («Emite …»)</label>
          <input id="ap-{r.id}" class="input" bind:value={deciding.name} maxlength="100" />
          <p class="muted small">Su móvil quedará activado como anotador/a la próxima vez que abra la app, con un aviso. No hace falta pasarle ningún código.</p>
        {:else}
          <label class="small muted" for="rj-{r.id}">Mensaje para la familia (opcional)</label>
          <input id="rj-{r.id}" class="input" bind:value={deciding.message} maxlength="500" placeholder="p. ej. Ya hay anotador en tu equipo" />
        {/if}
        <div class="row">
          <button class="btn small primary" onclick={decide} disabled={deciding.mode === 'approve' && !deciding.name?.trim()}>
            {deciding.mode === 'approve' ? 'Aprobar y activar' : 'Rechazar'}
          </button>
          <button class="btn small ghost" onclick={() => (deciding = null)}>Cancelar</button>
        </div>
      {:else}
        <div class="row">
          <button class="btn small primary" onclick={() => (deciding = { id: r.id, mode: 'approve', name: r.name })}><Icon name="check" size={15} /> Aprobar</button>
          <button class="btn small" onclick={() => (deciding = { id: r.id, mode: 'reject', message: '' })}>Rechazar</button>
        </div>
      {/if}
    </article>
  {/each}
  {#each decidedRequests as r (r.id)}
    <p class="muted small decided">
      {r.status === 'approved' ? '✓ Aprobada' : '✗ Rechazada'}: <b>{r.name}</b> · {timeAgo(r.decided_at)}
      {#if r.status === 'approved'}· {r.activated_at ? `activado en su móvil ${timeAgo(r.activated_at)}` : 'pendiente de que abra la app'}{/if}
    </p>
  {/each}
</div>

<h3 class="section-title">Anotadores</h3>
<form class="card create" onsubmit={create}>
  <input class="input" bind:value={name} placeholder="Nombre (p. ej. Ana, madre de Lucía)" maxlength="100" required />
  <button class="btn primary" disabled={creating || !name.trim()}><Icon name="plus" size={16} /> Crear</button>
</form>

{#if fresh}
  <div class="card code-box" in:pop>
    <span class="muted small">Código de <b>{fresh.name}</b>. Apúntalo o compártelo ahora: no se volverá a mostrar.</span>
    <b class="code">{fresh.code}</b>
    <div class="row">
      <button class="btn small" onclick={copyCode}>Copiar</button>
      <button class="btn small primary" onclick={shareCode}><Icon name="share" size={15} /> Compartir</button>
      <button class="btn small ghost" onclick={() => (fresh = null)}>Hecho</button>
    </div>
  </div>
{/if}

{#if loading}
  <div class="skeleton" style="height:120px"></div>
{/if}

<div class="list">
  {#each scorers as s, i (s.id)}
    <article class="card item" class:off={!s.active} in:fly={{ y: 10, delay: i * 40 }}>
      <div class="head">
        <span class="avatar"><Icon name="key" size={18} /></span>
        <div class="info">
          <b class="ellipsis">{s.name}</b>
          <span class="muted small">{s.active ? 'Activo' : 'Revocado'} · último uso {timeAgo(s.last_used_at)}{s.lives ? ` · ${s.lives} ${s.lives === 1 ? 'directo' : 'directos'}` : ''}</span>
        </div>
      </div>
      <div class="row">
        {#if s.active}
          <button class="btn small" onclick={() => action(s, 'revoke')}>Revocar</button>
        {:else}
          <button class="btn small" onclick={() => action(s, 'activate')}>Reactivar</button>
        {/if}
        <button class="btn small" onclick={() => action(s, 'regenerate')}>Nuevo código</button>
        <button class="btn small danger" onclick={() => remove(s)} aria-label="Borrar">
          <Icon name="trash" size={15} />{#if confirmDelete === s.id}¿Seguro?{/if}
        </button>
      </div>
    </article>
  {/each}
</div>

<LiveHistory />

<h3 class="section-title">Resultados provisionales</h3>
{#if !provisional.length && !loading}
  <div class="card empty muted">No hay resultados provisionales pendientes.</div>
{/if}
<div class="list">
  {#each provisional as p (p.id)}
    <article class="card item">
      <div class="info">
        <b class="ellipsis">{p.home} {p.home_sets} - {p.away_sets} {p.away}</b>
        <span class="muted small">{p.category} · Jornada {p.round_no} · {partialsText(p)}</span>
        <span class="muted small">Por {p.by} · {timeAgo(p.updated_at)}{p.finished_early ? ' · terminado antes de tiempo' : ''}</span>
      </div>
      <div class="row">
        {#if p.tournament}
          <button class="btn small primary" onclick={() => confirmProvisional(p)}><Icon name="check" size={15} /> Confirmar</button>
        {/if}
        <button class="btn small danger" onclick={() => removeProvisional(p)}><Icon name="trash" size={15} /> Borrar</button>
      </div>
    </article>
  {/each}
</div>

<style>
  .hint {
    font-size: 13px;
    margin: 0 2px 12px;
  }
  .small {
    font-size: 12.5px;
  }
  .create {
    display: flex;
    gap: 8px;
    padding: 10px;
  }
  .create .input {
    flex: 1;
    min-width: 0;
  }
  .code-box {
    display: grid;
    gap: 10px;
    justify-items: center;
    text-align: center;
    padding: 18px;
    margin-top: 12px;
    border-color: var(--brand);
  }
  .code {
    font-family: ui-monospace, 'SF Mono', Menlo, monospace;
    font-size: 30px;
    letter-spacing: 0.14em;
    color: var(--brand);
  }
  .list {
    display: grid;
    grid-template-columns: minmax(0, 1fr);
    gap: 10px;
    margin-top: 12px;
  }
  .item {
    padding: 12px 14px;
    display: grid;
    gap: 10px;
  }
  .item.off {
    opacity: 0.6;
  }
  .head {
    display: flex;
    align-items: center;
    gap: 12px;
  }
  .avatar {
    width: 38px;
    height: 38px;
    border-radius: 12px;
    display: grid;
    place-items: center;
    background: var(--brand-soft);
    color: var(--brand-strong);
    flex: none;
  }
  .info {
    flex: 1;
    min-width: 0;
    display: grid;
  }
  .row {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
  }
  .empty {
    padding: 20px;
    text-align: center;
  }
  .request {
    border-color: var(--brand);
  }
  .avatar.pending {
    background: rgba(242, 165, 22, 0.18);
    color: #9a6200;
  }
  .note {
    margin: 0;
    font-size: 14px;
    color: var(--muted);
  }
  .decided,
  .req-empty {
    margin: 0 2px;
  }
</style>
