<script>
  import { onMount } from 'svelte';
  import Icon from '../../components/Icon.svelte';
  import { api } from '../../lib/api.js';
  import { formatDay, formatTime, shortTeam } from '../../lib/format.js';
  import { toast } from '../../lib/toast.js';

  /** Directos de la temporada: quién lo llevó (con relevos), cómo quedó y cuánta gente lo vio. */
  let items = $state([]);
  let loading = $state(true);
  let showAll = $state(false);
  const SHOWN = 8;

  const visible = $derived(showAll ? items : items.slice(0, SHOWN));

  async function load() {
    try {
      items = await api('/api/admin/live');
    } catch (err) {
      toast(err.message, 'error');
    } finally {
      loading = false;
    }
  }
  onMount(load);

  const HOW = { start: 'empezó', relevo: 'relevo', retoma: 'retomó' };

  function span(x) {
    const from = formatTime(x.from);
    if (!x.to) return `desde las ${from}`;
    return `${from}–${formatTime(x.to)}`;
  }

  function scoreText(it) {
    if (!it.score) return 'Sin tanteo';
    const [h, a] = it.score.sets;
    const parts = it.score.partials.map(([x, y]) => `${x}-${y}`).join(' · ');
    return h || a ? `${h}-${a} · ${parts}` : `Set 1 · ${parts}`;
  }
</script>

<h3 class="section-title">Directos</h3>
{#if loading}
  <div class="skeleton" style="height:90px"></div>
{:else if !items.length}
  <div class="card empty muted">Todavía no se ha retransmitido ningún partido en directo.</div>
{:else}
  <div class="list">
    {#each visible as it (it.live_id)}
      <article class="card item" class:on={it.on}>
        <div class="top">
          <span class="muted small ellipsis">{it.category} · {it.round_name} · {formatDay(it.starts_at || it.started_at)}</span>
          {#if it.on}
            <span class="pill live">● En directo · {it.viewers} viendo</span>
          {/if}
        </div>
        <b class="ellipsis">{shortTeam(it.home)} – {shortTeam(it.away)}</b>
        <span class="small score">
          {scoreText(it)}{#if it.official}<span class="muted"> · oficial {it.official[0]}-{it.official[1]}</span>{/if}
        </span>
        <ol class="leads">
          {#each it.leads as x, i (i)}
            <li>
              <Icon name={x.admin ? 'shield' : 'key'} size={14} />
              <b>{x.admin ? 'Admin' : x.name}</b>
              <span class="muted">
                {HOW[x.how] || ''} · {span(x)}{x.silent ? ' (dejó de dar señal)' : ''}{x.stopped_by === 'admin' ? ' · lo paró el admin' : ''}
              </span>
            </li>
          {/each}
        </ol>
        <span class="muted small">
          <Icon name="eye" size={14} />
          {it.peak_viewers ? `Máximo ${it.peak_viewers} ${it.peak_viewers === 1 ? 'persona' : 'personas'} viéndolo a la vez` : 'Nadie lo vio en directo'}
        </span>
      </article>
    {/each}
  </div>
  {#if items.length > SHOWN}
    <button class="btn small ghost more" onclick={() => (showAll = !showAll)}>
      {showAll ? 'Ver menos' : `Ver los ${items.length}`}
    </button>
  {/if}
{/if}

<style>
  .list {
    display: grid;
    grid-template-columns: minmax(0, 1fr);
    gap: 10px;
    margin-top: 12px;
  }
  .item {
    padding: 12px 14px;
    display: grid;
    gap: 4px;
    min-width: 0;
  }
  .item.on {
    border-color: var(--danger, #e5484d);
  }
  .top {
    display: flex;
    align-items: center;
    gap: 8px;
    justify-content: space-between;
    min-width: 0;
  }
  .pill.live {
    flex: none;
    padding: 1px 8px;
    border-radius: 999px;
    font-size: 11.5px;
    font-weight: 800;
    background: rgba(229, 72, 77, 0.14);
    color: #c62f35;
  }
  .score {
    font-variant-numeric: tabular-nums;
    font-weight: 650;
  }
  .leads {
    list-style: none;
    margin: 4px 0 2px;
    padding: 0;
    display: grid;
    gap: 3px;
    font-size: 13px;
  }
  .leads li {
    display: flex;
    align-items: center;
    gap: 6px;
    flex-wrap: wrap;
  }
  .small {
    font-size: 12.5px;
  }
  .small :global(svg) {
    vertical-align: -2px;
  }
  .empty {
    padding: 20px;
    text-align: center;
    margin-top: 12px;
  }
  .more {
    margin-top: 8px;
  }
</style>
