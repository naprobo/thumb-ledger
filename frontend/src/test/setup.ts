// Vitest test environment setup.
import { config } from '@vue/test-utils'
import { createI18n } from 'vue-i18n'
import { createPinia, setActivePinia } from 'pinia'
import { beforeEach } from 'vitest'
import { messages } from '@/i18n'
import { createAppVuetify } from '@/plugins/vuetify'

class TestResizeObserver {
  observe() {}
  unobserve() {}
  disconnect() {}
}

if (!globalThis.ResizeObserver) {
  globalThis.ResizeObserver = TestResizeObserver
}

// Global i18n setup.
const i18n = createI18n({
  legacy: false,
  locale: 'zh-CN',
  fallbackLocale: 'zh-CN',
  messages,
})

config.global.plugins = [i18n, createAppVuetify()]

// Reset Pinia before each test.
beforeEach(() => {
  setActivePinia(createPinia())
})
