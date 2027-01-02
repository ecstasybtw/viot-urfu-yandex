import '@fontsource-variable/manrope'
import '@fontsource/ibm-plex-mono/500.css'
import './styles.css'
import { api, finishLogin, saveSession, signedIn } from './api.js'
import { dashboard, esc, login, reviewsView, safeUrl } from './views.js'

const app = document.querySelector('#app')
const dialog = document.createElement('dialog')
dialog.setAttribute('aria-labelledby', 'dialog-title')
document.body.append(dialog)

const pageSize = 20
const state = {
  repos: [], selected: null, tab: 'overview', error: '', busy: false, initialLoading: true,
  loading: false, snapshot: null, history: [], pulls: [], issues: [], reports: [],
  moreHistory: false, moreReports: false,
  tasks: JSON.parse(sessionStorage.getItem('analytics-tasks') || '{}'),
}
let version = 0

const current = () => state.repos.find(repo => repo.repository_id === state.selected)
const base = () => `/repositories/${state.selected}`
const active = status => status === 'pending' || status === 'running'
const page = offset => `?limit=${pageSize}&offset=${offset}`

function render() {
  const button = app.contains(document.activeElement) && document.activeElement.matches('button[data-action]')
    ? document.activeElement : null
  const key = button && Object.entries(button.dataset)
  app.innerHTML = signedIn() ? dashboard(state) : login(false, state.error)
  if (key) Array.from(app.querySelectorAll('button[data-action]')).find(candidate =>
    key.every(([name, value]) => candidate.dataset[name] === value)
  )?.focus({ preventScroll: true })
}

function errorText(error) {
  if (error instanceof TypeError) return 'Не удалось связаться с API. Проверьте, запущен ли backend.'
  if (error.status === 401) return 'Сессия истекла. Войдите через GitHub снова.'
  return error.message
}

async function loadRepos() {
  state.repos = await api('/repositories')
  if (!current()) state.selected = state.repos[0]?.repository_id ?? null
}

async function loadTab({ append = false } = {}) {
  if (!current()) return
  const request = ++version
  const path = base()
  const tab = state.tab
  state.loading = !append
  if (!append) render()
  try {
    if (tab === 'overview') {
      const [snapshot, history] = await Promise.all([
        append ? state.snapshot : api(`${path}/analytics`).catch(error => {
          if (error.status === 404 && error.message === 'Analytics snapshot not found') return null
          throw error
        }),
        api(`${path}/analytics/history${page(append ? state.history.length : 0)}`),
      ])
      if (request !== version) return
      state.snapshot = snapshot
      state.history = append ? [...state.history, ...history] : history
      state.moreHistory = history.length === pageSize
    } else if (tab === 'data') {
      const [pulls, issues] = await Promise.all([api(`${path}/pull-requests`), api(`${path}/issues`)])
      if (request !== version) return
      Object.assign(state, { pulls, issues })
    } else {
      const reports = await api(`/reports${page(append ? state.reports.length : 0)}`)
      if (request !== version) return
      state.reports = append ? [...state.reports, ...reports] : reports
      state.moreReports = reports.length === pageSize
    }
  } catch (error) {
    if (request === version) {
      state.error = errorText(error)
      if (!append) Object.assign(state, { snapshot: null, history: [], pulls: [], issues: [], reports: [], moreHistory: false, moreReports: false })
    }
  } finally {
    if (request === version) {
      state.loading = false
      render()
    }
  }
}

function openDialog(title, body) {
  dialog.innerHTML = `<header class="dialog-header"><h2 id="dialog-title">${title}</h2><button class="button icon" type="button" aria-label="Закрыть" data-action="close">×</button></header>${body}`
  if (!dialog.open) dialog.showModal()
}

const form = (kind, fields, label) => `<form data-form="${kind}" class="dialog-form">${fields}
  <p class="form-error" role="alert"></p><button class="button primary" type="submit">${label}</button></form>`
const textInput = (name, label, value = '', required = false) => `<label>${label}<input name="${name}" value="${esc(value)}" ${required ? 'required' : ''}></label>`

async function submit(event) {
  event.preventDefault()
  const target = event.target
  const values = Object.fromEntries(new FormData(target))
  const errorNode = target.querySelector('.form-error')
  const button = target.querySelector('[type=submit]')
  button.disabled = true
  errorNode.textContent = ''
  try {
    if (target.dataset.form === 'add') {
      const repo = await api('/repositories', { method: 'POST', body: { owner: values.owner.trim(), repo: values.repo.trim() } })
      state.repos.push(repo)
      state.selected = repo.repository_id
      state.tab = 'overview'
    } else if (target.dataset.form === 'settings') {
      const updated = await api(base(), { method: 'PATCH', body: {
        alias: values.alias.trim() || null, note: values.note.trim() || null,
      } })
      state.repos = state.repos.map(repo => repo.repository_id === updated.repository_id ? updated : repo)
    } else if (target.dataset.form === 'remove') {
      await api(base(), { method: 'DELETE' })
      state.repos = state.repos.filter(repo => repo.repository_id !== state.selected)
      state.selected = state.repos[0]?.repository_id ?? null
      state.tab = 'overview'
    } else {
      const body = Object.fromEntries(Object.entries(values).filter(([, value]) => value))
      if (body.date_from && body.date_to && body.date_from > body.date_to) {
        throw new Error('Дата начала должна быть не позже даты окончания.')
      }
      await api(`${base()}/reports`, { method: 'POST', body })
    }
    dialog.close()
    state.error = ''
    await loadTab()
    render()
  } catch (error) {
    errorNode.textContent = errorText(error)
    if (!signedIn()) {
      state.error = errorText(error)
      dialog.close()
      render()
    }
  } finally {
    button.disabled = false
  }
}

