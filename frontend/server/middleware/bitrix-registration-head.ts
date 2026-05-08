import { defineEventHandler, getRequestURL, setResponseHeader, setResponseStatus } from 'h3'

/**
 * Bitrix24 validates app and install URLs using HEAD requests.
 * Ensure these endpoints are always publicly reachable with 200 status.
 */
export default defineEventHandler((event) => {
  if (event.method !== 'HEAD') {
    return
  }

  const pathname = getRequestURL(event).pathname
  if (pathname !== '/' && pathname !== '/install') {
    return
  }

  setResponseStatus(event, 200)
  setResponseHeader(event, 'content-type', 'text/plain; charset=utf-8')
  return ''
})
