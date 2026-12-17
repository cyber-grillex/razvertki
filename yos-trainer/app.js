'use strict';
/* YÖS Trainer — тренажёр для подготовки к TR-YÖS */

const SECTIONS = {
  math:  { name: 'Математика', icon: '🧮' },
  logic: { name: 'Логика (IQ)', icon: '🧩' },
};
const LETTERS = ['A', 'B', 'C', 'D', 'E'];
const SEC_PER_TASK = 90;
const MIN_N = 5, MAX_N = 50;
const KEY = 'yos-trainer-v1';

let TASKS = [];
const app = document.getElementById('app');

/* ---------- хранение ---------- */
function emptyData() {
  return { stats: { math: [0, 0], logic: [0, 0] }, history: [], mistakes: [], days: [] };
}
let data = load();
function load() {
  try {
    const d = JSON.parse(localStorage.getItem(KEY));
    if (!d || !d.stats) return emptyData();
    for (const k in SECTIONS) if (!d.stats[k]) d.stats[k] = [0, 0]; // перенос данных со старой версии
    delete d.stats.geom;
    return d;
  } catch (e) { return emptyData(); }
}
function save() {
  try { localStorage.setItem(KEY, JSON.stringify(data)); } catch (e) { /* хранилище недоступно — работаем без сохранения */ }
}
function today() {
  const d = new Date();
  return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
}
function record(task, ok) {
  const s = data.stats[task.sec];
  s[1]++; if (ok) s[0]++;
  if (!ok && !data.mistakes.includes(task.id)) data.mistakes.push(task.id);
  if (!data.days.includes(today())) data.days.push(today());
  save();
}
function streak() {
  const set = new Set(data.days);
  let n = 0; const d = new Date();
  if (!set.has(today())) d.setDate(d.getDate() - 1); // серия не рвётся, пока сегодня ещё не занимался
  while (true) {
    const k = d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
    if (!set.has(k)) break;
    n++; d.setDate(d.getDate() - 1);
  }
  return n;
}
function pct(a, b) { return b ? Math.round(a / b * 100) : 0; }
function totalPct() {
  let r = 0, t = 0;
  for (const k in data.stats) { r += data.stats[k][0]; t += data.stats[k][1]; }
  return pct(r, t);
}

/* ---------- утилиты ---------- */
function shuffle(arr) { // Фишер–Йетс
  const a = arr.slice();
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
}
function esc(s) { return String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c])); }
function fmtTime(s) { return Math.floor(s / 60) + ':' + String(s % 60).padStart(2, '0'); }
function render(html) { app.innerHTML = html; window.scrollTo(0, 0); }
function header(title, back = 'home') {
  return `<header class="bar"><button class="back" data-go="${back}">‹ Назад</button><h2>${title}</h2></header>`;
}
let toastTimer;
function toast(msg) {
  let t = document.getElementById('toast');
  if (!t) { t = document.createElement('div'); t.id = 'toast'; document.body.appendChild(t); }
  t.textContent = msg; t.className = 'show';
  clearTimeout(toastTimer); toastTimer = setTimeout(() => t.className = '', 2600);
}

function ask(msg, onYes) { // своё окно подтверждения вместо confirm()
  const m = document.createElement('div');
  m.className = 'modal';
  m.innerHTML = `<div class="card"><p>${esc(msg)}</p><div class="two"><button class="btn ghost" data-a="no">Отмена</button><button class="btn" data-a="yes">Да</button></div></div>`;
  m.onclick = e => {
    const a = e.target.dataset.a;
    if (a || e.target === m) { m.remove(); if (a === 'yes') onYes(); }
  };
  document.body.appendChild(m);
}

