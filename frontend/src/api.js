// One place for all server calls. The login token is kept in sessionStorage,
// so it disappears when the browser tab is closed (safer on shared lab PCs).
const KEY = 'sarp_token'

export const token = {
  get: () => sessionStorage.getItem(KEY),
  set: (value) => sessionStorage.setItem(KEY, value),
  clear: () => sessionStorage.removeItem(KEY),
}

async function send(path, { method = 'GET', body } = {}) {
  const headers = {}
  if (token.get()) headers.Authorization = `Bearer ${token.get()}`
  if (body) headers['Content-Type'] = 'application/json'

  let response
  try {
    response = await fetch(`/api${path}`, { method, headers, body: body && JSON.stringify(body) })
  } catch {
    throw new Error('Cannot reach the server. Is the Flask backend running?')
  }
  if (response.status === 401 && !path.startsWith('/auth/')) {
    token.clear()
    window.location.assign('/login')
  }
  if (!response.ok) {
    const data = await response.json().catch(() => null)
    throw new Error(data?.error || 'Cannot reach the server. Is the Flask backend running?')
  }
  return response
}

const json = async (path, options) => {
  const response = await send(path, options)
  return response.status === 204 ? null : response.json()
}

export const api = {
  get: (path) => json(path),
  post: (path, body) => json(path, { method: 'POST', body }),
  put: (path, body) => json(path, { method: 'PUT', body }),
  del: (path, body) => json(path, { method: 'DELETE', body }),
  async download(path, filename) {
    const blob = await (await send(path)).blob()
    const link = document.createElement('a')
    link.href = URL.createObjectURL(blob)
    link.download = filename
    link.click()
    URL.revokeObjectURL(link.href)
  },
}
