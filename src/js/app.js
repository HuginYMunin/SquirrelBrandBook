(function () {
  'use strict';
  var raiz = document.documentElement.dataset.raiz || '';
  var cuerpo = document.body;
  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };

  $$('.sec-abrir').forEach(function (b) {
    b.addEventListener('click', function () {
      var abierta = b.closest('.sec').classList.toggle('abierta');
      b.setAttribute('aria-expanded', abierta ? 'true' : 'false');
    });
  });
  var indice = $('.indice');
  try {
    var guardado = sessionStorage.getItem('bb-indice');
    if (guardado !== null) indice.scrollTop = +guardado;
    window.addEventListener('pagehide', function () { sessionStorage.setItem('bb-indice', indice.scrollTop); });
  } catch (e) {}
  var activo = $('.subs a.on') || $('.sec.actual .sec-fila a');
  if (activo) {
    var r = activo.getBoundingClientRect(), ir = indice.getBoundingClientRect();
    if (r.top < ir.top || r.bottom > ir.bottom) activo.scrollIntoView({ block: 'center' });
  }

  var menu = $('.menu');
  function ponerMenu(abierto) {
    cuerpo.classList.toggle('menu-abierto', abierto);
    menu.setAttribute('aria-expanded', abierto ? 'true' : 'false');
    menu.textContent = abierto ? 'Cerrar' : 'Índice';
  }
  menu.addEventListener('click', function () { ponerMenu(!cuerpo.classList.contains('menu-abierto')); });

  var aviso = $('.aviso'), reloj;
  function decir(texto) {
    aviso.textContent = texto;
    aviso.classList.add('ver');
    clearTimeout(reloj);
    reloj = setTimeout(function () { aviso.classList.remove('ver'); }, 1600);
  }
  document.addEventListener('click', function (e) {
    var b = e.target.closest('[data-copy]');
    if (!b) return;
    var valor = b.dataset.copy;
    function bien() { decir(valor + ' copiado'); }
    function mal() { decir('Copia a mano: ' + valor); }
    function antiguo() {
      var t = document.createElement('textarea');
      t.value = valor;
      t.setAttribute('readonly', '');
      t.style.position = 'fixed';
      t.style.opacity = '0';
      document.body.appendChild(t);
      t.select();
      var hecho = false;
      try { hecho = document.execCommand('copy'); } catch (err) { hecho = false; }
      t.remove();
      if (hecho) bien(); else mal();
    }
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(valor).then(bien, antiguo);
    else antiguo();
  });

  var visor = $('.visor'), imagen = document.createElement('img');
  visor.appendChild(imagen);
  document.addEventListener('click', function (e) {
    var a = e.target.closest('a.zoom');
    if (!a || e.metaKey || e.ctrlKey || !visor.showModal) return;
    e.preventDefault();
    var img = $('img', a);
    imagen.src = a.getAttribute('href');
    imagen.alt = img ? img.alt : '';
    visor.showModal();
  });
  $('.visor-cerrar').addEventListener('click', function () { visor.close(); });
  visor.addEventListener('click', function (e) { if (e.target === visor) visor.close(); });

  var q = $('#q'), resultados = $('#resultados'), sel = -1, docs = null;
  function normal(s) { return s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase(); }
  function esc(s) { return s.replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function cargar() {
    if (!docs) {
      docs = (window.INDICE_BUSQUEDA || []).map(function (d) {
        return { d: d, titulo: normal(d.n + ' ' + d.t + ' ' + d.s), texto: normal(d.x) };
      });
    }
    return docs;
  }
  function fragmento(bruto, texto, termino) {
    var i = texto.indexOf(termino);
    if (i < 0) return '';
    var desde = Math.max(0, i - 40), hasta = Math.min(bruto.length, i + termino.length + 70);
    return (desde ? '…' : '') + esc(bruto.slice(desde, i)) + '<mark>' + esc(bruto.slice(i, i + termino.length)) + '</mark>' + esc(bruto.slice(i + termino.length, hasta)) + (hasta < bruto.length ? '…' : '');
  }
  function buscar(valor) {
    var terminos = normal(valor).trim().split(/\s+/).filter(Boolean);
    sel = -1;
    if (!terminos.length) { resultados.hidden = true; indice.hidden = false; resultados.innerHTML = ''; return; }
    var aciertos = [];
    cargar().forEach(function (e) {
      var puntos = 0;
      for (var i = 0; i < terminos.length; i++) {
        var t = terminos[i], enTitulo = e.titulo.indexOf(t) >= 0, enTexto = e.texto.indexOf(t) >= 0;
        if (!enTitulo && !enTexto) return;
        puntos += (enTitulo ? 10 : 0) + (enTexto ? 1 : 0);
      }
      aciertos.push({ e: e, puntos: puntos });
    });
    aciertos.sort(function (a, b) { return b.puntos - a.puntos; });
    resultados.hidden = false; indice.hidden = true;
    if (!aciertos.length) {
      resultados.innerHTML = '<p class="nada">Nada con «' + esc(valor.trim()) + '». Prueba con otra palabra o usa el índice.</p>';
      return;
    }
    resultados.innerHTML = aciertos.slice(0, 30).map(function (a) {
      var d = a.e.d;
      return '<a href="' + raiz + d.u + '"><span class="r-cab"><span class="num">' + d.n + '</span><span>' + esc(d.t) + (d.s ? ' <span class="r-sec">· ' + esc(d.s) + '</span>' : '') + '</span></span>' +
        '<span class="r-frag">' + fragmento(d.x, a.e.texto, terminos[0]) + '</span></a>';
    }).join('');
  }
  q.addEventListener('input', function () { buscar(q.value); });
  q.addEventListener('keydown', function (e) {
    var enlaces = $$('a', resultados);
    if (e.key === 'Escape') { q.value = ''; buscar(''); q.blur(); return; }
    if (!enlaces.length) return;
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault();
      sel = (sel + (e.key === 'ArrowDown' ? 1 : enlaces.length - 1 + (sel < 0 ? 1 : 0))) % enlaces.length;
      enlaces.forEach(function (l, i) { l.classList.toggle('sel', i === sel); });
      enlaces[sel].scrollIntoView({ block: 'nearest' });
    } else if (e.key === 'Enter') {
      location.href = enlaces[Math.max(sel, 0)].href;
    }
  });
  document.addEventListener('keydown', function (e) {
    var escribiendo = /^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName);
    if ((e.key === '/' && !escribiendo) || ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k')) {
      e.preventDefault();
      if (getComputedStyle(menu).display !== 'none') ponerMenu(true);
      q.focus(); q.select();
    }
    if (e.key === 'Escape' && cuerpo.classList.contains('menu-abierto') && !visor.open) ponerMenu(false);
  });
})();