/* ---------- экраны ---------- */
const screens = {
  home() {
    stopTimer();
    render(`
      <div class="hero">
        <div class="logo">YÖS <span>Trainer</span></div>
        <div class="ring" style="--p:${totalPct()}"><b>${totalPct()}%</b><small>верных</small></div>
        <div class="streak">🔥 ${streak()} ${plural(streak(), 'день', 'дня', 'дней')} подряд</div>
      </div>
      <div class="menu">
        <button class="tile" data-go="sections"><i>📚</i>Разделы</button>
        <button class="tile accent" data-go="testSetup"><i>⏱️</i>Тест на время</button>
        <button class="tile" data-go="mistakes"><i>❌</i>Мои ошибки${data.mistakes.length ? `<em>${data.mistakes.length}</em>` : ''}</button>
        <button class="tile" data-go="progress"><i>📊</i>Прогресс</button>
      </div>`);
  },

  sections() {
    render(header('Разделы') + Object.entries(SECTIONS).map(([k, s]) => {
      const st = data.stats[k], list = TASKS.filter(t => t.sec === k);
      const topics = [...new Set(list.map(t => t.topic))];
      return `<h3>${s.icon} ${s.name}</h3><div class="list">
        <button class="row" data-go="practice" data-arg="${k}">
          <span class="grow"><b>Все задачи раздела</b><small>${list.length} задач · решено верно ${pct(st[0], st[1])}%</small></span>
          <span class="chev">›</span></button>` +
        topics.map(tp => `<button class="row sub" data-go="practice" data-arg="${k}|${esc(tp)}">
          <span class="grow">${esc(tp)}<small>${list.filter(t => t.topic === tp).length} задач</small></span>
          <span class="chev">›</span></button>`).join('') + `</div>`;
    }).join('') + `<p class="hint">Геометрии пока нет: задачи по ней ещё не добавлены в базу.</p>`);
  },

  practice(arg) {
    const [sec, topic] = arg.split('|');
    const pool = shuffle(TASKS.filter(t => t.sec === sec && (!topic || t.topic === topic)));
    session = { mode: 'practice', list: pool, i: 0, right: 0, back: 'sections', title: topic || SECTIONS[sec].name };
    showTask();
  },

  mistakes() {
    const list = TASKS.filter(t => data.mistakes.includes(t.id));
    if (!list.length) {
      render(header('Мои ошибки') + `<div class="empty">🎉<p>Ошибок нет! Реши что-нибудь в разделах или пройди тест.</p></div>`);
      return;
    }
    render(header('Мои ошибки') + `<p class="hint">Реши задачу верно — и она исчезнет из списка.</p><div class="list">` +
      list.map(t => `<div class="row static"><span class="ico">${SECTIONS[t.sec].icon}</span><span class="grow">${t.q ? esc(t.q) : esc(t.topic)}</span></div>`).join('') +
      `</div><button class="btn" data-go="mistakesRun">Перерешать ${list.length} ${plural(list.length, 'задачу', 'задачи', 'задач')}</button>`);
  },

  mistakesRun() {
    const list = shuffle(TASKS.filter(t => data.mistakes.includes(t.id)));
    session = { mode: 'mistakes', list, i: 0, right: 0, back: 'mistakes', title: 'Работа над ошибками' };
    showTask();
  },

  testSetup() {
    render(header('Тест на время') + `
      <div class="card">
        <label for="n">Сколько задач? (от ${MIN_N} до ${MAX_N})</label>
        <input id="n" type="text" inputmode="numeric" value="20" autocomplete="off">
        <div id="err" class="err"></div>
        <p class="hint">На каждую задачу — ${SEC_PER_TASK} секунд. Задачи берутся случайно из всех разделов.</p>
        <button class="btn" id="start">Начать</button>
      </div>`);
    document.getElementById('start').onclick = startTest;
  },

  progress() {
    const rows = Object.entries(SECTIONS).map(([k, s]) => {
      const [r, t] = data.stats[k], p = pct(r, t);
      return `<div class="stat"><div class="stat-top"><span>${s.icon} ${s.name}</span><b>${p}%</b></div>
        <div class="bar-bg"><div class="bar-fill" style="width:${p}%"></div></div><small>${r} из ${t} верно</small></div>`;
    }).join('');
    const hist = data.history.slice(-10).reverse().map(h =>
      `<div class="row static"><span class="grow"><b>${h.r} / ${h.n}</b> (${pct(h.r, h.n)}%)<small>${h.date} · ${fmtTime(h.time)}</small></span></div>`).join('');
    render(header('Прогресс') + `<div class="card">${rows}</div>
      <h3>История тестов</h3>${hist ? `<div class="list">${hist}</div>` : `<p class="hint">Тестов пока не было.</p>`}
      <button class="btn ghost" id="reset">Сбросить статистику</button>`);
    document.getElementById('reset').onclick = () => {
      ask('Удалить всю статистику, историю и ошибки?', () => { data = emptyData(); save(); screens.progress(); toast('Статистика сброшена'); });
    };
  },
};

