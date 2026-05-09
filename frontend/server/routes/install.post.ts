import { getQuery, getRequestHeader, getRequestURL, readBody, sendRedirect, setResponseStatus } from 'h3'

function normalizeValue(value: unknown): string | number | boolean {
  if (typeof value === 'string' || typeof value === 'number' || typeof value === 'boolean')
    return value
  if (value === null || typeof value === 'undefined')
    return ''
  return JSON.stringify(value)
}

export default defineEventHandler(async (event) => {
  const body = await readBody<Record<string, unknown> | null>(event).catch(() => null)
  const query = getQuery(event)
  const payload: Record<string, string | number | boolean> = {}

  for (const [key, value] of Object.entries(query)) {
    payload[key] = normalizeValue(value)
  }

  if (body && typeof body === 'object') {
    for (const [key, value] of Object.entries(body)) {
      payload[key] = normalizeValue(value)
    }
  }

  const aliases: Record<string, string> = {
    DOMAIN: 'domain',
    PROTOCOL: 'protocol',
    LANG: 'lang',
    APP_SID: 'app_sid',
    AUTH_ID: 'auth_id',
    AUTH_EXPIRES: 'auth_expires',
    REFRESH_ID: 'refresh_id',
    member_id: 'member_id',
    STATUS: 'status',
  }

  for (const [sourceKey, targetKey] of Object.entries(aliases)) {
    if (typeof payload[targetKey] === 'undefined' && typeof payload[sourceKey] !== 'undefined') {
      payload[targetKey] = payload[sourceKey]
    }
  }

  if (typeof payload.status === 'undefined') {
    payload.status = 'F'
  }

  const backendUrl = process.env.SERVER_HOST || 'http://api:8000'
  const response = await fetch(`${backendUrl}/api/install`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      ...(getRequestHeader(event, 'authorization') ? { Authorization: getRequestHeader(event, 'authorization') as string } : {})
    },
    body: JSON.stringify(payload)
  })

  const rawText = await response.text()
  let data: unknown = {}
  if (rawText) {
    try {
      data = JSON.parse(rawText)
    }
    catch {
      data = { error: rawText }
    }
  }

  if (!response.ok) {
    setResponseStatus(event, response.status)
    return data
  }

  const { search } = getRequestURL(event)
  return sendRedirect(event, `/install${search}`, 302)
})
