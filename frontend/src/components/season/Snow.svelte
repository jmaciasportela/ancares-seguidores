<script>
  import { onMount } from 'svelte';

  /**
   * Nieve en píxeles: copos cuadrados (y alguno en cruz) que caen balanceándose.
   * Pocos copos y un solo canvas: casi no gasta batería. Se para con la app en
   * segundo plano y no se pinta con «reducir movimiento».
   */
  let { density = 1 } = $props();
  let canvas;

  onMount(() => {
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const ctx = canvas.getContext('2d');
    let w = 0;
    let h = 0;
    let flakes = [];
    let raf = 0;
    let last = 0;

    const make = (top = false) => {
      const size = Math.random() < 0.15 ? 3 : Math.random() < 0.5 ? 2 : 1; // en «píxeles» de 2 px
      return {
        x: Math.random() * w,
        y: top ? -10 - Math.random() * 40 : Math.random() * h,
        size,
        cross: size === 3,
        vy: 14 + size * 9 + Math.random() * 12,
        sway: 6 + Math.random() * 14,
        phase: Math.random() * Math.PI * 2,
        speed: 0.6 + Math.random() * 0.9,
      };
    };

    function resize() {
      const dpr = Math.min(devicePixelRatio || 1, 2);
      w = innerWidth;
      h = innerHeight;
      canvas.width = w * dpr;
      canvas.height = h * dpr;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      const count = Math.round(Math.min(90, (w * h) / 7000) * density);
      flakes = Array.from({ length: count }, () => make());
    }

    // Píxel con sombra azulada abajo a la derecha: se ve también sobre fondo claro
    function px(x, y, p) {
      ctx.fillStyle = 'rgba(70, 110, 160, 0.35)';
      ctx.fillRect(x + p / 2, y + p / 2, p, p);
      ctx.fillStyle = '#ffffff';
      ctx.fillRect(x, y, p, p);
    }

    function frame(t) {
      const dt = Math.min((t - (last || t)) / 1000, 0.05);
      last = t;
      ctx.clearRect(0, 0, w, h);
      const P = 2;
      for (const f of flakes) {
        f.y += f.vy * dt;
        f.phase += dt * f.speed;
        if (f.y > h + 10) Object.assign(f, make(true));
        const x = Math.round((f.x + Math.sin(f.phase) * f.sway) / P) * P;
        const y = Math.round(f.y / P) * P;
        if (f.cross) {
          px(x, y - P, P);
          px(x - P, y, P);
          px(x, y, P);
          px(x + P, y, P);
          px(x, y + P, P);
        } else {
          px(x, y, P * f.size);
        }
      }
      raf = requestAnimationFrame(frame);
    }

    function visibility() {
      cancelAnimationFrame(raf);
      last = 0;
      if (document.visibilityState === 'visible') raf = requestAnimationFrame(frame);
    }

    resize();
    raf = requestAnimationFrame(frame);
    addEventListener('resize', resize);
    document.addEventListener('visibilitychange', visibility);
    return () => {
      cancelAnimationFrame(raf);
      removeEventListener('resize', resize);
      document.removeEventListener('visibilitychange', visibility);
    };
  });
</script>

<canvas bind:this={canvas} class="snow" aria-hidden="true"></canvas>

<style>
  .snow {
    position: fixed;
    inset: 0;
    width: 100vw;
    height: 100dvh;
    z-index: 25;
    pointer-events: none;
    image-rendering: pixelated;
  }
</style>
