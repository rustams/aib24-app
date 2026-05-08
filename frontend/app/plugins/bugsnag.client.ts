import Bugsnag from '@bugsnag/js'
import BugsnagPluginVue from '@bugsnag/plugin-vue'
import BugsnagPerformance from '@bugsnag/browser-performance'

export default defineNuxtPlugin((nuxtApp) => {
  const config = useRuntimeConfig()
  const apiKey = config.public.bugsnagApiKey

  if (!apiKey) {
    return
  }

  Bugsnag.start({
    apiKey,
    appVersion: 'dev',
    releaseStage: config.public.bugsnagReleaseStage || 'development',
    plugins: [new BugsnagPluginVue()],
  })

  BugsnagPerformance.start({
    apiKey,
    appVersion: 'dev',
    releaseStage: config.public.bugsnagReleaseStage || 'development',
  })

  const vuePlugin = Bugsnag.getPlugin('vue')
  if (vuePlugin) {
    nuxtApp.vueApp.use(vuePlugin)
  }
})
