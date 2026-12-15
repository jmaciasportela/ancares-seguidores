<script>
  import { onMount } from 'svelte';
  import Icon from '../../components/Icon.svelte';
  import { api } from '../../lib/api.js';
  import { timeAgo } from '../../lib/format.js';
  import { fly } from '../../lib/motion.js';
  import { toast } from '../../lib/toast.js';

  const KIND = { error: '🐞 Error', mejora: '💡 Mejora', otro: '💬 Otro' };
  let items = $state([]);
  let loading = $state(true);
  let email = $state(null);
  let testing = $state(false);
  let testError = $state(null);
  let testOk = $state(false);

  onMount(async () => {
    try {
      [items, email] = await Promise.all([api('/api/admin/feedback'), api('/api/admin/email')]);
    } catch (err) {
      toast(err.message, 'error');
    } finally {
      loading = false;
    }
  });

  async function testEmail() {
    testing = true;
    testError = null;
    testOk = false;
    try {
      const r = await api('/api/admin/email/test', { method: 'POST' });
      email = r;
      if (r.ok) testOk = true;
      else testError = r.error;
    } catch (err) {
      testError = err.message;
    } finally {
      testing = false;
    }
  }

  async function toggle(item) {
    const updated = await api(`/api/admin/feedback/${item.id}`, { method: 'PATCH', json: { read: !item.read } });
    items = items.map((i) => (i.id === item.id ? updated : i));
  }

  // Respuesta: llega al buzón de la app del móvil que envió el mensaje (Club → Tus mensajes)
  let replying = $state(null); // id del mensaje con el cuadro abierto
  let replyText = $state('');
  let sendingReply = $state(false);

  function openReply(item) {
    replying = item.id;
    replyText = item.reply || '';
  }

  async function sendReply(item) {
    sendingReply = true;
    try {
      const updated = await api(`/api/admin/feedback/${item.id}/reply`, { method: 'PUT', json: { reply: replyText } });
      items = items.map((i) => (i.id === item.id ? updated : i));
      replying = null;
      toast('Respuesta enviada: la verá en la app, en Club', 'ok', 4000);
    } catch (err) {
      toast(err.message, 'error', 5000);
    } finally {
      sendingReply = false;
    }
  }

  async function remove(item) {
    await api(`/api/admin/feedback/${item.id}`, { method: 'DELETE' });
    items = items.filter((i) => i.id !== item.id);
  }
</script>

{#if email}
  <div class="card email" class:off={!email.enabled}>
    <div class="email-head">
      <Icon name="send" size={18} />
      {#if email.enabled}
        <span>
          Avisos por email a <b>{email.to}</b>
          <span class="muted">· de {email.from} · {email.host}:{email.port} ({email.security})</span>
        </span>
      {:else}
        <span><b>Avisos por email desactivados.</b> Falta en el <code>.env</code>: {email.missing.join(', ')}</span>
      {/if}
    </div>
    {#if email.enabled}
      <button class="btn small" onclick={testEmail} disabled={testing}>{testing ? 'Enviando…' : 'Enviar email de prueba'}</button>
    {/if}
    {#if testError}<p class="email-error">{testError}</p>{/if}
    {#if testOk}
      <p class="email-ok">✓ El servidor aceptó el email. Si en unos minutos no llega, mira la carpeta de spam.</p>
    {/if}
  </div>
{/if}

{#if loading}
  <div class="skeleton" style="height:120px"></div>
{:else if !items.length}
  <div class="card empty"><Icon name="inbox" size={32} /><p>No hay comentarios todavía.</p></div>
{/if}

<div class="list">
  {#each items as item, i (item.id)}
    <article class="card fb" class:read={item.read} in:fly={{ y: 10, delay: i * 40 }}>
      <header>
        <span class="chip">{KIND[item.kind] || item.kind}</span>
        <span class="muted small">{timeAgo(item.created_at)}</span>
      </header>
      <p class="msg">{item.message}</p>
      {#if item.name || item.contact}
        <p class="muted small">{item.name || 'Anónimo'}{item.contact ? ` · ${item.contact}` : ''}</p>
      {/if}
      {#if item.reply && replying !== item.id}
        <div class="reply">
          <span class="small"><b>Tu respuesta</b> · {timeAgo(item.replied_at)} · {item.reply_seen ? '✓ vista por la familia' : 'pendiente de ver'}</span>
          <p>{item.reply}</p>
        </div>
      {/if}
      {#if replying === item.id}
        <div class="reply-form">
          <textarea class="input" bind:value={replyText} maxlength="4000" placeholder="Escribe la respuesta. La verá en la app, en Club → Tus mensajes."></textarea>
          <div class="actions">
            <button class="btn small primary" onclick={() => sendReply(item)} disabled={sendingReply || !replyText.trim()}>
              <Icon name="send" size={16} /> {sendingReply ? 'Enviando…' : 'Enviar respuesta'}
            </button>
            <button class="btn small ghost" onclick={() => (replying = null)}>Cancelar</button>
          </div>
        </div>
      {/if}
      {#if !item.can_reply}
        <p class="muted small">No se puede responder en la app: se envió con una versión anterior.</p>
      {/if}
      <div class="actions">
        {#if item.can_reply && replying !== item.id}
          <button class="btn small primary" onclick={() => openReply(item)}>
            <Icon name="send" size={16} /> {item.reply ? 'Cambiar respuesta' : 'Responder'}
          </button>
        {/if}
        <button class="btn small" onclick={() => toggle(item)}>
          <Icon name="check" size={16} />
          {item.read ? 'Marcar no leído' : 'Marcar leído'}
        </button>
        <button class="btn small danger" onclick={() => remove(item)} aria-label="Eliminar"><Icon name="trash" size={16} /></button>
      </div>
    </article>
  {/each}
</div>

<style>
  .list {
    display: grid;
    gap: 10px;
  }
  .email {
    display: grid;
    gap: 10px;
    padding: 12px 14px;
    margin-bottom: 14px;
    font-size: 14px;
  }
  .email.off {
    border-color: rgba(242, 165, 22, 0.6);
  }
  .email-head {
    display: flex;
    gap: 10px;
    align-items: flex-start;
  }
  .email-head :global(svg) {
    flex: none;
    margin-top: 2px;
    color: var(--brand);
  }
  .email .btn {
    justify-self: start;
  }
  .email-ok {
    margin: 0;
    color: var(--brand-strong);
    font-size: 13.5px;
  }
  .email-error {
    margin: 0;
    color: var(--danger);
    font-size: 13.5px;
  }
  code {
    font-size: 13px;
  }
  .fb {
    padding: 14px 16px;
    border-left: 4px solid var(--brand);
  }
  .fb.read {
    border-left-color: var(--line);
    opacity: 0.75;
  }
  header {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  .msg {
    white-space: pre-wrap;
    margin: 10px 0;
    line-height: 1.5;
  }
  .small {
    font-size: 13px;
    margin: 0;
  }
  .actions {
    display: flex;
    gap: 8px;
    margin-top: 10px;
  }
  .reply {
    display: grid;
    gap: 4px;
    margin-top: 10px;
    padding: 10px 12px;
    border-radius: 12px;
    background: var(--brand-soft);
  }
  .reply p {
    margin: 0;
    white-space: pre-wrap;
    line-height: 1.45;
  }
  .reply-form {
    margin-top: 10px;
  }
  .reply-form textarea {
    min-height: 90px;
  }
  .empty {
    display: grid;
    justify-items: center;
    padding: 30px;
    color: var(--muted);
  }
</style>
