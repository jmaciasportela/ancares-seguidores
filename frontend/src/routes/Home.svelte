<script>
  import Icon from '../components/Icon.svelte';
  import InstallBanner from '../components/InstallBanner.svelte';
  import MatchRow from '../components/MatchRow.svelte';
  import MatchDayBanner from '../components/MatchDayBanner.svelte';
  import NextMatchCard from '../components/NextMatchCard.svelte';
  import UpcomingCard from '../components/UpcomingCard.svelte';
  import { resource } from '../lib/api.js';
  import { timeAgo, todayMatches } from '../lib/format.js';
  import { fly } from '../lib/motion.js';
  import CategoryPicker from '../components/CategoryPicker.svelte';
  import { prefs, setPref, visibleCategories } from '../lib/prefs.js';
  import Garland from '../components/season/Garland.svelte';
  import PixelArt from '../components/season/PixelArt.svelte';
  import { GREETING, season } from '../lib/season/season.js';
  import { SPRITES } from '../lib/season/sprites.js';

  const home = resource('/api/home');
  const allCats = $derived($home.data?.categories || []);
  // Mis categorías: lo que esta familia ha elegido ver (se guarda solo en este móvil)
  const cats = $derived(visibleCategories(allCats, $prefs.cats));
  const filtered = $derived(cats.length < allCats.length);
  let picking = $state(false);

  // Día de partido: partidos de Ancares de hoy (en hora de Madrid), del primero al último
  const today = $derived(todayMatches(cats));

  // Ese día la portada se refresca sola: resultados y ánimos casi en directo
  $effect(() => {
    if (!today.length) return;
    const t = setInterval(() => document.visibilityState === 'visible' && home.refresh(), 45000);
    return () => clearInterval(t);
  });
</script>

