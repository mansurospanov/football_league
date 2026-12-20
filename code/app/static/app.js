// Футбольная лига: карточка игрока, автоотправка фильтров, подтверждение удаления
(function () {
  'use strict';

  var ov = document.getElementById('ov');
  var fc = document.getElementById('fc');
  var lastFocus = null;
  var STATS = [['pace', 'Скорость'], ['shooting', 'Удар'], ['passing', 'Пас'],
               ['dribbling', 'Дриблинг'], ['defending', 'Защита'], ['physical', 'Физика']];

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }

  function tier(o) {
    var gold = +ov.dataset.gold, silver = +ov.dataset.silver;
    return o >= gold ? 'g' : o >= silver ? 's' : 'b';
  }

  function render(p) {
    var rows = STATS.map(function (s) {
      var v = p[s[0]];
      return '<div class="sr"><span>' + s[1] + '</span><b>' + esc(v) + '</b>' +
             '<div class="bar2"><i style="width:' + Math.max(0, Math.min(100, +v)) + '%"></i></div></div>';
    }).join('');
    fc.className = 'fc ' + tier(p.overall);
    fc.innerHTML =
      '<button type="button" class="x" aria-label="Закрыть">&times;</button>' +
      '<div class="fh"><div class="fo">' + esc(p.overall) + '<small>' + esc((p.position || '').trim()) + '</small></div>' +
      '<div class="fn">' + esc(p.full_name) + '<span>' + esc(p.team) + ', номер ' + esc(p.shirt_number) + '</span></div></div>' +
      rows +
      '<div class="tri"><div><b>' + esc(p.overall) + '</b>Текущий OVR</div>' +
      '<div><b>' + esc(p.potential) + '</b>Потенциал</div>' +
      '<div><b>' + esc(p.age == null ? '—' : p.age) + '</b>Возраст</div></div>' +
      '<p class="season">Голы: ' + esc(p.goals) + ', передачи: ' + esc(p.assists) +
      ', жёлтые: ' + esc(p.yellow_cards) + ', красные: ' + esc(p.red_cards) + '</p>';
  }

  function openCard(id) {
    lastFocus = document.activeElement;
    fetch('/players/' + encodeURIComponent(id) + '.json', { headers: { Accept: 'application/json' } })
      .then(function (r) { if (!r.ok) { throw new Error('HTTP ' + r.status); } return r.json(); })
      .then(function (p) {
        render(p);
        ov.hidden = false;
        fc.querySelector('.x').focus();
      })
      .catch(function () { window.alert('Не удалось загрузить карточку игрока.'); });
  }

  function closeCard() {
    if (!ov || ov.hidden) { return; }
    ov.hidden = true;
    if (lastFocus && lastFocus.focus) { lastFocus.focus(); }
  }

  if (ov) {
    document.addEventListener('click', function (e) {
      var t = e.target.closest('[data-player]');
      if (t) { e.preventDefault(); openCard(t.dataset.player); return; }
      if (e.target === ov || e.target.closest('.x')) { closeCard(); }
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') { closeCard(); }
      if (e.key === 'Enter' && e.target.matches && e.target.matches('tr[data-player]')) { openCard(e.target.dataset.player); }
    });
  }

  // выпадающие списки фильтров отправляют форму сразу
  document.querySelectorAll('[data-autosubmit]').forEach(function (el) {
    el.addEventListener('change', function () { el.form.submit(); });
  });

  // подтверждение опасных действий
  document.querySelectorAll('form[data-confirm]').forEach(function (f) {
    f.addEventListener('submit', function (e) {
      if (!window.confirm(f.dataset.confirm)) { e.preventDefault(); }
    });
  });

  // в форме гола: автор передачи только из команды забившего
  var goal = document.getElementById('goal-player');
  var assist = document.getElementById('goal-assist');
  if (goal && assist) {
    var sync = function () {
      var opt = goal.options[goal.selectedIndex];
      var team = opt ? opt.dataset.team : '';
      Array.prototype.forEach.call(assist.options, function (o) {
        if (!o.value) { return; }
        o.disabled = !team || o.dataset.team !== team || o.value === goal.value;
        if (o.disabled && o.selected) { assist.value = ''; }
      });
    };
    goal.addEventListener('change', sync);
    sync();
  }
})();
