<script>
  import { toRects } from '../../lib/season/sprites.js';

  /**
   * Sprite pixel art en SVG (nítido a cualquier tamaño). Con varios fotogramas los
   * alterna cada `speed` ms (con «reducir movimiento», se queda en el primero).
   */
  let { sprite, scale = 3, palette = null, speed = 360, offset = false, label = null } = $props();

  const frames = $derived(sprite.frames.map((rows) => toRects(rows, palette || sprite.palette)));
</script>

<svg
  width={sprite.w * scale}
  height={sprite.h * scale}
  viewBox="0 0 {sprite.w} {sprite.h}"
  shape-rendering="crispEdges"
  role={label ? 'img' : null}
  aria-label={label}
  aria-hidden={label ? null : 'true'}
  style="--speed:{speed}ms"
>
  {#each frames as rects, i (i)}
    <g class="frame" class:alt={frames.length > 1} class:second={(i === 1) !== offset}>
      {#each rects as r, j (j)}<rect x={r.x} y={r.y} width={r.w} height="1" fill={r.fill} />{/each}
    </g>
  {/each}
</svg>

<style>
  svg {
    display: block;
    overflow: visible;
  }
  .alt {
    animation: frame calc(var(--speed) * 2) steps(1) infinite;
  }
  .alt.second {
    animation-delay: calc(var(--speed) * -1);
  }
  @keyframes frame {
    0% {
      opacity: 1;
    }
    50% {
      opacity: 0;
    }
  }
  @media (prefers-reduced-motion: reduce) {
    .alt {
      animation: none;
    }
    .alt.second {
      opacity: 0;
    }
  }
</style>
