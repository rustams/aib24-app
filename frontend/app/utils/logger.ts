type Logger = {
  log: (message: string, data?: unknown) => void
  info: (message: string, data?: unknown) => void
  warn: (message: string, data?: unknown) => void
  error: (error: unknown, data?: unknown) => void
}

export function createLogger(scope: string, enabled = true): Logger {
  const prefix = `[${scope}]`
  const canLog = enabled

  return {
    log(message, data) {
      if (!canLog) return
      console.debug(`${prefix} ${message}`, data ?? '')
    },
    info(message, data) {
      if (!canLog) return
      console.info(`${prefix} ${message}`, data ?? '')
    },
    warn(message, data) {
      if (!canLog) return
      console.warn(`${prefix} ${message}`, data ?? '')
    },
    error(error, data) {
      if (!canLog) return
      console.error(`${prefix} error`, error, data ?? '')
    }
  }
}
