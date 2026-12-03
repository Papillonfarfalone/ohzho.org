/* Panneau « 3 portes » — ouverture au survol (souris), au clic et au clavier */
(function () {
  var header = document.querySelector('.site-header');
  var panel = document.getElementById('portes');
  if (!header || !panel) return;
  var tops = header.querySelectorAll('.top-link');
  var toggle = header.querySelector('.menu-toggle');
  var doors = panel.querySelectorAll('.door');
  var fine = window.matchMedia('(hover: hover) and (pointer: fine)');
  var timer;

  function mark(key) {
    doors.forEach(function (d) { d.classList.toggle('is-active', d.dataset.door === key); });
    tops.forEach(function (t) {
      var on = t.dataset.door === key;
      t.classList.toggle('is-active', on);
      t.setAttribute('aria-expanded', on ? 'true' : 'false');
    });
  }
  function open(key) {
    clearTimeout(timer);
    panel.hidden = false;
    header.style.setProperty('--hdr', header.getBoundingClientRect().bottom + 'px');
    document.documentElement.style.setProperty('--hdr', header.querySelector('.bar').getBoundingClientRect().bottom + 'px');
    mark(key || null);
    if (toggle) toggle.setAttribute('aria-expanded', 'true');
    if (window.innerWidth <= 860) document.body.classList.add('menu-open');
  }
  function close() {
    clearTimeout(timer);
    panel.hidden = true;
    mark(null);
    if (toggle) toggle.setAttribute('aria-expanded', 'false');
    document.body.classList.remove('menu-open');
  }
  function isOpen() { return !panel.hidden; }

  tops.forEach(function (t) {
    t.addEventListener('click', function (e) {
      // 1er clic : ouvre le panneau ; 2e clic sur la même porte : suit le lien
      if (isOpen() && t.classList.contains('is-active')) return;
      e.preventDefault();
      open(t.dataset.door);
    });
    t.addEventListener('mouseenter', function () { if (fine.matches) { clearTimeout(timer); timer = setTimeout(function () { open(t.dataset.door); }, 120); } });
    t.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowDown') { e.preventDefault(); open(t.dataset.door); var d = panel.querySelector('.door[data-door="' + t.dataset.door + '"] .door-title a'); if (d) d.focus(); }
    });
  });
  doors.forEach(function (d) { d.addEventListener('mouseenter', function () { if (fine.matches) mark(d.dataset.door); }); });
  header.addEventListener('mouseleave', function () { if (fine.matches) { clearTimeout(timer); timer = setTimeout(close, 250); } });
  header.addEventListener('mouseenter', function () { if (isOpen()) clearTimeout(timer); });
  if (toggle) toggle.addEventListener('click', function () { isOpen() ? close() : open(null); });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && isOpen()) { var a = header.querySelector('.top-link.is-active') || toggle; close(); if (a) a.focus(); }
  });
  document.addEventListener('click', function (e) { if (isOpen() && !header.contains(e.target)) close(); });
  header.addEventListener('focusout', function (e) { if (e.relatedTarget && !header.contains(e.relatedTarget)) close(); });
})();

