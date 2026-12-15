<script>
  import Icon from '../components/Icon.svelte';
  import { onMount, tick } from 'svelte';
  import { api, resource } from '../lib/api.js';
  import { checkInbox, inbox, markSeen, requestScorer } from '../lib/inbox.js';
  import { timeAgo } from '../lib/format.js';
  import { deviceId } from '../lib/usage.js';
  import { joinScorer, leaveScorer, refreshScorer, scorer } from '../lib/scorer.js';
  import { go, route } from '../lib/router.js';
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

  // --- funciones extra: código de anotador y solicitud ---
  let code = $state('');
  let joining = $state(false);
  const req = $derived($inbox.request);
  let reqOpen = $state(false);
  let reqForm = $state({ name: '', category_id: '', note: '', website: '' });
  let requesting = $state(false);
  let extraEl;

  // --- buzón: respuestas del club (solo de este móvil) ---
  let fresh = $state(new Set()); // las que eran nuevas al entrar: siguen marcadas mientras se ve la pantalla
  const replies = $derived($inbox.replies);

  onMount(async () => {
    refreshScorer();
    const box = await checkInbox({ force: true });
    fresh = new Set(box.replies.filter((r) => !r.seen).map((r) => r.id));
    const rejected = box.request?.status === 'rejected' && !box.request.seen;
    if (fresh.size || rejected) setTimeout(() => markSeen({ replies: [...fresh], notice: rejected }), 1500);
    // Desde el Marcador: «Solicitar ser anotador/a» abre aquí el formulario
    if ($route.query.get('anotador')) {
      if (!box.request || box.request.status === 'rejected') reqOpen = true;
      await tick();
      extraEl?.scrollIntoView({ block: 'start', behavior: 'smooth' });
    }
  });

  async function sendRequest(e) {
    e.preventDefault();
    if (reqForm.website) return;
    if (reqForm.name.trim().length < 2) {
      toast('Escribe tu nombre', 'error');
      return;
    }
    requesting = true;
    try {
      await requestScorer({ name: reqForm.name.trim(), category_id: Number(reqForm.category_id) || null, note: reqForm.note.trim() });
      reqOpen = false;
      toast('Solicitud enviada. Te avisaremos aquí cuando esté aprobada', 'ok', 5000);
    } catch (err) {
      toast(err.message, 'error');
    } finally {
      requesting = false;
    }
  }

  function editRequest() {
    reqForm = { ...reqForm, name: req?.name || reqForm.name };
    reqOpen = true;
  }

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
      await api('/api/feedback', { method: 'POST', json: { ...form, device: deviceId() } });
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

  {#if replies.length}
    <h2 class="section-title msgs-title">Tus mensajes</h2>
    <div class="msgs">
      {#each replies as r (r.id)}
        <div class="card msg" class:new={fresh.has(r.id)} in:fly={{ y: 12 }}>
          <p class="mine"><span class="muted small">Escribiste {timeAgo(r.created_at)}:</span> {r.message}</p>
          <div class="answer">
            <span class="who">
              <Icon name="club" size={16} /> Respuesta del club
              {#if fresh.has(r.id)}<span class="chip brand">Nueva</span>{/if}
              <span class="muted small when">{timeAgo(r.replied_at)}</span>
            </span>
            <p>{r.reply}</p>
          </div>
        </div>
      {/each}
    </div>
  {/if}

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
      <p class="muted small">Las respuestas a tus mensajes y tu solicitud de anotador se asocian a ese número aleatorio, no a ti: solo las ve este móvil y se borran a los 6 meses.</p>
    </div>
  </div>

  <h2 class="section-title">Comentarios y mejoras</h2>
  {#if sent}
    <div class="card thanks" in:pop>
      <span class="big">💚</span>
      <b>¡Gracias por escribir!</b>
      <p class="muted">Lo leeré en cuanto pueda. Recuerda que esto se hace en ratos libres, así que puede tardar un poco.</p>
      <p class="muted small">Si te respondemos, lo verás aquí, en <b>Club → Tus mensajes</b>, con un punto verde en la pestaña Club.</p>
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
          <span class="hint">No hace falta: te responderemos aquí, en la app. Solo si prefieres que te escribamos por fuera.</span>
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

  <h2 class="section-title" id="anotador" bind:this={extraEl}>Funciones extra</h2>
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
      <div class="extra-on">
        <span class="key soft"><Icon name="score" size={20} /></span>
        <div>
          <b>¿Quieres retransmitir los partidos?</b>
          <p class="muted">Para emitir el marcador en directo a las familias y publicar los resultados hace falta ser <b>anotador/a del club</b>. Pídelo aquí: no hace falta registrarse.</p>
        </div>
      </div>
      {#if req?.status === 'pending' && !reqOpen}
        <div class="req-state" in:fly={{ y: 8 }}>
          <p>⏳ <b>Solicitud enviada</b> como «{req.name}».</p>
          <p class="muted">El administrador la revisará. Cuando la apruebe, este móvil quedará activado solo y te avisaremos al abrir la app.</p>
          <button class="link" onclick={editRequest}>Cambiar los datos</button>
        </div>
      {:else if req?.status === 'rejected' && !reqOpen}
        <div class="req-state rejected" in:fly={{ y: 8 }}>
          <p><b>Tu solicitud no se ha aprobado.</b></p>
          {#if req.message}<p>«{req.message}»</p>{/if}
          <button class="btn small ghost" onclick={editRequest}>Volver a solicitarlo</button>
        </div>
      {:else if reqOpen}
        <form class="req-form" onsubmit={sendRequest} in:fly={{ y: 8 }}>
          <div class="field">
            <label for="rq-name">Tu nombre</label>
            <input id="rq-name" class="input" bind:value={reqForm.name} maxlength="100" autocomplete="given-name" required />
            <span class="hint">Las familias lo verán en los directos («Emite …»). Vale con el nombre de pila.</span>
          </div>
          {#if allCats.length}
            <div class="field">
              <label for="rq-cat">Equipo <span class="opt">(opcional)</span></label>
              <select id="rq-cat" class="input" bind:value={reqForm.category_id}>
                <option value="">—</option>
                {#each allCats as c (c.id)}<option value={c.id}>{c.name}</option>{/each}
              </select>
            </div>
          {/if}
          <div class="field">
            <label for="rq-note">Comentario <span class="opt">(opcional)</span></label>
            <input id="rq-note" class="input" bind:value={reqForm.note} maxlength="300" placeholder="Para que el club sepa quién eres" />
          </div>
          <input class="hp" tabindex="-1" autocomplete="off" bind:value={reqForm.website} aria-hidden="true" />
          <div class="row-btns">
            <button type="button" class="btn ghost" onclick={() => (reqOpen = false)}>Cancelar</button>
            <button class="btn primary" disabled={requesting}><Icon name="send" size={16} /> {requesting ? 'Enviando…' : 'Enviar solicitud'}</button>
          </div>
        </form>
      {:else}
        <button class="btn primary wide" onclick={() => (reqOpen = true)}><Icon name="key" size={18} /> Solicitar ser anotador/a</button>
      {/if}
      <p class="muted small have-code">¿Ya te ha dado el administrador un código? Escríbelo aquí:</p>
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
  .key.soft {
    background: var(--brand-soft);
    color: var(--brand-text);
  }
  .have-code {
    padding-top: 10px;
    border-top: 1px solid var(--line);
  }
  .req-state {
    display: grid;
    gap: 6px;
    padding: 12px 14px;
    border-radius: 12px;
    background: var(--brand-soft);
    justify-items: start;
  }
  .req-state.rejected {
    background: rgba(242, 165, 22, 0.14);
  }
  .req-form {
    display: grid;
  }
  .req-form .field:last-of-type {
    margin-bottom: 10px;
  }
  .row-btns {
    display: grid;
    grid-template-columns: 1fr 1.6fr;
    gap: 8px;
  }
  .link {
    font: inherit;
    font-size: 13.5px;
    font-weight: 650;
    color: var(--brand-text);
    text-decoration: underline;
    padding: 4px 0;
  }
  .msgs {
    display: grid;
    gap: 10px;
  }
  .msgs-title {
    margin-top: 22px;
  }
  .msg {
    padding: 14px 16px;
    display: grid;
    gap: 10px;
    font-size: 14.5px;
    text-align: left;
  }
  .msg.new {
    outline: 2px solid var(--brand);
  }
  .msg p {
    margin: 0;
    line-height: 1.45;
  }
  .mine {
    color: var(--muted);
  }
  .answer {
    display: grid;
    gap: 4px;
    padding: 10px 12px;
    border-radius: 12px;
    background: var(--brand-soft);
  }
  .answer p {
    white-space: pre-line;
  }
  .who {
    display: flex;
    align-items: center;
    gap: 6px;
    font-weight: 750;
    color: var(--brand-text);
    font-size: 13.5px;
  }
  .when {
    margin-left: auto;
    font-weight: 500;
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
