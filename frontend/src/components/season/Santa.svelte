<script>
  import { onMount } from 'svelte';
  import { SPRITES, toRects } from '../../lib/season/sprites.js';
  import { pixelLine } from '../../lib/season/season.js';
  import PixelArt from './PixelArt.svelte';

  /**
   * Papá Noel cruza el cielo de la app en su trineo con dos renos, cada 35-65 s.
   * Si alguien lo toca: «¡Jo, jo, jo!» y deja caer un regalo.
   */
  const { sleigh, reindeer, gift } = SPRITES;
  // Posiciones en píxeles del dibujo: trineo, reno de atrás y reno de delante
  const SLEIGH = { x: 0, y: 7 };
  const DEER = [
    { x: 40, y: 3 },
    { x: 67, y: 0 },
  ];
  const W = 92;
  const H = 30;
  // Riendas doradas: de la manopla al collar de cada reno
  const reins = [
    ...pixelLine(SLEIGH.x + 33, SLEIGH.y + 14, DEER[0].x + 15, DEER[0].y + 10),
    ...pixelLine(DEER[0].x + 21, DEER[0].y + 10, DEER[1].x + 15, DEER[1].y + 10),
  ];
  const sleighRects = toRects(sleigh.frames[0], sleigh.palette);
  const deerFrames = reindeer.frames.map((f) => toRects(f, reindeer.palette));

  let el = $state(null);
  let flying = $state(false);
  let top = $state(80);
  let scale = $state(2);
  let bubble = $state(false);
  let gifts = $state([]);
  let timer;
  let anim;

  function fly() {
    if (document.visibilityState !== 'visible') return schedule(8000);
    scale = innerWidth < 520 ? 2 : 3;
    top = Math.round(innerHeight * (0.1 + Math.random() * 0.25));
    flying = true;
    requestAnimationFrame(() => {
      if (!el) return;
      const width = W * scale;
      anim = el.animate(
        [{ transform: `translate(${-width - 20}px, 0)` }, { transform: `translate(${innerWidth + 20}px, -40px)` }],
        { duration: 7000 + innerWidth * 6, easing: 'linear' },
      );
      anim.onfinish = () => {
        flying = false;
        bubble = false;
        schedule(35000 + Math.random() * 30000);
      };
    });
  }

  function schedule(ms) {
    clearTimeout(timer);
    timer = setTimeout(fly, ms);
  }

  function hoHoHo(e) {
    e.stopPropagation();
    bubble = true;
    setTimeout(() => (bubble = false), 2200);
    const box = el.getBoundingClientRect();
    const id = Date.now();
    gifts = [...gifts, { id, x: box.left + 14 * scale, y: box.top + 20 * scale }];
    setTimeout(() => (gifts = gifts.filter((g) => g.id !== id)), 2600);
  }

  onMount(() => {
    schedule(2500);
    return () => {
      clearTimeout(timer);
      anim?.cancel();
    };
  });
</script>

{#if flying}
  <div class="flyer" style="top:{top}px" bind:this={el}>
    <button class="santa" onclick={hoHoHo} aria-label="Papá Noel">
      <svg width={W * scale} height={H * scale} viewBox="0 0 {W} {H}" shape-rendering="crispEdges" aria-hidden="true">
        {#each reins as [x, y], i (i)}<rect {x} {y} width="1" height="1" fill="#f7c948" />{/each}
        <g transform="translate({SLEIGH.x} {SLEIGH.y})">
          {#each sleighRects as r, i (i)}<rect x={r.x} y={r.y} width={r.w} height="1" fill={r.fill} />{/each}
        </g>
        {#each DEER as d, k (k)}
          <g transform="translate({d.x} {d.y})">
            {#each deerFrames as rects, f (f)}
              <g class="frame" class:second={(f === 1) !== (k === 1)}>
                {#each rects as r, i (i)}<rect x={r.x} y={r.y} width={r.w} height="1" fill={r.fill} />{/each}
              </g>
            {/each}
          </g>
        {/each}
      </svg>
      <!-- Estela de polvo de estrellas -->
      {#each [0, 1, 2, 3, 4, 5] as i (i)}
        <i class="dust" style="--i:{i}; --s:{scale}px"></i>
      {/each}
    </button>
    {#if bubble}<span class="bubble">¡Jo, jo, jo!</span>{/if}
  </div>
{/if}

{#each gifts as g (g.id)}
  <span class="gift" style="left:{g.x}px; top:{g.y}px"><PixelArt sprite={gift} scale={scale} /></span>
{/each}

<style>
  .flyer {
    position: fixed;
    left: 0;
    z-index: 30;
    pointer-events: none;
    will-change: transform;
  }
  .santa {
    position: relative;
    display: block;
    pointer-events: auto;
    animation: bob 1.4s ease-in-out infinite alternate;
    filter: drop-shadow(0 3px 0 rgba(0, 0, 0, 0.15));
  }
  @keyframes bob {
    to {
      transform: translateY(-8px);
    }
  }
  .frame {
    animation: frame 0.5s steps(1) infinite;
  }
  .frame.second {
    animation-delay: -0.25s;
  }
  @keyframes frame {
    0% {
      opacity: 1;
    }
    50% {
      opacity: 0;
    }
  }
  .dust {
    position: absolute;
    left: calc(var(--i) * -9px - 4px);
    top: calc(55% + var(--i) * 3px);
    width: var(--s);
    height: var(--s);
    background: #ffe27a;
    box-shadow: 0 0 6px #ffd84a;
    animation: dust 0.9s steps(3) infinite;
    animation-delay: calc(var(--i) * -0.15s);
  }
  @keyframes dust {
    0% {
      opacity: 1;
      transform: translateY(0);
    }
    100% {
      opacity: 0;
      transform: translateY(10px);
    }
  }
  .bubble {
    position: absolute;
    left: 30px;
    top: -34px;
    padding: 5px 10px;
    background: #fff;
    color: #b51f2e;
    font-weight: 900;
    font-size: 14px;
    border: 2px solid #2b1720;
    border-radius: 4px;
    box-shadow: 3px 3px 0 #2b1720;
    white-space: nowrap;
    animation: pop 0.25s steps(3);
  }
  @keyframes pop {
    from {
      transform: scale(0.4);
    }
  }
  .gift {
    position: fixed;
    z-index: 30;
    pointer-events: none;
    animation: fall 2.6s cubic-bezier(0.45, 0, 0.8, 0.6) forwards;
  }
  @keyframes fall {
    0% {
      transform: translateY(0) rotate(0);
      opacity: 1;
    }
    85% {
      opacity: 1;
    }
    100% {
      transform: translateY(80vh) rotate(25deg);
      opacity: 0;
    }
  }
</style>
