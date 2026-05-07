const API_BASE = import.meta.env.VITE_API_BASE_URL || ''

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: {
      'Content-Type': 'application/json',
      ...(options.headers || {}),
    },
    ...options,
  })

  if (response.status === 204) {
    return null
  }

  const contentType = response.headers.get('content-type') || ''
  const data = contentType.includes('application/json') ? await response.json() : await response.text()

  if (!response.ok) {
    const message = typeof data === 'string' ? data : data?.detail || '请求失败'
    throw new Error(typeof message === 'string' ? message : JSON.stringify(message))
  }

  return data
}

export function fetchHealth() {
  return request('/api/health')
}

export function fetchNotes() {
  return request('/api/notes')
}

export function fetchStats() {
  return request('/api/stats')
}

export function createNote(payload) {
  return request('/api/notes', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

export function updateNote(id, payload) {
  return request(`/api/notes/${id}`, {
    method: 'PUT',
    body: JSON.stringify(payload),
  })
}

export function reanalyzeNote(id) {
  return request(`/api/notes/${id}/reanalyze`, {
    method: 'POST',
  })
}

export function deleteNote(id) {
  return request(`/api/notes/${id}`, {
    method: 'DELETE',
  })
}
