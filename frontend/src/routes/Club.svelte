<script>
  import Icon from '../components/Icon.svelte';
  import { onMount } from 'svelte';
  import { api, resource } from '../lib/api.js';
  import { joinScorer, leaveScorer, refreshScorer, scorer } from '../lib/scorer.js';
  import { go } from '../lib/router.js';
  import { fly, pop } from '../lib/motion.js';
  import { shareApp } from '../lib/share.js';
  import { toast } from '../lib/toast.js';
  import CategoryPicker from '../components/CategoryPicker.svelte';
  import { prefs, setPref, systemWantsContrast, visibleCategories } from '../lib/prefs.js';

  const version = __APP_VERSION__;

  // --- apariencia y Mis categorías: solo en este móvil ---
  const themes = [
    { id: 'auto', label: 'Automático' },
    { id: 'light', label: 'Claro' },
    { id: 'dark', label: 'Oscuro' },
  ];
  const home = resource('/api/home');
  const allCats = $derived($home.data?.categories || []);
  const mine = $derived($prefs.cats ? visibleCategories(allCats, $prefs.cats) : []);
  const highContrast = $derived($prefs.contrast === 'high' || ($prefs.contrast === 'auto' && systemWantsContrast()));
  let picking = $state(false);

  const socials = [
    { name: 'Instagram', handle: '@voleibolancares', icon: 'instagram', href: 'https://www.instagram.com/voleibolancares/', cls: 'ig' },
    { name: 'Facebook', handle: 'voleibolancares', icon: 'facebook', href: 'https://www.facebook.com/voleibolancares/', cls: 'fb' },
  ];

  const kinds = [
    { id: 'mejora', label: '💡 Idea o mejora' },
    { id: 'error', label: '🐞 Algo falla' },
    { id: 'otro', label: '💬 Otro' },
  ];

  let form = $state({ kind: 'mejora', name: '', contact: '', message: '', website: '' });
  let sending = $state(false);
  let sent = $state(false);

  // --- funciones extra: código de anotador ---
  let code = $state('');
  let joining = $state(false);
  onMount(refreshScorer);

  // Acceso al admin desde la app instalada (no hay barra de direcciones):
  // 5 toques seguidos sobre la versión. Con sesión de admin, enlace visible.
  let taps = [];
  function tapVersion() {
    const now = Date.now();
    taps = [...taps.filter((t) => now - t < 2500), now];
    if (taps.length >= 5) {
      taps = [];
      go('/admin');
    }
  }

  async function join(e) {
    e.preventDefault();
    joining = true;
    try {
      const r = await joinScorer(code);
      code = '';
      toast(`¡Hola, ${r.name}! Ya puedes publicar resultados provisionales`, 'ok', 4000);
    } catch (err) {
      toast(err.message, 'error');
    } finally {
      joining = false;
    }
  }

  async function submit(e) {
    e.preventDefault();
    if (form.message.trim().length < 3) {
      toast('Escribe un poco más 🙂', 'error');
      return;
    }
    sending = true;
    try {
      await api('/api/feedback', { method: 'POST', json: form });
      sent = true;
      form = { kind: 'mejora', name: '', contact: '', message: '', website: '' };
    } catch (err) {
      toast(err.message, 'error');
    } finally {
      sending = false;
    }
  }
</script>