function persistTasks() {
  sessionStorage.setItem('analytics-tasks', JSON.stringify(state.tasks))
}

async function act(button) {
  const { action, id, tab, number } = button.dataset
  const repo = current()
  if (action === 'close') return dialog.close()
  if (action === 'logout') {
    saveSession(null)
    sessionStorage.removeItem('analytics-tasks')
    return location.replace('/')
  }
  if (action === 'add') return openDialog('Добавить репозиторий', form('add',
    textInput('owner', 'Владелец', '', true) + textInput('repo', 'Репозиторий', '', true), 'Добавить'))
  if (action === 'settings') return openDialog('Настройки отслеживания', form('settings',
    textInput('alias', 'Своё название', repo.alias) + `<label>Заметка<textarea name="note" rows="3">${esc(repo.note)}</textarea></label>`,
    'Сохранить') + '<button class="text-button danger" data-action="remove">Удалить отслеживание</button>')
  if (action === 'remove') return openDialog('Удалить отслеживание', form('remove',
    `<p>Удалить <strong>${esc(repo.owner)}/${esc(repo.repo)}</strong> из вашего списка?</p>`, 'Удалить'))
  if (action === 'report') return openDialog('Создать CSV-отчёт', form('report',
    '<p class="muted">Оставьте даты пустыми, чтобы выгрузить всю историю. Период считается в UTC.</p><div class="date-fields"><label>С<input type="date" name="date_from"></label><label>По<input type="date" name="date_to"></label></div>',
    'Создать отчёт'))
  state.error = ''
  if (action === 'select') {
    state.selected = Number(id)
    state.tab = 'overview'
    return loadTab()
  }
  if (action === 'tab') {
    state.tab = tab
    return loadTab()
  }
  if (action === 'more-history' || action === 'more-reports') {
    button.disabled = true
    return loadTab({ append: true })
  }
  if (action === 'reviews') {
    const pull = state.pulls.find(item => item.number === Number(number))
    openDialog('Ревью', '<p role="status">Загрузка…</p>')
    try {
      const items = await api(`${base()}/pull-requests/${Number(number)}/reviews`)
      if (dialog.open) openDialog('Ревью', reviewsView(pull, items))
    } catch (error) {
      if (dialog.open) openDialog('Ревью', `<p role="alert">${esc(errorText(error))}</p>`)
    }
    return
  }
  if (action === 'sync') {
    state.busy = true
    render()
    try {
      state.tasks[repo.repository_id] = await api(`/repositories/${repo.repository_id}/sync`, { method: 'POST' })
      persistTasks()
    } finally {
      state.busy = false
      render()
    }
  }
  if (action === 'download') {
    button.disabled = true
    try {
      const { url } = await api(`/reports/${encodeURIComponent(id)}/download`)
      const href = safeUrl(url)
      if (href === '#') throw new Error('API вернул недействительную ссылку.')
      location.assign(href)
    } finally {
      button.disabled = false
    }
  }
}

let polling = false
async function poll() {
  if (!signedIn() || polling || state.loading || state.busy || dialog.open || document.hidden) return
  const repositoryId = state.selected
  const tab = state.tab
  const task = state.tasks[repositoryId]
  const reports = tab === 'reports'
    ? state.reports.filter(item => item.repository_id === repositoryId && active(item.status)) : []
  if (!active(task?.status) && !reports.length) return
  polling = true
  try {
    let changed = false
    if (active(task?.status)) {
      const updated = await api(`/sync-tasks/${encodeURIComponent(task.id)}`)
      if (updated.status !== task.status) {
        state.tasks[repositoryId] = updated
        persistTasks()
        changed = true
        if (updated.status === 'completed') {
          await loadRepos()
          if (state.selected === repositoryId && state.tab === tab && tab !== 'reports') await loadTab()
        }
      }
    }
    if (reports.length) {
      const updated = await Promise.all(reports.map(item => api(`/reports/${encodeURIComponent(item.id)}`)))
      const byId = new Map(updated.map(item => [item.id, item]))
      changed ||= reports.some(item => byId.get(item.id).status !== item.status)
      if (state.selected === repositoryId && state.tab === tab) {
        state.reports = state.reports.map(item => byId.get(item.id) || item)
      }
    }
    if (changed) render()
  } catch (error) {
    state.error = errorText(error)
    render()
  } finally {
    polling = false
  }
}

document.addEventListener('click', event => {
  const button = event.target.closest('button[data-action]')
  if (!button) return
  act(button).catch(error => {
    state.error = errorText(error)
    render()
  })
})
dialog.addEventListener('submit', submit)

async function start() {
  try {
    if (location.pathname === '/auth/github/callback') {
      const query = location.search.slice(1)
      history.replaceState(null, '', '/')
      app.innerHTML = login(true)
      await finishLogin(query)
    }
    if (signedIn()) {
      render()
      await loadRepos()
      await loadTab()
    }
  } catch (error) {
    state.error = errorText(error)
  } finally {
    state.initialLoading = false
    render()
  }
}
start()
setInterval(poll, 3500)
