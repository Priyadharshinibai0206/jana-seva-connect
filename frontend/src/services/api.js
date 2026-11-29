const API_BASE = '/api'

export async function api(endpoint, options = {}) {
  const isFormData = options.body instanceof FormData

  const requestOptions = {
    credentials: 'include',
    ...options,
    headers: {
      ...(!isFormData && options.body !== undefined
        ? { 'Content-Type': 'application/json' }
        : {}),
      ...options.headers
    }
  }

  if (
    options.body !== undefined &&
    !isFormData &&
    typeof options.body !== 'string'
  ) {
    requestOptions.body = JSON.stringify(options.body)
  }

  const response = await fetch(`${API_BASE}${endpoint}`, requestOptions)

  const data = await response.json().catch(() => ({}))

  if (!response.ok) {
    throw new Error(
      data.message || data.error || 'Something went wrong'
    )
  }

  return data
}

export function getMeta() {
  return api('/meta')
}

export function previewComplaint(payload) {
  return api('/complaints/preview', {
    method: 'POST',
    body: payload
  })
}

export function submitComplaint(payload) {
  return api('/complaints', {
    method: 'POST',
    body: payload
  })
}

export function trackComplaint(publicId) {
  return api(`/complaints/${encodeURIComponent(publicId)}`)
}

export function transcribeAudio(formData) {
  return api('/voice/transcribe', {
    method: 'POST',
    body: formData
  })
}

export function formatDate(value) {
  if (!value) return 'Not available'

  const date = new Date(value)

  if (Number.isNaN(date.getTime())) {
    return 'Not available'
  }

  return date.toLocaleString('en-IN', {
    day: 'numeric',
    month: 'short',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  })
}

export function priorityLabel(score) {
  if (score >= 75) return 'High'
  if (score >= 45) return 'Medium'
  return 'Low'
}
