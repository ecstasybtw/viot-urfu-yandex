const entities = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }
export const esc = value => String(value ?? '').replace(/[&<>"']/g, character => entities[character])
const dateFormat = new Intl.DateTimeFormat('ru', { dateStyle: 'medium', timeStyle: 'short' })
const numbers = new Intl.NumberFormat('ru', { maximumFractionDigits: 2 })
const percent = new Intl.NumberFormat('ru', { style: 'percent', maximumFractionDigits: 1 })
export const date = value => value ? dateFormat.format(new Date(value)) : '—'
const count = value => value == null ? '—' : numbers.format(value)
const ratio = value => value == null ? '—' : percent.format(value)
const statusLabels = { pending: 'В очереди', running: 'Выполняется', completed: 'Готово', failed: 'Ошибка' }
const status = value => `<span class="status ${Object.hasOwn(statusLabels, value) ? value : ''}">${esc(statusLabels[value] || value)}</span>`
const empty = text => `<p class="empty">${esc(text)}</p>`
const message = text => text ? `<p class="notice" role="alert">${esc(text)}</p>` : ''
const showMore = (action, label) => `<div class="more"><button class="button secondary" data-action="${action}">${label}</button></div>`

export function safeUrl(value) {
  try {
    const url = new URL(value)
    return ['https:', 'http:'].includes(url.protocol) ? url.href : '#'
  } catch {
    return '#'
  }
}

export function header(loggedIn) {
  return `<header class="topbar"><div class="brand"><span class="mark" aria-hidden="true"><i></i><i></i><i></i></span><strong>GitHub Analytics</strong></div>
    ${loggedIn ? '<button class="button top-button" data-action="logout">Выйти</button>' : ''}
  </header>`
}

export function login(busy, error) {
  return `${header(false)}<main class="login-layout"><section class="login-panel">
    <div><p class="eyebrow">GitHub Analytics</p><h1>Что происходит<br>в репозитории</h1>
    <p class="intro">Следите за изменениями, смотрите аналитику по pull requests и issues и выгружайте историю в CSV.</p>
    ${message(error)}
    ${busy ? '<p role="status">Завершаем вход через GitHub…</p>' : '<a class="button primary" href="/api/auth/github/login">Войти через GitHub <span aria-hidden="true">↗</span></a>'}</div>
    <div class="pattern" aria-hidden="true"><div class="pattern-bars"><i></i><i></i><i></i><i></i><i></i><i></i></div></div>
  </section></main>`
}

const repoName = repo => `${repo.owner}/${repo.repo}`
const repoLabel = repo => repo.alias || repo.repo
const detailTabs = { overview: 'Обзор', data: 'PR и issues', reports: 'Отчёты' }

export function dashboard(state) {
  const repo = state.repos.find(item => item.repository_id === state.selected)
  return `${header(true)}<div class="workspace">
    <aside class="sidebar" aria-label="Репозитории">
      <div class="section-title"><h2>Репозитории</h2><button class="button icon" data-action="add" aria-label="Добавить репозиторий" title="Добавить репозиторий">+</button></div>
      ${state.repos.length ? `<ul class="repo-list">${state.repos.map(item => `<li><button class="repo-item" data-action="select" data-id="${item.repository_id}"
        aria-pressed="${item.repository_id === state.selected}"><span class="repo-icon" aria-hidden="true">◇</span><span><strong>${esc(repoLabel(item))}</strong><small>${esc(item.owner)}</small></span></button></li>`).join('')}</ul>` : empty(state.initialLoading ? 'Загрузка…' : 'Здесь появятся добавленные репозитории.')}
    </aside>
    <main class="main-content" id="main-content">
      ${message(state.error)}
      ${repo ? detail(state, repo) : `<section class="panel welcome"><div class="welcome-mark" aria-hidden="true">◇</div><h1>${state.initialLoading ? 'Загрузка репозиториев…' : 'Добавьте репозиторий'}</h1>
          ${state.initialLoading ? '' : '<p>Укажите владельца и название публичного репозитория на GitHub.</p><button class="button primary" data-action="add">Добавить репозиторий</button>'}</section>`}
    </main></div>`
}

function detail(state, repo) {
  const task = state.tasks[repo.repository_id]
  return `<section class="repo-heading">
    <div><a class="eyebrow github-link" href="${esc(safeUrl(repo.html_url))}" target="_blank" rel="noopener noreferrer">${esc(repoName(repo))} ↗</a>
      <h1>${esc(repoLabel(repo))}</h1>
      <p>Последняя синхронизация <strong>${repo.last_synced_at ? date(repo.last_synced_at) : 'ещё не запускалась'}</strong></p>
      ${repo.note ? `<p class="repo-note">${esc(repo.note)}</p>` : ''}
    </div>
    <div class="actions"><button class="button secondary" data-action="settings">Настройки</button><button class="button primary" data-action="sync"
      ${state.busy || ['pending', 'running'].includes(task?.status) ? 'disabled' : ''}>Синхронизировать</button></div>
  </section>
  ${task ? `<div class="task-line" role="status">Синхронизация ${status(task.status)} ${task.error_message ? `<span>${esc(task.error_message)}</span>` : ''}</div>` : ''}
  <nav class="tabs" aria-label="Разделы репозитория">${Object.entries(detailTabs).map(([key, label]) => `<button data-action="tab" data-tab="${key}" ${key === state.tab ? 'aria-current="page"' : ''}>${label}</button>`).join('')}</nav>
  ${state.loading ? '<p class="empty" role="status">Загружаем данные…</p>' :
    state.tab === 'overview' ? overview(state) : state.tab === 'data' ? dataView(state) : reports(state)}`
}

function overview({ snapshot, history, moreHistory }) {
  if (!snapshot) return `<section class="panel">${empty('Снимков пока нет. Запустите синхронизацию, чтобы увидеть метрики.')}</section>`
  const metrics = [
    ['Открытые PR', count(snapshot.open_pr_count), `${count(snapshot.merged_pr_count)} слито · ${count(snapshot.closed_unmerged_pr_count)} закрыто без слияния`],
    ['Ревью', count(snapshot.reviews_count), `${ratio(snapshot.reviewed_pr_ratio)} PR с ревью · в среднем ${count(snapshot.average_reviews_per_pr)}`],
    ['Открытые issues', count(snapshot.open_issue_count), `${count(snapshot.closed_issue_count)} закрыто · ${ratio(snapshot.commented_issue_ratio)} с комментариями`],
    ['Звёзды', count(snapshot.stars_count), `${count(snapshot.forks_count)} форков`],
  ]
  const recent = [...history.slice(0, 10)].reverse()
  const max = Math.max(1, ...recent.map(item => item.open_pr_count))
  return `<div class="metric-grid">${metrics.map(([label, amount, hint]) => `<section class="metric"><h2>${label}</h2><strong>${amount}</strong><p>${hint}</p></section>`).join('')}</div>
    <section class="panel history"><div class="panel-heading"><div><h2>История снимков</h2><p>Открытые PR за последние ${recent.length} снимков</p></div></div>
      ${recent.length ? `<div class="chart" aria-hidden="true">${recent.map(item => `<div class="chart-col" title="${date(item.created_at)} · ${count(item.open_pr_count)}"><span>${count(item.open_pr_count)}</span><i style="--bar:${Math.max(3, item.open_pr_count / max * 100)}%"></i></div>`).join('')}</div>` : ''}
      ${table(['Снимок', 'Открытые PR', 'Ревью', 'Открытые issues', 'Звёзды'], history.map(item =>
        [date(item.created_at), count(item.open_pr_count), count(item.reviews_count), count(item.open_issue_count), count(item.stars_count)]))}
      ${moreHistory ? showMore('more-history', 'Ещё снимки') : ''}
    </section>`
}

function table(headers, rows) {
  return `<div class="table-wrap"><table><thead><tr>${headers.map(item => `<th scope="col">${item}</th>`).join('')}</tr></thead>
  <tbody>${rows.map(row => `<tr>${row.map(cell => `<td>${cell}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`
}

export function reviewsView(pr, items) {
  return `<p class="muted">#${pr.number} · ${esc(pr.title)}</p>${items.length ? table(
    ['Автор', 'Решение', 'Отправлено'],
    items.map(item => [esc(item.author_login || '—'), esc(item.state), date(item.submitted_at)]),
  ) : empty('Ревью пока нет.')}`
}

function dataView({ pulls, issues }) {
  return `<div class="data-grid">${[['Pull requests', pulls, true], ['Issues', issues, false]].map(([label, items, isPull]) =>
    `<section class="panel"><div class="panel-heading"><h2>${label} <small class="badge">${items.length}</small></h2></div>
    ${items.length ? `<ul class="activity-list">${items.map(item => `<li><a href="${esc(safeUrl(item.html_url))}" target="_blank" rel="noopener noreferrer">${esc(item.title)} ↗</a>
      <small>#${item.number} · ${item.state === 'open' ? 'открыт' : item.merged_at ? 'слит' : 'закрыт'} ${item.is_draft ? '· черновик' : ''} ${!isPull ? `· ${item.comments_count} комм.` : ''}</small>
      ${isPull ? `<button class="text-button" data-action="reviews" data-number="${item.number}">Ревью</button>` : ''}</li>`).join('')}</ul>` : empty('Записей пока нет.')}</section>`).join('')}</div>`
}

function reports({ reports, moreReports, selected }) {
  const items = reports.filter(item => item.repository_id === selected)
  return `<section class="panel"><div class="panel-heading"><div><h2>CSV-отчёты</h2><p>Экспорт снимков аналитики за выбранный период</p></div>
    <button class="button primary" data-action="report">Создать отчёт</button></div>
    ${items.length ? table(['Создан', 'Период (UTC)', 'Статус', 'Файл'], items.map(item => [
      date(item.created_at),
      item.parameters.date_from || item.parameters.date_to
        ? `${esc(item.parameters.date_from || '…')} — ${esc(item.parameters.date_to || '…')}` : 'Вся история',
      `${status(item.status)}${item.error_message ? `<small class="row-error">${esc(item.error_message)}</small>` : ''}`,
      item.status === 'completed' ? `<button class="text-button" data-action="download" data-id="${esc(item.id)}">Скачать CSV ↓</button>` : '—',
    ])) : empty('В загруженной истории отчётов для этого репозитория пока нет.')}
    ${moreReports ? showMore('more-reports', 'Ещё отчёты') : ''}</section>`
}