<div class="page">
  <header class="hero" class:decorated={!!$season} in:fly={{ y: -10 }}>
    <span class="logo">
      <img src="/logo-256.webp" alt="Voleibol Ancares" width="56" height="56" />
      {#if $season === 'christmas'}
        <span class="hat"><PixelArt sprite={SPRITES.hat} scale={2} /></span>
      {:else if $season === 'kings'}
        <span class="crown"><PixelArt sprite={SPRITES.crown} scale={2} /></span>
      {/if}
    </span>
    <div class="titles">
      <span class="hello">{#if $season}<b class="greet">{GREETING[$season]}</b>{' '}{/if}Familias de</span>
      <h1>Voleibol Ancares</h1>
    </div>
  </header>
  {#if $season}<div class="garland"><Garland mode={$season} /></div>{/if}

  <p class="updated muted">
    {#if $home.error && !$home.data}
      Sin conexión y sin datos guardados todavía.
    {:else if $home.data?.updated_at}
      Novedades de la federación {timeAgo($home.data.updated_at)}{#if $home.data.checked_at}{' · '}comprobado {timeAgo($home.data.checked_at)}{/if}
    {:else if !$home.loading}
      Aún no hay datos cargados.
    {/if}
  </p>

  {#if today.length}
    <MatchDayBanner {today} />
  {/if}

  {#if filtered}
    <div class="mine">
      <span class="muted ellipsis">Viendo {cats.map((c) => c.name).join(' · ')}</span>
      <button class="btn small ghost" onclick={() => (picking = true)}>Cambiar</button>
    </div>
  {:else if allCats.length > 1 && $prefs.catsHint}
    <div class="card hint" in:fly={{ y: 10 }}>
      <Icon name="list" size={22} />
      <p><b>¿Sigues solo a algunos equipos?</b> Elige tus categorías y en Inicio verás solo esas.</p>
      <div class="hint-actions">
        <button class="btn small primary" onclick={() => (picking = true)}>Elegir</button>
        <button class="btn small ghost" onclick={() => setPref({ catsHint: false })}>Ahora no</button>
      </div>
    </div>
  {/if}

  <InstallBanner />

  {#if !$home.data && $home.loading}
    <div class="skeleton" style="height:260px"></div>
    <div class="skeleton" style="height:90px;margin-top:12px"></div>
  {:else if cats.length === 0 && !$home.loading}
    <div class="empty card" in:fly>
      <Icon name="ball" size={40} />
      <p>Todavía no hay categorías. ¡Vuelve pronto!</p>
    </div>
  {/if}

  {#each cats as cat, i (cat.id)}
    <section class="cat" in:fly={{ y: 24, delay: 80 + i * 90 }}>
      <a class="cat-head" href="#/c/{cat.slug}">
        <h2>{cat.name}</h2>
        {#if cat.kind === 'tournament'}<span class="chip tour">Torneo</span>{/if}
        {#if cat.our_position}
          <span class="chip brand">{cat.our_position}º · {cat.our_points} pts</span>
        {/if}
        <Icon name="chevron" size={18} />
      </a>

      {#if cat.next_match}
        <NextMatchCard match={cat.next_match} category={cat.name} />
        {#if cat.after_match}
          <UpcomingCard match={cat.after_match} />
        {/if}
      {:else}
        <div class="nomatch card muted">No hay próximos partidos programados.</div>
      {/if}

      {#if cat.last_result}
        <div class="last">
          <span class="section-title">Último resultado</span>
          <MatchRow match={cat.last_result} category={cat.name} showRound />
        </div>
      {/if}
    </section>
  {/each}

  {#if allCats.length > 1 && !filtered && !$prefs.catsHint}
    <button class="btn small ghost pick-more" onclick={() => (picking = true)}><Icon name="list" size={16} /> Elegir qué categorías ver</button>
  {/if}
</div>

<CategoryPicker open={picking} categories={allCats} onClose={() => (picking = false)} />

<style>
  .hero {
    display: flex;
    align-items: center;
    gap: 12px;
    padding-top: calc(var(--safe-top) + 4px);
  }
  .hero img {
    border-radius: 50%;
    box-shadow: 0 4px 14px rgba(0, 0, 0, 0.15);
  }
  .logo {
    position: relative;
    flex: none;
    display: block;
  }
  /* Gorro de Papá Noel o corona de Reyes sobre el escudo */
  .hero.decorated {
    padding-top: calc(var(--safe-top) + 18px);
  }
  .hat {
    position: absolute;
    left: -10px;
    top: -16px;
    rotate: -18deg;
    filter: drop-shadow(0 2px 0 rgba(0, 0, 0, 0.2));
  }
  .crown {
    position: absolute;
    left: 11px;
    top: -16px;
    rotate: -8deg;
    filter: drop-shadow(0 0 6px rgba(255, 216, 74, 0.7));
  }
  .greet {
    color: var(--season-text);
    font-weight: 850;
  }
  .garland {
    margin: 2px -16px -6px;
  }
  .titles {
    flex: 1;
    min-width: 0;
  }
  .hello {
    font-size: 13px;
    color: var(--muted);
    font-weight: 600;
  }
  h1 {
    font-size: 24px;
    font-weight: 850;
    letter-spacing: -0.01em;
  }
  .updated {
    font-size: 13px;
    margin: 10px 2px 16px;
    min-height: 18px;
  }
  .cat {
    margin-bottom: 28px;
  }
  .mine {
    display: flex;
    align-items: center;
    gap: 10px;
    margin: -4px 2px 14px;
    font-size: 13.5px;
  }
  .mine span {
    flex: 1;
    min-width: 0;
  }
  .hint {
    display: grid;
    grid-template-columns: auto 1fr;
    gap: 6px 12px;
    align-items: start;
    padding: 14px;
    margin-bottom: 18px;
    color: var(--brand-text);
  }
  .hint p {
    margin: 0;
    color: var(--text);
    font-size: 14.5px;
  }
  .hint-actions {
    grid-column: 2;
    display: flex;
    gap: 8px;
    margin-top: 6px;
  }
  .pick-more {
    display: flex;
    margin: 0 auto;
  }
  .cat-head {
    display: flex;
    align-items: center;
    gap: 8px;
    min-height: 44px;
    margin: 0 2px 10px;
    color: var(--text);
    text-decoration: none;
  }
  .cat-head h2 {
    flex: 1;
    font-size: 19px;
    font-weight: 800;
  }
  .cat-head :global(svg) {
    color: var(--muted);
  }
  .chip.tour {
    background: var(--info-soft);
    color: var(--info-text);
  }
  .last .section-title {
    display: block;
    margin-top: 14px;
  }
  .nomatch {
    padding: 18px;
    text-align: center;
    font-size: 14px;
  }
  .empty {
    display: grid;
    justify-items: center;
    gap: 8px;
    padding: 36px 20px;
    color: var(--muted);
    text-align: center;
  }
</style>
