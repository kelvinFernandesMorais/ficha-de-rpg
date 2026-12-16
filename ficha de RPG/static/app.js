(function () {
  'use strict';

  if (window.__ajaxNavInit) return;
  window.__ajaxNavInit = true;
  if (!('fetch' in window) || !('DOMParser' in window)) return;

  var SKIP = 'data-no-ajax';

  /* ------------------------------------------------------------------ *
   * Fila: requisições são aplicadas uma a uma, na ordem dos cliques.
   * Evita corrida na sessão do Flask (cookie) quando se clica rápido em +/-.
   * ------------------------------------------------------------------ */
  var queue = Promise.resolve();
  function enqueue(task) {
    queue = queue.then(task).catch(function (err) {
      if (window.console) console.error('[ajax-nav]', err);
    });
    return queue;
  }

  /* ------------------------------------------------------------------ *
   * Morph: sincroniza o DOM atual com o novo, reaproveitando os elementos
   * existentes (mantém foco, scroll, estado de campos, transições CSS).
   * ------------------------------------------------------------------ */
  function isControl(el) {
    var t = el.nodeName;
    return t === 'INPUT' || t === 'TEXTAREA' || t === 'SELECT';
  }

  // O usuário mexeu neste campo e ainda não enviou?
  function isDirty(el) {
    var tag = el.nodeName;
    if (tag === 'INPUT') {
      var type = (el.type || 'text').toLowerCase();
      if (type === 'hidden' || type === 'submit' || type === 'button' || type === 'file') return false;
      if (type === 'checkbox' || type === 'radio') return el.checked !== el.defaultChecked;
      return el.value !== el.defaultValue;
    }
    if (tag === 'TEXTAREA') return el.value !== el.defaultValue;
    if (tag === 'SELECT') {
      for (var i = 0; i < el.options.length; i++) {
        if (el.options[i].selected !== el.options[i].defaultSelected) return true;
      }
    }
    return false;
  }

  function syncAttrs(o, n) {
    var i, a;
    var oa = Array.prototype.slice.call(o.attributes);
    for (i = 0; i < oa.length; i++) {
      if (!n.hasAttribute(oa[i].name)) o.removeAttribute(oa[i].name);
    }
    var na = Array.prototype.slice.call(n.attributes);
    for (i = 0; i < na.length; i++) {
      a = na[i];
      if (o.getAttribute(a.name) !== a.value) o.setAttribute(a.name, a.value);
    }
  }

  // Chave de alinhamento: tag + id + primeira classe (estável entre estados,
  // ex.: "card-classe" e "card-classe selecionada" são o mesmo componente).
  function nodeKey(el) {
    var cls = (el.getAttribute('class') || '').trim().split(/\s+/)[0] || '';
    return el.nodeName + '#' + (el.getAttribute('id') || '') + '.' + cls;
  }

  var LOOKAHEAD = 16;

  // Alinha os filhos por chave (e não por posição): tolera elementos inseridos
  // ou removidos no meio (ex.: o aviso "salvo com sucesso" aparecendo no topo).
  function morphChildren(oldParent, newParent, ctx) {
    var newKids = Array.prototype.slice.call(newParent.childNodes);
    var cursor = oldParent.firstChild;
    var nx;

    for (var i = 0; i < newKids.length; i++) {
      var nn = newKids[i];
      if (nn.nodeName === 'SCRIPT') continue;       // nunca re-executa scripts

      var match = null;
      if (nn.nodeType === 1) {
        var key = nodeKey(nn), probe = cursor, steps = 0;
        while (probe && steps < LOOKAHEAD) {
          if (probe.nodeType === 1 && nodeKey(probe) === key) { match = probe; break; }
          probe = probe.nextSibling;
          steps++;
        }
      } else if (cursor && cursor.nodeType === nn.nodeType) {
        match = cursor;                              // texto/comentário: só o vizinho direto
      }

      if (match) {
        while (cursor !== match) {                   // nós antigos pulados = removidos
          nx = cursor.nextSibling;
          oldParent.removeChild(cursor);
          cursor = nx;
        }
        morphNode(match, nn, ctx);
        cursor = match.nextSibling;
      } else {
        oldParent.insertBefore(document.importNode(nn, true), cursor);   // cursor null => append
      }
    }

    while (cursor) {                                 // sobras antigas
      nx = cursor.nextSibling;
      oldParent.removeChild(cursor);
      cursor = nx;
    }
  }

  function morphNode(o, n, ctx) {
    if (o.nodeType !== 1) {                      // texto / comentário
      if (o.nodeValue !== n.nodeValue) o.nodeValue = n.nodeValue;
      return;
    }

    var control = isControl(o);
    // Campos de OUTROS formulários, editados e não enviados, são preservados.
    // Campos do formulário que acabou de ser enviado assumem o valor do servidor.
    var keep = control && !(ctx.form && ctx.form.contains(o)) && isDirty(o);
    var kept = null;
    if (keep) {
      if (o.nodeName === 'SELECT') kept = { v: o.value };
      else if (o.type === 'checkbox' || o.type === 'radio') kept = { c: o.checked };
      else kept = { v: o.value };
    }

    syncAttrs(o, n);

    if (o.nodeName === 'TEXTAREA') {
      o.defaultValue = n.defaultValue;
      o.value = keep ? kept.v : n.value;
    } else {
      morphChildren(o, n, ctx);
    }

    if (o.nodeName === 'INPUT') {
      var type = (o.type || 'text').toLowerCase();
      if (type === 'checkbox' || type === 'radio') {
        o.checked = keep ? kept.c : n.hasAttribute('checked');
      } else if (type !== 'file' && type !== 'submit' && type !== 'button') {
        o.value = keep ? kept.v : (n.getAttribute('value') || '');
      }
    } else if (o.nodeName === 'SELECT') {
      if (keep) {
        o.value = kept.v;
      } else {
        var sel = -1;
        for (var i = 0; i < n.options.length; i++) {
          if (n.options[i].hasAttribute('selected')) sel = i;
        }
        o.selectedIndex = sel >= 0 ? sel : 0;
      }
    }

    // Mantém o estado "desabilitado" coerente com o servidor.
    if ('disabled' in o && o.disabled !== n.hasAttribute('disabled')) {
      o.disabled = n.hasAttribute('disabled');
    }
  }

  function applyDocument(doc, form) {
    var x = window.pageXOffset, y = window.pageYOffset;

    if (doc.title) document.title = doc.title;
    syncAttrs(document.body, doc.body);
    morphChildren(document.body, doc.body, { form: form || null });

    // Garantia extra: a posição de rolagem nunca muda por causa do morph.
    try { window.scrollTo(x, y); } catch (e) { /* ambientes sem scrollTo */ }

    // Única exceção: se o envio de um formulário voltou com uma mensagem de
    // ERRO fora da área visível, rola até ela (senão o usuário não a vê).
    if (form) {
      var erro = document.querySelector('.alerta-erro');
      if (erro && erro.scrollIntoView) {
        var r = erro.getBoundingClientRect();
        if (r.top < 0 || r.bottom > (window.innerHeight || document.documentElement.clientHeight)) {
          erro.scrollIntoView({ behavior: 'smooth', block: 'center' });
        }
      }
    }
  }

  /* ------------------------------------------------------------------ *
   * Requisição + aplicação
   * ------------------------------------------------------------------ */
  function nativeSubmit(form, submitter) {
    var extra = null;
    if (submitter && submitter.name) {
      extra = document.createElement('input');
      extra.type = 'hidden';
      extra.name = submitter.name;
      extra.value = submitter.value;
      form.appendChild(extra);
    }
    HTMLFormElement.prototype.submit.call(form);   // não dispara o evento submit
  }

  function buildFormData(form, submitter) {
    var fd;
    try {
      fd = new FormData(form, submitter || undefined);
    } catch (e) {
      fd = new FormData(form);
      if (submitter && submitter.name) fd.append(submitter.name, submitter.value);
    }
    var params = new URLSearchParams();
    fd.forEach(function (value, key) {
      if (typeof value === 'string') params.append(key, value);
    });
    return params;
  }

  function visit(url, opts) {
    opts = opts || {};
    var method = opts.method || 'GET';
    var form = opts.form || null;

    function fallback() {
      if (form) return nativeSubmit(form, opts.submitter);
      window.location.assign(url);
    }

    document.body.setAttribute('aria-busy', 'true');

    var headers = { 'X-Requested-With': 'fetch', 'Accept': 'text/html' };
    var body = null;
    if (opts.body) {
      body = String(opts.body);      // corpo urlencoded explícito, igual ao submit nativo
      headers['Content-Type'] = 'application/x-www-form-urlencoded;charset=UTF-8';
    }

    return fetch(url, {
      method: method,
      body: body,
      credentials: 'same-origin',
      redirect: 'follow',
      headers: headers
    }).then(function (res) {
      var type = res.headers.get('content-type') || '';
      var finalUrl = new URL(res.url || url, window.location.href);

      if (!res.ok || type.indexOf('text/html') === -1) {
        fallback();
        return;
      }
      // Servidor mandou para OUTRA página (ex.: salvar ficha -> lista de fichas):
      // aí sim é uma navegação de verdade.
      if (finalUrl.pathname !== window.location.pathname) {
        window.location.assign(finalUrl.href);
        return;
      }

      return res.text().then(function (html) {
        var doc = new DOMParser().parseFromString(html, 'text/html');
        applyDocument(doc, form);

        var mode = opts.history || 'replace';
        if (finalUrl.href !== window.location.href) {
          if (mode === 'push') window.history.pushState({ ajax: 1 }, '', finalUrl.href);
          else if (mode === 'replace') window.history.replaceState(window.history.state, '', finalUrl.href);
        }
        currentKey = window.location.pathname + window.location.search;
      });
    }, function () {
      fallback();                                  // erro de rede: comportamento nativo
    }).then(function () {
      document.body.removeAttribute('aria-busy');
    }, function (err) {
      document.body.removeAttribute('aria-busy');
      throw err;
    });
  }

  /* ------------------------------------------------------------------ *
   * Formulários
   * ------------------------------------------------------------------ */
  document.addEventListener('submit', function (ev) {
    var form = ev.target;
    if (ev.defaultPrevented) return;
    if (!form || form.nodeName !== 'FORM' || form.hasAttribute(SKIP)) return;

    var submitter = ev.submitter || null;
    var target = (submitter && submitter.getAttribute('formtarget')) || form.getAttribute('target');
    if (target && target !== '_self') return;

    var method = ((submitter && submitter.getAttribute('formmethod')) || form.getAttribute('method') || 'GET').toUpperCase();
    var actionAttr = (submitter && submitter.getAttribute('formaction')) || form.getAttribute('action') || window.location.href;
    var url = new URL(actionAttr, window.location.href);
    if (url.origin !== window.location.origin) return;

    ev.preventDefault();
    var params = buildFormData(form, submitter);

    enqueue(function () {
      if (method === 'POST') {
        return visit(url.href, { method: 'POST', body: params, form: form, submitter: submitter, history: 'replace' });
      }
      params.forEach(function (v, k) { url.searchParams.set(k, v); });
      return visit(url.href, { form: form, submitter: submitter, history: 'push' });
    });
  });

  /* ------------------------------------------------------------------ *
   * Links para a MESMA página (ex.: EDITAR / FECHAR EDIÇÃO).
   * Links para outras páginas continuam navegando normalmente.
   * ------------------------------------------------------------------ */
  document.addEventListener('click', function (ev) {
    if (ev.defaultPrevented || ev.button !== 0) return;
    if (ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.altKey) return;

    var a = ev.target && ev.target.closest ? ev.target.closest('a[href]') : null;
    if (!a || a.hasAttribute(SKIP) || a.hasAttribute('download')) return;
    if (a.target && a.target !== '_self') return;

    var url = new URL(a.href, window.location.href);
    if (url.origin !== window.location.origin) return;
    if (url.pathname !== window.location.pathname) return;
    if (url.search === window.location.search && url.hash) return;   // âncora pura

    ev.preventDefault();
    enqueue(function () { return visit(url.href, { history: 'push' }); });
  });

  /* Botão voltar/avançar entre estados criados por este script */
  var currentKey = window.location.pathname + window.location.search;
  window.addEventListener('popstate', function () {
    var key = window.location.pathname + window.location.search;
    if (key === currentKey) return;
    enqueue(function () { return visit(window.location.href, { history: 'none' }); });
  });
})();