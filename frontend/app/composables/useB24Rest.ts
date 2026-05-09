import type { B24Frame } from '@bitrix24/b24jssdk'

type CallOptions = {
  method: string
  params?: Record<string, unknown>
  requestId?: string
}

type B24CallExecutor = {
  make: (options: CallOptions) => Promise<unknown>
}

function getV2Executor($b24: B24Frame): B24CallExecutor {
  return $b24.actions.v2.call as unknown as B24CallExecutor
}

function getV3Executor($b24: B24Frame): B24CallExecutor {
  return $b24.actions.v3.call as unknown as B24CallExecutor
}

const V2_FALLBACK_KEY = 'nm.v2_fallback_methods'
const v2FallbackMethods = new Set<string>()
let v2FallbackLoaded = false

function buildRequestId(method: string): string {
  const normalized = method.replace(/[^a-zA-Z0-9_.-]/g, '_')
  const randomPart = Math.random().toString(36).slice(2, 10)
  return `nm.${normalized}.${Date.now()}.${randomPart}`
}

function withRequestId(options: CallOptions): CallOptions {
  if (options.requestId) {
    return options
  }

  return {
    ...options,
    requestId: buildRequestId(options.method)
  }
}

function loadV2FallbackMethods() {
  if (v2FallbackLoaded || import.meta.server) {
    return
  }

  try {
    const raw = window.localStorage.getItem(V2_FALLBACK_KEY)
    const parsed = raw ? JSON.parse(raw) : []
    if (Array.isArray(parsed)) {
      parsed.forEach((method) => {
        if (typeof method === 'string') {
          v2FallbackMethods.add(method)
        }
      })
    }
  } catch {
    // ignore parse/storage errors
  } finally {
    v2FallbackLoaded = true
  }
}

function saveV2FallbackMethod(method: string) {
  v2FallbackMethods.add(method)
  if (import.meta.server) {
    return
  }

  try {
    window.localStorage.setItem(V2_FALLBACK_KEY, JSON.stringify(Array.from(v2FallbackMethods)))
  } catch {
    // ignore storage errors
  }
}

function isV3UnsupportedMethodError(error: unknown): boolean {
  const text = error instanceof Error ? error.message : String(error)
  return text.includes('restApi:v3 not support method')
}

/**
 * Gradual migration helper:
 * prefers REST API v3 and falls back to v2 for methods not yet available in v3.
 */
export async function callPreferV3($b24: B24Frame, options: CallOptions) {
  return callV3($b24, options)
}

/**
 * Strict REST API v3 call without fallback.
 */
export async function callV3($b24: B24Frame, options: CallOptions) {
  const prepared = withRequestId(options)
  loadV2FallbackMethods()

  if (v2FallbackMethods.has(prepared.method)) {
    return await getV2Executor($b24).make(prepared)
  }

  try {
    return await getV3Executor($b24).make(prepared)
  } catch (error) {
    if (!isV3UnsupportedMethodError(error)) {
      throw error
    }

    saveV2FallbackMethod(prepared.method)
    return await getV2Executor($b24).make(prepared)
  }
}
