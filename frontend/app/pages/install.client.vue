<script setup lang="ts">
import type { ProgressProps } from '@bitrix24/b24ui-nuxt'
import type { IStep } from '#shared/types/base'
import type { B24Frame } from '@bitrix24/b24jssdk'
import { ref, onMounted } from 'vue'
import { sleepAction } from '~/utils/sleep'
import { withoutTrailingSlash } from 'ufo'
import Logo from '~/components/Logo.vue'
import { callV3 } from '~/composables/useB24Rest'

const { t, locales: localesI18n, setLocale } = useI18n()

useHead({
  title: t('page.install.seo.title')
})

// region Init ////
const config = useRuntimeConfig()
const appUrl = withoutTrailingSlash(config.public.appUrl)

const { $logger, initLang, processErrorGlobal } = useAppInit('Install')
const { $initializeB24Frame } = useNuxtApp()
const $b24: B24Frame = await $initializeB24Frame()
await initLang($b24, localesI18n, setLocale)

// Логируем конфигурацию для отладки
$logger.log('Installation started', {
  appUrl,
  configPublicAppUrl: config.public.appUrl,
  configPublicApiUrl: config.public.apiUrl,
  isDev: import.meta.dev
})

const confetti = useConfetti()

const isShowDebug = ref(false)

const progressColor = ref<ProgressProps['color']>('air-primary')
const progressValue = ref<null | number>(null)

const apiStore = useApiStore()
type InitData = {
  appInfo: {
    ID: number
    CODE: string
    VERSION: string
    STATUS: string
    LICENSE: string
    LICENSE_FAMILY: string
    INSTALLED: boolean
  }
  profile: {
    ID: number
    ADMIN: boolean
    LAST_NAME?: string
    NAME?: string
  }
  userFieldTypeList: {
    USER_TYPE_ID: string
    HANDLER: string
    TITLE: string
    DESCRIPTION: string
  }[]
  placementList: {
    placement: string
    userId: number
    handler: string
    options: Record<string, unknown> | null
    title: string
    description: string
  }[]
}

type B24ResultEnvelope = {
  result?: unknown
}

function extractB24Result(payload: unknown): unknown {
  if (payload && typeof payload === 'object' && 'result' in payload) {
    return (payload as B24ResultEnvelope).result
  }
  return undefined
}
// endregion ////

// region Steps ////
const steps = ref<Record<string, IStep>>({
  init: {
    caption: t('page.install.step.init.caption'),
    action: makeInit
  },
  demo: {
    caption: t('page.install.step.demo.caption'),
    action: async () => {
      return sleepAction(1000)
    }
  },
  // events: {
  //   caption: t('page.install.step.events.caption'),
  //   action: async () => {
  //     /**
  //      * Registering onAppInstall | onAppUninstall
  //      */
  //     await $b24.callBatch([
  //       {
  //         method: 'event.unbind',
  //         params: {
  //           event: 'ONAPPINSTALL',
  //           handler: `${appUrl}/api/event/onAppInstall`
  //         }
  //       },
  //       {
  //         method: 'event.unbind',
  //         params: {
  //           event: 'ONAPPUNINSTALL',
  //           handler: `${appUrl}/api/event/onAppUninstall`
  //         }
  //       },
  //       {
  //         method: 'event.bind',
  //         params: {
  //           event: 'ONAPPINSTALL',
  //           handler: `${appUrl}/api/event/onAppInstall`
  //         }
  //       },
  //       {
  //         method: 'event.bind',
  //         params: {
  //           event: 'ONAPPUNINSTALL',
  //           handler: `${appUrl}/api/event/onAppUninstall`
  //         }
  //       }
  //     ])
  //   }
  // },
  placement: {
    caption: t('page.install.step.placement.caption'),
    action: async () => {
      const key = {
        placement: 'CRM_DEAL_DETAIL_TAB',
        handler: `${appUrl}/handler/placement-crm-deal-detail-tab`
      }
      const exists = (steps.value.init?.data?.placementList as { placement: string, handler: string }[]).some(item => item.placement === key.placement)

      // Логируем для отладки
      $logger.log('Placement registration', {
        appUrl,
        placement: key.placement,
        handler: key.handler,
        exists,
        existingPlacements: steps.value.init?.data?.placementList
      })

      // Всегда делаем unbind если placement существует, затем bind с новым handler
      if (exists) {
        await callV3($b24, {
          method: 'placement.unbind',
          params: {
            PLACEMENT: key.placement
          }
        })
        await callV3($b24, {
          method: 'placement.bind',
          params: {
            PLACEMENT: key.placement,
            HANDLER: key.handler,
            TITLE: '[demo] Some Tab',
            OPTIONS: {
              errorHandlerUrl: `${appUrl}/handler/background-some-problem`
            }
          }
        })

        return
      }

      await callV3($b24, {
        method: 'placement.bind',
        params: {
          PLACEMENT: key.placement,
          HANDLER: key.handler,
          TITLE: '[demo] Some Tab',
          OPTIONS: {
            errorHandlerUrl: `${appUrl}/handler/background-some-problem`
          }
        }
      })
    }
  },
  userFields: {
    caption: t('page.install.step.userFields.caption'),
    action: async () => {
      const typeId = `some_type_${import.meta.dev ? 'dev' : 'prod'}`

      const exists = (steps.value.init?.data?.userFieldTypeList as { USER_TYPE_ID: string }[]).some(item => item.USER_TYPE_ID === typeId)

      // Логируем для отладки
      $logger.log('UserField registration', {
        appUrl,
        typeId,
        handler: `${appUrl}/handler/uf.demo`,
        exists,
        existingUserFieldTypes: steps.value.init?.data?.userFieldTypeList
      })

      if (exists) {
        await callV3($b24, {
          method: 'userfieldtype.update',
          params: {
            USER_TYPE_ID: typeId,
            HANDLER: `${appUrl}/handler/uf.demo`,
            TITLE: `[${import.meta.dev ? 'dev' : 'prod'}] Some Type`,
            DESCRIPTION: `Some Description`,
            OPTIONS: {
              height: 105
            }
          }
        })

        return
      }

      await callV3($b24, {
        method: 'userfieldtype.add',
        params: {
          USER_TYPE_ID: typeId,
          HANDLER: `${appUrl}/handler/uf.demo`,
          TITLE: `[${import.meta.dev ? 'dev' : 'prod'}] Some Type`,
          DESCRIPTION: `Some Description`,
          OPTIONS: {
            height: 105
          }
        }
      })
    }
  },
  // crm: {
  //   caption: t('page.install.step.crm.caption'),
  //   action: async () => {
  //     /**
  //      * Some actions for crm
  //      */
  //     if (steps.value.crm) {
  //       steps.value.crm.data = {
  //         par31: 'val31',
  //         par32: 'val32'
  //       }
  //     }
  //     return sleepAction()
  //   }
  // },
  serverSide: {
    caption: t('page.install.step.serverSide.caption'),
    action: async () => {
      const authData = $b24.auth.getAuthData()

      if(authData === false) {
        throw new Error('Some problem with auth. See App logic')
      }
      const initData = (steps.value.init?.data ?? {}) as InitData

      await apiStore.postInstall({
        DOMAIN: withoutTrailingSlash(authData.domain).replace('https://', '').replace('http://', ''),
        PROTOCOL: authData.domain.includes('https://') ? 1 : 0,
        LICENSE: initData.appInfo?.LICENSE,
        LICENSE_FAMILY: initData.appInfo?.LICENSE_FAMILY,
        LANG: $b24.getLang(),
        APP_SID: $b24.getAppSid(),
        AUTH_ID: authData.access_token,
        AUTH_EXPIRES: authData.expires_in,
        REFRESH_ID: authData.refresh_token,
        REFRESH_TOKEN: authData.refresh_token,
        member_id: authData.member_id,
        user_id: Number(initData.profile?.ID),
        status: initData.appInfo?.STATUS,
        appVersion: Number(initData.appInfo?.VERSION),
        appCode: initData.appInfo?.CODE,
        appId: Number(initData.appInfo?.ID),
        PLACEMENT: $b24.placement.placement,
        PLACEMENT_OPTIONS: $b24.placement.options
      })
    }
  },
  finish: {
    caption: t('page.install.step.finish.caption'),
    action: makeFinish
  }
})
const stepCode = ref<string>('init' as const)
// endregion ////