/* ---------- решение задач ---------- */
let session = null;

function showTask() {
  const s = session;
  if (s.i >= s.list.length) return finish();
  const t = s.list[s.i];
  s.order = t.img ? [0, 1, 2, 3, 4] : shuffle([0, 1, 2, 3, 4]); // в задачах-картинках варианты подписаны на самой картинке
  s.answered = false;
  const top = s.mode === 'test'
    ? `<div class="testbar"><span>Задача ${s.i + 1} / ${s.list.length}</span><span id="timer" class="timer">${fmtTime(s.left)}</span></div>`
    : `<div class="testbar"><span>${s.i + 1} / ${s.list.length}</span><span>✅ ${s.right}</span></div>`;
  render(header(s.title, s.mode === 'test' ? 'quitTest' : s.back) + top + `
    <div class="card task"><span class="tag">${SECTIONS[t.sec].icon} ${esc(t.topic || SECTIONS[t.sec].name)}</span>${body(t)}</div>
    <div class="opts ${t.img ? 'letters' : ''}">${s.order.map((oi, k) =>
      `<button class="opt" data-k="${k}"><span class="letter">${LETTERS[k]}</span>${t.img ? '' : esc(t.o[oi])}</button>`).join('')}</div>
    <div id="after"></div>`);
  app.querySelectorAll('.opt').forEach(b => b.onclick = () => answer(+b.dataset.k));
}

function answer(k) {
  const s = session, t = s.list[s.i];
  if (s.answered) return;
  s.answered = true;
  const ok = s.order[k] === t.a;
  if (ok) s.right++;
  if (s.mode === 'test') {
    record(t, ok);
    s.results.push({ t, ok, chosen: optText(t, s.order[k]) });
    s.i++; showTask();
    return;
  }
  record(t, ok);
  if (s.mode === 'mistakes' && ok) { data.mistakes = data.mistakes.filter(id => id !== t.id); save(); }
  const btns = app.querySelectorAll('.opt');
  btns.forEach((b, j) => {
    b.disabled = true;
    if (s.order[j] === t.a) b.classList.add('right');
  });
  if (!ok) btns[k].classList.add('wrong');
  document.getElementById('after').innerHTML = `
    <div class="card expl ${ok ? 'good' : 'bad'}"><b>${ok ? 'Верно! 🔥' : 'Неверно 😬'}</b><p>${explain(t)}</p></div>
    <button class="btn" id="next">${s.i + 1 < s.list.length ? 'Дальше' : 'Завершить'}</button>`;
  document.getElementById('next').onclick = () => { s.i++; showTask(); };
}

function finish() {
  const s = session;
  if (s.mode === 'test') return testResults();
  render(header(s.title, s.back) + `<div class="empty">🏁<p>Готово! Верно <b>${s.right} из ${s.list.length}</b> (${pct(s.right, s.list.length)}%).</p></div>
    <button class="btn" data-go="${s.back}">Ок</button>`);
}

// условие задачи: текст или картинка из сборника
function body(t) {
  return t.img ? `<img class="qimg" src="${t.img}" alt="Условие задачи" loading="lazy">` : `<p class="q">${esc(t.q)}</p>`;
}
function optText(t, i) { return t.img ? LETTERS[i] : t.o[i]; }
function explain(t) {
  if (t.e) return esc(t.e);
  return `Правильный ответ: <b>${LETTERS[t.a]}</b> (по ключу сборника).`;
}

/* ---------- тест на время ---------- */
let timerId = null;
function stopTimer() { if (timerId) { clearInterval(timerId); timerId = null; } }

