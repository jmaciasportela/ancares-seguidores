<script>
  import { garlandWire } from '../../lib/season/season.js';

  /** Guirnalda pixel art a lo ancho: luces de colores (Navidad) o estrellitas (Reyes). */
  let { mode = 'christmas' } = $props();
  const P = 2; // tamaño de cada píxel
  const COLORS = ['#ff4053', '#ffd84a', '#3fd16a', '#5aa9ff'];
  let width = $state(0);

  const cols = $derived(Math.max(0, Math.floor(width / P)));
  const wire = $derived(garlandWire(cols, 26, 4));
  const lights = $derived(
    Array.from({ length: Math.floor((cols - 6) / 9) }, (_, i) => {
      const x = 5 + i * 9;
      return { x, y: wire[x], color: COLORS[i % COLORS.length], alt: i % 2 === 1 };
    }),
  );
</script>

<div class="garland" bind:clientWidth={width} aria-hidden="true">
  {#if cols}
    <svg width={cols * P} height={14 * P} viewBox="0 0 {cols} 14" shape-rendering="crispEdges">
      {#each wire as y, x (x)}<rect {x} {y} width="1" height="1" fill={mode === 'kings' ? '#c98d1f' : '#1f6e33'} />{/each}
      {#each lights as l (l.x)}
        {#if mode === 'kings'}
          <g class="light" class:alt={l.alt} style="--glow:#ffd84a">
            <rect x={l.x} y={l.y + 1} width="1" height="2" fill="#c98d1f" />
            <rect x={l.x} y={l.y + 3} width="1" height="5" fill="#ffd84a" />
            <rect x={l.x - 2} y={l.y + 5} width="5" height="1" fill="#ffd84a" />
            <rect x={l.x - 1} y={l.y + 4} width="3" height="3" fill="#ffd84a" />
            <rect x={l.x} y={l.y + 5} width="1" height="1" fill="#fffbe6" />
          </g>
        {:else}
          <g class="light" class:alt={l.alt} style="--glow:{l.color}">
            <rect x={l.x} y={l.y + 1} width="1" height="1" fill="#4a5560" />
            <rect x={l.x - 1} y={l.y + 2} width="3" height="3" fill={l.color} />
            <rect x={l.x} y={l.y + 5} width="1" height="1" fill={l.color} />
            <rect x={l.x - 1} y={l.y + 2} width="1" height="1" fill="#ffffff" opacity="0.8" />
          </g>
        {/if}
      {/each}
    </svg>
  {/if}
</div>

<style>
  .garland {
    width: 100%;
    height: 28px;
    overflow: hidden;
    pointer-events: none;
  }
  svg {
    display: block;
    overflow: visible;
  }
  .light {
    filter: drop-shadow(0 0 2px var(--glow));
    animation: blink 1.6s steps(1) infinite;
  }
  .light.alt {
    animation-delay: -0.8s;
  }
  @keyframes blink {
    50% {
      opacity: 0.35;
      filter: none;
    }
  }
  @media (prefers-reduced-motion: reduce) {
    .light {
      animation: none;
    }
  }
</style>