// region Actions ////
async function makeInit(): Promise<void> {
  if (steps.value.init) {
    const [appInfoRes, profileRes, userFieldTypeListRes, placementListRes] = await Promise.all([
      callV3($b24, { method: 'app.info' }),
      callV3($b24, { method: 'profile' }),
      callV3($b24, { method: 'userfieldtype.list' }),
      callV3($b24, { method: 'placement.get' })
    ])

    const appInfo = extractB24Result(appInfoRes.getData())
    const profile = extractB24Result(profileRes.getData())
    const userFieldTypeList = extractB24Result(userFieldTypeListRes.getData())
    const placementList = extractB24Result(placementListRes.getData())

    steps.value.init.data = {
      appInfo: (appInfo && typeof appInfo === 'object' ? appInfo : {}) as InitData['appInfo'],
      profile: (profile && typeof profile === 'object' ? profile : {}) as InitData['profile'],
      userFieldTypeList: Array.isArray(userFieldTypeList) ? userFieldTypeList as InitData['userFieldTypeList'] : [],
      placementList: Array.isArray(placementList) ? placementList as InitData['placementList'] : []
    } as InitData
  }
}

async function makeFinish(): Promise<void> {
  progressColor.value = 'air-primary-success'
  progressValue.value = 100

  confetti.fire()
  await sleepAction(3000)

  await $b24.installFinish()
}

const stepsData = computed(() => {
  return Object.entries(steps.value).map(([index, row]) => {
    return {
      step: index,
      data: row?.data
    }
  })
})
// endregion ////

// region Lifecycle Hooks ////
onMounted(async () => {
  $logger.info('Hi from install page')

  try {
    await $b24.parent.setTitle(t('page.install.seo.title'))

    for (const [key, step] of Object.entries(steps.value)) {
      stepCode.value = key
      await step.action()
    }
  } catch (error: unknown) {
    processErrorGlobal(error)
  }
})
// endregion ////
</script>

<template>
  <div class="mx-3 flex flex-col items-center justify-center gap-1 h-dvh">
    <Logo
      class="size-[208px]"
      :class="[
        stepCode === 'finish' ? 'text-(--ui-color-accent-main-success)' : 'text-(--ui-color-accent-soft-green-1)'
      ]"
    />
    <B24Progress
      v-model="progressValue"
      size="xs"
      animation="elastic"
      :color="progressColor"
      class="w-1/2 sm:w-1/3"
    />
    <div class="mt-6 flex flex-col items-center justify-center gap-2">
      <ProseH1 class="text-nowrap mb-0">
        {{ $t('page.install.ui.title') }}
      </ProseH1>
      <ProseP small accent="less">
        {{ steps[stepCode]?.caption || '...' }}
      </ProseP>
    </div>

    <ProsePre v-if="isShowDebug">
      {{ stepsData }}
    </ProsePre>
  </div>
</template>
