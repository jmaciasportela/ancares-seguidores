<script>
  import { DECORATED, season } from '../../lib/season/season.js';
  import Kings from './Kings.svelte';
  import Santa from './Santa.svelte';
  import Snow from './Snow.svelte';

  /**
   * Decoración de Navidad o Reyes para todo el mundo, si la activa el admin. Los
   * tonos van por CSS (data-season en <html>); aquí, la nieve y quien cruza la
   * pantalla. Nunca en el Marcador, el visor ni la administración; con «reducir
   * movimiento» solo queda la decoración quieta (gorro, corona y guirnalda).
   */
  let { page } = $props();
  const still = typeof matchMedia !== 'undefined' && matchMedia('(prefers-reduced-motion: reduce)').matches;
  const show = $derived(!!$season && DECORATED.includes(page));

  $effect(() => {
    const root = document.documentElement;
    if (show) root.dataset.season = $season;
    else delete root.dataset.season;
  });
</script>

{#if show && !still}
  <Snow density={$season === 'kings' ? 0.5 : 1} />
  {#if $season === 'christmas'}
    <Santa />
  {:else}
    <Kings />
  {/if}
{/if}