<div class="page">
  <header class="club" in:fly={{ y: -10 }}>
    <img src="/logo-256.webp" alt="Escudo del Voleibol Ancares" width="120" height="120" in:pop />
    <h1>Voleibol Ancares</h1>
    <p class="muted">Sigue al club en sus redes</p>
  </header>

  <div class="socials">
    {#each socials as s, i}
      <a class="social card {s.cls}" href={s.href} target="_blank" rel="noopener" in:fly={{ y: 16, delay: 100 + i * 70 }}>
        <span class="ico"><Icon name={s.icon} size={24} /></span>
        <span class="txt"><b>{s.name}</b><span class="muted">{s.handle}</span></span>
        <Icon name="external" size={18} />
      </a>
    {/each}
  </div>

  <button class="btn ghost wide" onclick={shareApp}><Icon name="share" size={18} /> Compartir la app con otras familias</button>

  <h2 class="section-title">Sobre esta app</h2>
  <div class="card notice" in:fly={{ y: 16, delay: 200 }}>
    <Icon name="info" size={22} />
    <div>
      <p><b>App no oficial.</b> No pertenece al club ni a la federación: la ha hecho un padre del equipo en su tiempo libre para que las familias sigamos a nuestras jugadoras.</p>
      <p>Los datos salen de la <a href="https://fvcl.es" target="_blank" rel="noopener">Federación de Voleibol de Castilla y León</a> y se actualizan dos veces al día. Puede haber retrasos o errores; <b>si hay dudas, manda la web oficial</b>.</p>
      <p class="muted small">Se ofrece tal cual, sin garantía de ningún tipo.</p>
      <p class="muted small">Para saber cuántas familias la usan, la app envía un aviso anónimo (un número aleatorio del móvil, si está instalada y la versión). Sin nombres, sin IPs y sin publicidad; se borra a los 6 meses.</p>
    </div>
  </div>

  <h2 class="section-title">Comentarios y mejoras</h2>
  {#if sent}
    <div class="card thanks" in:pop>
      <span class="big">💚</span>
      <b>¡Gracias por escribir!</b>
      <p class="muted">Lo leeré en cuanto pueda. Recuerda que esto se hace en ratos libres, así que puede tardar un poco.</p>
      <button class="btn small" onclick={() => (sent = false)}>Enviar otro</button>
    </div>
  {:else}
    <form class="card feedback" onsubmit={submit}>
      <div class="kinds" role="radiogroup" aria-label="Tipo de comentario">
        {#each kinds as k}
          <button type="button" role="radio" aria-checked={form.kind === k.id} class:on={form.kind === k.id} onclick={() => (form.kind = k.id)}>
            {k.label}
          </button>
        {/each}
      </div>
      <div class="field">
        <label for="fb-msg">Mensaje</label>
        <textarea id="fb-msg" class="input" bind:value={form.message} maxlength="4000" placeholder="¿Qué te gustaría ver? ¿Algo no funciona bien?" required></textarea>
      </div>
      <div class="two">
        <div class="field">
          <label for="fb-name">Nombre <span class="opt">(opcional)</span></label>
          <input id="fb-name" class="input" bind:value={form.name} maxlength="100" autocomplete="name" />
        </div>
        <div class="field">
          <label for="fb-contact">Email o teléfono <span class="opt">(opcional)</span></label>
          <input id="fb-contact" class="input" bind:value={form.contact} maxlength="200" autocomplete="email" />
        </div>
      </div>
      <!-- honeypot anti-spam: invisible para personas -->
      <input class="hp" tabindex="-1" autocomplete="off" bind:value={form.website} aria-hidden="true" />
      <button class="btn primary wide" disabled={sending}>
        <Icon name="send" size={18} />
        {sending ? 'Enviando…' : 'Enviar'}
      </button>
    </form>
  {/if}

  <h2 class="section-title">Apariencia</h2>
  <div class="card prefs">
    <div class="pref">
      <span class="pref-label">Tema</span>
      <div class="segmented" role="radiogroup" aria-label="Tema">
        {#each themes as t (t.id)}
          <button role="radio" aria-checked={$prefs.theme === t.id} class:on={$prefs.theme === t.id} onclick={() => setPref({ theme: t.id })}>
            {t.label}
          </button>
        {/each}
      </div>
    </div>
    <label class="pref switch-row">
      <span>
        <b>Alto contraste</b>
        <span class="muted">Textos y bordes más marcados: para el sol o un pabellón con mucha luz.</span>
      </span>
      <input type="checkbox" role="switch" checked={highContrast} onchange={(e) => setPref({ contrast: e.currentTarget.checked ? 'high' : 'normal' })} />
    </label>
    {#if allCats.length > 1}
      <div class="pref switch-row">
        <span>
          <b>Mis categorías</b>
          <span class="muted ellipsis">{mine.length ? mine.map((c) => c.name).join(' · ') : 'Todas'}</span>
        </span>
        <button class="btn small ghost" onclick={() => (picking = true)}>Cambiar</button>
      </div>
    {/if}
    <p class="muted privacy">Se guarda solo en este móvil. No hay cuentas ni registros.</p>
  </div>
  <CategoryPicker open={picking} categories={allCats} onClose={() => (picking = false)} />

  <h2 class="section-title">Funciones extra</h2>
  <div class="card extra">
    {#if $scorer.scorer}
      <div class="extra-on">
        <span class="key"><Icon name="key" size={20} /></span>
        <div>
          <b>Eres anotador/a: {$scorer.name}</b>
          <p class="muted">Puedes publicar resultados provisionales desde el <a href="#/marcador">Marcador</a>.</p>
        </div>
      </div>
      <button class="btn small ghost" onclick={leaveScorer}>Desactivar en este móvil</button>
    {:else}
      <p class="muted">¿Te ha dado el administrador un código de anotador? Introdúcelo aquí para publicar resultados provisionales desde el Marcador.</p>
      <form class="code-form" onsubmit={join}>
        <input
          class="input code"
          bind:value={code}
          placeholder="XXXX-XXXX"
          autocomplete="off"
          autocapitalize="characters"
          spellcheck="false"
          maxlength="12"
          aria-label="Código de anotador"
          required
        />
        <button class="btn primary" disabled={joining || code.trim().length < 4}>{joining ? '…' : 'Activar'}</button>
      </form>
    {/if}
  </div>

  <p class="footer muted">
    Hecho con 💚 por familias del club ·
    <button class="version hit" onclick={tapVersion} aria-label="Versión {version}">v{version}</button>
    {#if $scorer.admin}· <a href="#/admin">Administración</a>{/if}
  </p>
</div>

<style>
  .club {
    display: grid;
    justify-items: center;
    text-align: center;
    gap: 4px;
    padding-top: calc(var(--safe-top) + 12px);
  }
  .club img {
    border-radius: 50%;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.18);
    margin-bottom: 10px;
  }
  h1 {
    font-size: 24px;
    font-weight: 850;
  }
  .club p {
    margin: 0;
  }
  .socials {
    display: grid;
    gap: 10px;
    margin: 22px 0 12px;
  }
  .social {
    display: flex;
    align-items: center;
    gap: 14px;
    padding: 12px 14px;
    color: var(--text);
    text-decoration: none;
    transition: transform 0.15s var(--ease-out);
  }
  .social:active {
    transform: scale(0.98);
  }
  .social > :global(svg) {
    color: var(--muted);
  }
  .ico {
    width: 46px;
    height: 46px;
    border-radius: 14px;
    display: grid;
    place-items: center;
    color: #fff;
  }
  .ig .ico {
    background: radial-gradient(circle at 30% 107%, #fdf497 0%, #fd5949 45%, #d6249f 60%, #285aeb 90%);
  }
  .fb .ico {
    background: #1877f2;
  }
  .txt {
    flex: 1;
    display: grid;
  }
  .txt span {
    font-size: 13.5px;
  }
  .wide {
    width: 100%;
  }
  .prefs {
    display: grid;
    gap: 4px;
    padding: 6px 16px 12px;
    text-align: left;
  }
  .pref {
    display: grid;
    gap: 8px;
    padding: 10px 0;
  }
  .pref + .pref {
    border-top: 1px solid var(--line);
  }
  .pref-label {
    font-weight: 700;
  }
  .segmented {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    padding: 4px;
    gap: 4px;
    border-radius: 14px;
    background: var(--surface-2);
  }
  .segmented button {
    min-height: 44px;
    border-radius: 10px;
    font-weight: 650;
    font-size: 14.5px;
    color: var(--muted);
    transition: background 0.2s, color 0.2s;
  }
  .segmented button.on {
    background: var(--surface);
    color: var(--text);
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.15);
    outline: 1px solid var(--line);
  }
  .switch-row {
    grid-template-columns: minmax(0, 1fr) auto;
    align-items: center;
    gap: 12px;
    min-height: 56px;
    cursor: pointer;
  }
  .switch-row > span {
    display: grid;
    gap: 2px;
    min-width: 0;
  }
  .switch-row .muted {
    font-size: 13px;
  }
  /* Interruptor */
  input[role='switch'] {
    appearance: none;
    width: 52px;
    height: 32px;
    margin: 0;
    border-radius: 999px;
    background: var(--line);
    position: relative;
    cursor: pointer;
    transition: background 0.2s;
  }
  input[role='switch']::after {
    content: '';
    position: absolute;
    top: 3px;
    left: 3px;
    width: 26px;
    height: 26px;
    border-radius: 50%;
    background: #fff;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.3);
    transition: transform 0.2s var(--ease-out);
  }
  input[role='switch']:checked {
    background: var(--brand);
  }
  input[role='switch']:checked::after {
    transform: translateX(20px);
  }
  input[role='switch']:focus-visible {
    outline: 3px solid var(--brand-soft);
    outline-offset: 2px;
  }
  .privacy {
    margin: 4px 0 0;
    font-size: 12.5px;
  }
  .notice {
    display: flex;
    gap: 12px;
    padding: 16px;
    font-size: 14.5px;
    line-height: 1.5;
  }
  .notice > :global(svg) {
    flex: none;
    color: var(--brand);
    margin-top: 2px;
  }
  .notice p {
    margin: 0 0 8px;
  }
  .notice p:last-child {
    margin: 0;
  }
  .small {
    font-size: 13px;
  }
  .feedback {
    padding: 16px;
  }
  .kinds {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-bottom: 16px;
  }
  .kinds button {
    min-height: 44px;
    padding: 8px 14px;
    border-radius: 999px;
    border: 1px solid var(--line);
    font-size: 14px;
    font-weight: 600;
    transition: all 0.2s;
  }
  .kinds button.on {
    background: var(--brand-soft);
    border-color: var(--brand);
    color: var(--brand-strong);
  }
  .two {
    display: grid;
    gap: 0 12px;
  }
  @media (min-width: 520px) {
    .two {
      grid-template-columns: 1fr 1fr;
    }
  }
  .opt {
    font-weight: 500;
    opacity: 0.8;
  }
  .hp {
    position: absolute;
    left: -9999px;
    width: 1px;
    height: 1px;
    opacity: 0;
  }
  .thanks {
    display: grid;
    justify-items: center;
    gap: 6px;
    padding: 24px 20px;
    text-align: center;
  }
  .thanks p {
    margin: 0 0 8px;
  }
  .big {
    font-size: 40px;
  }
  .extra {
    padding: 16px;
    display: grid;
    gap: 12px;
    font-size: 14.5px;
  }
  .extra p {
    margin: 0;
  }
  .extra-on {
    display: flex;
    gap: 12px;
    align-items: flex-start;
  }
  .key {
    width: 40px;
    height: 40px;
    border-radius: 12px;
    display: grid;
    place-items: center;
    flex: none;
    background: var(--brand);
    color: #fff;
  }
  .code-form {
    display: flex;
    gap: 8px;
  }
  .code {
    flex: 1;
    min-width: 0;
    font-family: ui-monospace, 'SF Mono', Menlo, monospace;
    font-size: 18px;
    letter-spacing: 0.12em;
    text-transform: uppercase;
  }
  .version {
    font: inherit;
    color: inherit;
    padding: 4px 2px;
    -webkit-user-select: none;
    user-select: none;
  }
  .footer {
    text-align: center;
    font-size: 12.5px;
    margin-top: 28px;
  }
</style>
