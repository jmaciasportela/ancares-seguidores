<script>
  import { onMount } from 'svelte';
  import { KINGS, SPRITES, kingPalette } from '../../lib/season/sprites.js';
  import PixelArt from './PixelArt.svelte';

  /**
   * Los Reyes Magos cruzan la app en camello por la parte de abajo, siguiendo la
   * estrella, cada 45-80 s. Si tocas a uno, dice quién es.
   */
  const { camel, star } = SPRITES;
  let el = $state(null);
  let starEl = $state(null);
  let walking = $state(false);
  let scale = $state(2);
  let said = $state(null); // índice del rey que habla
  let timer;
  let anims = [];

  function walk() {
    if (document.visibilityState !== 'visible') return schedule(8000);
    scale = innerWidth < 520 ? 2 : 3;
    walking = true;
    requestAnimationFrame(() => {
      if (!el || !starEl) return;
      const width = el.offsetWidth;
      const duration = ((innerWidth + width + 160) / 38) * 1000; // paso tranquilo
      const move = (node, lead, rise = 0) =>
        node.animate(
          [{ transform: `translate(${-width - 20 + lead}px, 0)` }, { transform: `translate(${innerWidth + 20 + lead}px, ${rise}px)` }],
          { duration, easing: 'linear' },
        );
      // La estrella va justo por delante del primer camello, guiándolos
      anims = [move(el, 0), move(starEl, width - 10, -16)];
      anims[0].onfinish = () => {
        walking = false;
        said = null;
        schedule(45000 + Math.random() * 35000);
      };
    });
  }

  function schedule(ms) {
    clearTimeout(timer);
    timer = setTimeout(walk, ms);
  }

  function talk(i, e) {
    e.stopPropagation();
    said = i;
    setTimeout(() => said === i && (said = null), 2200);
  }

  onMount(() => {
    schedule(3000);
    return () => {
      clearTimeout(timer);
      anims.forEach((a) => a.cancel());
    };
  });
</script>

{#if walking}
  <div class="star" bind:this={starEl}>
    <PixelArt sprite={star} scale={scale + 1} speed={420} />
  </div>
  <div class="caravan" bind:this={el}>
    {#each KINGS as k, i (k.name)}
      <button class="king" onclick={(e) => talk(i, e)} aria-label={k.name}>
        <PixelArt sprite={camel} palette={kingPalette(k)} scale={scale} speed={300} offset={i === 1} />
        {#if said === i}<span class="bubble">{k.name}</span>{/if}
      </button>
    {/each}
  </div>
{/if}

<style>
  .caravan {
    position: fixed;
    left: 0;
    bottom: calc(var(--nav-h) + var(--safe-bottom) + 14px);
    z-index: 30;
    display: flex;
    gap: 6px;
    pointer-events: none;
    will-change: transform;
    filter: drop-shadow(0 3px 0 rgba(0, 0, 0, 0.15));
  }
  .king {
    position: relative;
    pointer-events: auto;
    animation: step 0.6s steps(2) infinite;
  }
  .king:nth-child(2) {
    animation-delay: -0.3s;
  }
  @keyframes step {
    50% {
      transform: translateY(-2px);
    }
  }
  .star {
    position: fixed;
    left: 0;
    top: calc(var(--safe-top) + 24vh);
    z-index: 30;
    pointer-events: none;
    will-change: transform;
    filter: drop-shadow(0 0 8px rgba(255, 216, 74, 0.9));
  }
  /* Estela de la estrella */
  .star::before {
    content: '';
    position: absolute;
    right: 70%;
    top: 46%;
    width: 90px;
    height: 4px;
    background: repeating-linear-gradient(90deg, transparent 0 6px, rgba(255, 226, 122, 0.9) 6px 10px);
    mask-image: linear-gradient(90deg, transparent, #000);
    -webkit-mask-image: linear-gradient(90deg, transparent, #000);
  }
  .bubble {
    position: absolute;
    left: 50%;
    bottom: 100%;
    translate: -50% -4px;
    padding: 4px 9px;
    background: #fff;
    color: #2b1720;
    font-weight: 900;
    font-size: 13px;
    border: 2px solid #2b1720;
    border-radius: 4px;
    box-shadow: 3px 3px 0 #2b1720;
    white-space: nowrap;
  }
  @media (prefers-reduced-motion: reduce) {
    .king {
      animation: none;
    }
  }
</style>