function startTest() {
  const raw = document.getElementById('n').value.trim();
  const err = document.getElementById('err');
  const n = Number(raw);
  if (raw === '' || !Number.isInteger(n) || n < MIN_N || n > MAX_N) {
    err.textContent = `Введите целое число от ${MIN_N} до ${MAX_N}`;
    return;
  }
  let count = n;
  if (n > TASKS.length) { count = TASKS.length; toast(`В банке пока ${TASKS.length} задач — берём все`); }
  session = { mode: 'test', list: shuffle(TASKS).slice(0, count), i: 0, right: 0, results: [], title: 'Тест на время',
              left: count * SEC_PER_TASK, total: count * SEC_PER_TASK };
  showTask();
  timerId = setInterval(() => {
    session.left--;
    const el = document.getElementById('timer');
    if (el) { el.textContent = fmtTime(session.left); el.classList.toggle('low', session.left <= 30); }
    if (session.left <= 0) { toast('⏰ Время вышло!'); testResults(); }
  }, 1000);
}

function testResults() {
  stopTimer();
  const s = session;
  // нерешённые из-за окончания времени считаем ошибками
  for (let j = s.results.length; j < s.list.length; j++) {
    record(s.list[j], false);
    s.results.push({ t: s.list[j], ok: false, chosen: '—' });
  }
  const used = s.total - Math.max(s.left, 0);
  data.history.push({ date: new Date().toLocaleDateString('ru-RU'), n: s.list.length, r: s.right, time: used });
  save();
  const wrong = s.results.filter(x => !x.ok);
  render(header('Итоги теста') + `
    <div class="hero small"><div class="ring" style="--p:${pct(s.right, s.list.length)}"><b>${s.right}/${s.list.length}</b><small>${pct(s.right, s.list.length)}%</small></div>
    <p>Время: ${fmtTime(used)}</p></div>
    ${wrong.length ? `<h3>Ошибки (${wrong.length})</h3><div class="list">` + wrong.map(x => `
      <div class="card expl bad">${body(x.t)}
      <small>Твой ответ: ${esc(x.chosen)} · Верно: <b>${esc(optText(x.t, x.t.a))}</b></small>${x.t.e ? `<p>${esc(x.t.e)}</p>` : ''}</div>`).join('') + `</div>`
      : `<div class="empty">🏆<p>Без единой ошибки!</p></div>`}
    <button class="btn" data-go="home">На главную</button>`);
}

/* ---------- навигация ---------- */
function plural(n, one, few, many) {
  const a = n % 10, b = n % 100;
  if (a === 1 && b !== 11) return one;
  if (a >= 2 && a <= 4 && (b < 10 || b >= 20)) return few;
  return many;
}

app.addEventListener('click', e => {
  const b = e.target.closest('[data-go]');
  if (!b) return;
  const go = b.dataset.go;
  if (go === 'quitTest') {
    ask('Прервать тест? Результат не сохранится.', () => { stopTimer(); screens.home(); });
    return;
  }
  screens[go](b.dataset.arg);
});

/* ---------- запуск ---------- */
async function init() {
  if (Array.isArray(window.EMBEDDED_TASKS)) { TASKS = window.EMBEDDED_TASKS; screens.home(); return; }
  try {
    const r = await fetch('tasks.json');
    if (!r.ok) throw new Error(r.status);
    TASKS = await r.json();
    if (!Array.isArray(TASKS) || !TASKS.length) throw new Error('empty');
    screens.home();
  } catch (e) {
    render(`<div class="empty">📡<p>Не удалось загрузить задачи, проверьте интернет.</p><button class="btn" id="retry">Повторить</button></div>`);
    document.getElementById('retry').onclick = init;
  }
}
init();

if ('serviceWorker' in navigator && location.protocol.startsWith('http') && !window.EMBEDDED_TASKS) {
  navigator.serviceWorker.register('sw.js').then(() => navigator.serviceWorker.ready).then(preloadImages).catch(() => {});
}

// один раз в фоне скачиваем все картинки задач, чтобы потом всё работало без интернета
async function preloadImages() {
  try { if (localStorage.getItem(KEY + '-img') === 'v2') return; } catch (e) { return; }
  while (!TASKS.length) await new Promise(r => setTimeout(r, 500));
  const urls = TASKS.filter(t => t.img).map(t => t.img);
  for (let i = 0; i < urls.length; i += 6) {
    await Promise.all(urls.slice(i, i + 6).map(u => fetch(u).catch(() => {})));
  }
  try { localStorage.setItem(KEY + '-img', 'v2'); } catch (e) {}
}
