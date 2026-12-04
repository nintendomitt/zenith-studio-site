// Zénith Studio — küçük etkileşimler (kütüphane yok)
(function () {
  var doc = document.documentElement;

  // Menü (mobil)
  var btn = document.querySelector('.menu-btn');
  if (btn) {
    btn.addEventListener('click', function () {
      var open = doc.classList.toggle('menu-open');
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
      document.body.style.overflow = open ? 'hidden' : '';
    });
    document.querySelectorAll('.mobile-menu a').forEach(function (a) {
      a.addEventListener('click', function () {
        doc.classList.remove('menu-open');
        btn.setAttribute('aria-expanded', 'false');
        document.body.style.overflow = '';
      });
    });
  }

  // Kaydırınca üst menü çizgisi
  var header = document.querySelector('.site-header');
  var onScroll = function () {
    if (header) header.classList.toggle('is-scrolled', window.scrollY > 8);
  };
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  // Kayan şerit: ekranı dolduracak kadar çoğalt, tam bir grup boyu kaydır (geniş ekranda boşluk kalmaz)
  var reduceMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var tickers = [];
  document.querySelectorAll('.ticker__track').forEach(function (track) {
    var group = track.querySelector('.ticker__group');
    if (group) tickers.push({ track: track, group: group, anim: null, w: 0 });
  });
  function fillTickers() {
    tickers.forEach(function (t) {
      var w = t.group.getBoundingClientRect().width;
      if (!w) return;
      var need = Math.ceil(t.track.parentElement.clientWidth / w) + 1;
      for (var i = t.track.children.length; i < Math.max(need, 2); i++) {
        var clone = t.group.cloneNode(true);
        clone.setAttribute('aria-hidden', 'true');
        t.track.appendChild(clone);
      }
      if (reduceMotion || !t.track.animate || Math.abs(w - t.w) < 0.5) return;
      var progress = 0;
      if (t.anim && t.anim.effect) {
        var d = t.anim.effect.getTiming().duration;
        progress = ((t.anim.currentTime || 0) % d) / d;
        t.anim.cancel();
      }
      t.w = w;
      t.track.classList.add('is-js');
      var dur = w / 36 * 1000; // saniyede 36 piksel
      t.anim = t.track.animate(
        [{ transform: 'translate3d(0,0,0)' }, { transform: 'translate3d(' + (-w) + 'px,0,0)' }],
        { duration: dur, iterations: Infinity, easing: 'linear' }
      );
      t.anim.currentTime = progress * dur;
    });
  }
  fillTickers();
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(fillTickers);
  var tickerTimer;
  window.addEventListener('resize', function () {
    clearTimeout(tickerTimer);
    tickerTimer = setTimeout(fillTickers, 150);
  });

  // Görünme efekti
  var items = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) {
          e.target.classList.add('is-in');
          io.unobserve(e.target);
        }
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    items.forEach(function (el) { io.observe(el); });
  } else {
    items.forEach(function (el) { el.classList.add('is-in'); });
  }

  // Çalışma saatlerinde bugünü işaretle (0 = Pazar)
  var today = new Date().getDay();
  document.querySelectorAll('.hours tr[data-day]').forEach(function (tr) {
    if (tr.getAttribute('data-day').split(',').indexOf(String(today)) > -1) tr.classList.add('is-today');
  });

  // Yıl
  document.querySelectorAll('[data-year]').forEach(function (el) { el.textContent = new Date().getFullYear(); });

  // İletişim formu → WhatsApp mesajı (sunucuya hiçbir şey gönderilmez)
  var form = document.querySelector('#wa-form');
  if (form) {
    form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var f = new FormData(form);
      var ders = f.getAll('ders');
      var lines = ['Merhaba Zénith Studio, web sitenizden yazıyorum.'];
      if (f.get('ad')) lines.push('Adım: ' + f.get('ad'));
      if (ders.length) lines.push('İlgilendiğim ders: ' + ders.join(', '));
      if (f.get('tur')) lines.push('Ders türü: ' + f.get('tur'));
      if (f.get('zaman')) lines.push('Bana uyan zaman: ' + f.get('zaman'));
      if (f.get('not')) lines.push('Not: ' + f.get('not'));
      var url = 'https://wa.me/' + form.getAttribute('data-wa') + '?text=' + encodeURIComponent(lines.join('\n'));
      window.open(url, '_blank', 'noopener');
    });
  }
})();
