import { createRequestId } from '~/utils/request-id'

type ClientLogPayload = {
  level: 'error' | 'warn' | 'info'
  event_type: 'window_error' | 'unhandled_rejection'
  message: string
  stack?: string
  url: string
  user_agent: string
  meta?: Record<string, unknown>
}

function sendClientLog(payload: ClientLogPayload) {
  const requestId = createRequestId()
  const bodyWithRequestId = JSON.stringify({
    ...payload,
    request_id: requestId,
  })

  if (navigator.sendBeacon) {
    const blob = new Blob([bodyWithRequestId], { type: 'application/json' })
    navigator.sendBeacon('/api/client-log', blob)
    return
  }

  fetch('/api/client-log', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'X-Request-ID': requestId,
    },
    body: bodyWithRequestId,
    keepalive: true,
  }).catch(() => {})
}

export default defineNuxtPlugin(() => {
  window.addEventListener('error', (event: ErrorEvent) => {
    sendClientLog({
      level: 'error',
      event_type: 'window_error',
      message: (event.message ?? 'window error').slice(0, 500),
      stack: (event.error instanceof Error ? event.error.stack : undefined),
      url: window.location.href,
      user_agent: navigator.userAgent,
      meta: {
        filename: event.filename,
        lineno: event.lineno,
        colno: event.colno,
      },
    })
  })

  window.addEventListener('unhandledrejection', (event: PromiseRejectionEvent) => {
    const reason = event.reason
    const message = reason instanceof Error
      ? reason.message
      : typeof reason === 'string'
        ? reason
        : JSON.stringify(reason)

    sendClientLog({
      level: 'error',
      event_type: 'unhandled_rejection',
      message: (message ?? 'unhandled rejection').slice(0, 500),
      stack: reason instanceof Error ? reason.stack : undefined,
      url: window.location.href,
      user_agent: navigator.userAgent,
    })
  })
})
