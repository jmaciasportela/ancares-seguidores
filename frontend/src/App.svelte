<script>
  import { onMount } from 'svelte';
  import BottomNav from './components/BottomNav.svelte';
  import ShareSheet from './components/ShareSheet.svelte';
  import Celebration from './components/Celebration.svelte';
  import Seasonal from './components/season/Seasonal.svelte';
  import Toasts from './components/Toasts.svelte';
  import BottomSheet from './components/BottomSheet.svelte';
  import { activation, markSeen } from './lib/inbox.js';
  import { go } from './lib/router.js';
  import { resource } from './lib/api.js';
  import { fade, reduced } from './lib/motion.js';
  import { route, viewTransitions } from './lib/router.js';
  import Categories from './routes/Categories.svelte';
  import Category from './routes/Category.svelte';
  import Club from './routes/Club.svelte';
  import Home from './routes/Home.svelte';

  const view = $derived.by(() => {
    const [first, second] = $route.parts;
    if (!first) return { page: 'home', nav: 'home' };
    if (first === 'categorias') return { page: 'categories', nav: 'categories' };
    if (first === 'c' && second) return { page: 'category', nav: 'categories', slug: second };
    if (first === 'club') return { page: 'club', nav: 'club' };
    if (first === 'marcador') return { page: 'marcador', nav: 'marcador' };
    if (first === 'directo' && second) return { page: 'live', nav: null, slug: second };
    if (first === 'admin') return { page: 'admin', nav: null };
    return { page: 'home', nav: 'home' };
  });
  // La clave de la transición ignora la pestaña (?t=) para no recargar la página entera
  const pageKey = $derived(view.page + (view.slug || ''));

  // Splash: se muestra un mínimo en el primer arranque de la sesión y se retira
  // en cuanto hay datos (cacheados o frescos) o, como mucho, a los 1,5 s.
  onMount(() => {
    const boot = document.getElementById('boot');
    if (!boot) return;
    let first = true;
    try {
      first = !sessionStorage.getItem('ancares:booted');
      sessionStorage.setItem('ancares:booted', '1');
    } catch {
      /* modo privado */
    }
    const minMs = first && !reduced ? 900 : 0;
    const started = performance.now();
    const hide = () => {
      const wait = Math.max(0, minMs - (performance.now() - started));
      setTimeout(() => {
        boot.classList.add('hide');
        setTimeout(() => boot.remove(), 500);
      }, wait);
    };
    const home = resource('/api/home');
    let done = false;
    const unsub = home.subscribe((s) => {
      if (!done && (s.data || !s.loading)) {
        done = true;
        hide();
      }
    });
    const max = setTimeout(() => !done && ((done = true), hide()), 1500);
    return () => {
      unsub();
      clearTimeout(max);
    };
  });

  // Aviso «¡Ya eres anotador/a!» cuando el admin aprueba la solicitud de este móvil
  function closeActivation(target = null) {
    activation.set(null);
    markSeen({ notice: true });
    if (target) go(target);
  }

  $effect(() => {
    // Al cambiar de página, volver arriba
    pageKey;
    window.scrollTo({ top: 0 });
  });
</script>

<Toasts />
<ShareSheet />
<Celebration />
<Seasonal page={view.page} />

{#key pageKey}
  <!-- Con View Transitions el fundido lo hace el navegador -->
  <main in:fade={{ duration: viewTransitions ? 0 : 200 }}>
    {#if view.page === 'home'}
      <Home />
    {:else if view.page === 'categories'}
      <Categories />
    {:else if view.page === 'category'}
      <Category slug={view.slug} />
    {:else if view.page === 'club'}
      <Club />
    {:else if view.page === 'marcador'}
      <!-- Marcador y admin se cargan aparte: la portada no paga su peso -->
      {#await import('./routes/Scoreboard.svelte') then m}<m.default />{/await}
    {:else if view.page === 'live'}
      {#await import('./routes/Live.svelte') then m}<m.default id={view.slug} />{/await}
    {:else if view.page === 'admin'}
      {#await import('./routes/admin/Admin.svelte') then m}<m.default />{/await}
    {/if}
  </main>
{/key}

{#if view.nav}
  <BottomNav active={view.nav} />
{/if}

<BottomSheet open={!!$activation && view.page !== 'admin'} onClose={() => closeActivation()}>
  <div class="activated">
    <span class="big" aria-hidden="true">🎉</span>
    <h3>¡Ya eres anotador/a, {$activation}!</h3>
    <p>El club ha aprobado tu solicitud. Ya puedes <b>retransmitir los partidos en directo</b> y <b>publicar el resultado</b> desde el Marcador.</p>
    <p class="muted">El directo se abre 3 horas antes de cada partido de liga. Al terminar, no olvides pulsar «Publicar resultado provisional».</p>
    <button class="btn primary" onclick={() => closeActivation('/marcador')}>Ir al Marcador</button>
    <button class="btn ghost" onclick={() => closeActivation()}>Entendido</button>
  </div>
</BottomSheet>

<style>
  .activated {
    display: grid;
    gap: 10px;
    text-align: center;
  }
  .activated .big {
    font-size: 44px;
    line-height: 1;
  }
  .activated h3 {
    font-size: 21px;
    font-weight: 850;
  }
  .activated p {
    margin: 0;
    line-height: 1.45;
  }
</style>
