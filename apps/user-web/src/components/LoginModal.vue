<script setup lang="ts">
import PasswordLoginForm from './login/PasswordLoginForm.vue'
import InvitationRegistrationForm from './login/InvitationRegistrationForm.vue'
import { ref } from 'vue'
import DesktopLoginServerSwitch from './desktop/DesktopLoginServerSwitch.vue'
import DesktopCompatibilityNotice from './desktop/DesktopCompatibilityNotice.vue'
import GeneHelixBackdrop from './GeneHelixBackdrop.vue'
import { t } from '../composables/i18n'
import type { UserProfile } from '../api/auth'

defineProps<{
  open: boolean
  savedUsers: string[]
}>()

const emit = defineEmits<{
  (event: 'close'): void
  (event: 'login-success', payload: { token: string; username: string; profile?: UserProfile }): void
}>()
const initialCode = typeof window === 'undefined' ? '' : new URLSearchParams(window.location.search).get('invite_code') || ''
const registering = ref(Boolean(initialCode))
const registeredUsername = ref('')
function completeRegistration(username: string) {
  registeredUsername.value = username
  registering.value = false
  const url = new URL(window.location.href)
  url.searchParams.delete('invite_code')
  url.searchParams.delete('register')
  window.history.replaceState({}, '', `${url.pathname}${url.search}${url.hash}`)
}
</script>

<template>
  <div v-if="open" class="login-modal-backdrop fixed inset-0 z-50 flex items-center justify-center bg-slate-950/55 p-4 backdrop-blur-sm">
    <div class="login-modal-panel relative grid max-h-[calc(100vh-2rem)] w-full max-w-[880px] overflow-hidden rounded-3xl bg-white shadow-2xl md:grid-cols-[304px_minmax(0,1fr)]">
      <!-- 左侧：品牌视觉（窄屏隐藏） -->
      <aside class="login-brand relative hidden overflow-hidden md:block">
        <div class="login-brand__grid" aria-hidden="true"></div>
        <div class="login-brand__glow login-brand__glow--teal" aria-hidden="true"></div>
        <div class="login-brand__glow login-brand__glow--red" aria-hidden="true"></div>
        <div class="login-brand__helix" aria-hidden="true">
          <GeneHelixBackdrop />
        </div>

        <div class="login-brand__top">
          <div class="login-brand__chip">
            <img src="/zkjy-logo.png" alt="中科基因 Precision Genes" />
          </div>
          <p class="login-brand__eyebrow">ZKJY · GENE INTELLIGENCE</p>
        </div>

        <div class="login-brand__copy">
          <h2>{{ t('login.brand_headline') }}</h2>
          <p>{{ t('login.brand_tag') }}</p>
        </div>
      </aside>

      <!-- 右侧：登录 / 注册 -->
      <div class="login-modal-body max-h-[calc(100vh-2rem)] overflow-y-auto p-6 sm:p-8">
        <button
          class="absolute right-4 top-4 rounded-full p-2 text-slate-400 transition-colors hover:bg-slate-100 hover:text-slate-600 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-teal-300"
          type="button"
          :aria-label="t('login.close_aria')"
          @click="emit('close')"
        >
          <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
            <path d="M18 6 6 18" />
            <path d="m6 6 12 12" />
          </svg>
        </button>

        <!-- 窄屏品牌条 -->
        <div class="mb-5 flex items-center gap-3 pr-10 md:hidden">
          <img src="/zkjy-mark.png" alt="" class="h-10 w-10 shrink-0 object-contain" />
          <div class="min-w-0">
            <div class="truncate text-sm font-semibold text-slate-900">{{ t('login.brand_headline') }}</div>
            <div class="mt-0.5 truncate font-mono text-[10px] tracking-[0.18em] text-slate-400">ZKJY · GENE INTELLIGENCE</div>
          </div>
        </div>

        <header class="pr-10">
          <h1 class="text-2xl font-bold tracking-tight text-slate-900">{{ registering ? t('invite.title') : t('login.title') }}</h1>
          <p class="mt-2 text-sm leading-6 text-slate-500">{{ registering ? t('invite.description') : t('login.password_desc') }}</p>
        </header>

        <InvitationRegistrationForm v-if="registering" class="mt-6" :initial-code="initialCode" @success="completeRegistration" />
        <div v-else-if="registeredUsername" class="mt-5 rounded-2xl bg-teal-50 px-4 py-3 text-sm text-teal-800">{{ t('invite.success') }}</div>
        <PasswordLoginForm
          v-if="!registering"
          class="mt-6"
          :suggested-username="registeredUsername || savedUsers[0]"
          @login-success="emit('login-success', $event)"
        />

        <button
          type="button"
          class="mt-5 text-sm font-medium text-teal-700 hover:text-teal-800 hover:underline focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-teal-300"
          @click="registering = !registering"
        >
          {{ registering ? t('invite.back_login') : t('invite.open_registration') }}
        </button>

        <DesktopLoginServerSwitch v-if="!registering" />
        <DesktopCompatibilityNotice v-if="!registering" inline />
      </div>
    </div>
  </div>
</template>

<style>
/* ---------- 品牌区（始终深色，不随主题变化） ---------- */
.login-modal-panel .login-brand {
  background:
    radial-gradient(120% 85% at 92% 0%, rgba(45, 212, 191, 0.2), transparent 58%),
    linear-gradient(165deg, #06202a 0%, #082a33 48%, #05151b 100%);
  color: #e8f6f4;
}

.login-brand__grid {
  position: absolute;
  inset: 0;
  pointer-events: none;
  background-image:
    linear-gradient(rgba(255, 255, 255, 0.05) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255, 255, 255, 0.05) 1px, transparent 1px);
  background-size: 42px 42px;
  -webkit-mask-image: radial-gradient(85% 70% at 20% 15%, #000 15%, transparent 76%);
  mask-image: radial-gradient(85% 70% at 20% 15%, #000 15%, transparent 76%);
}

.login-brand__glow {
  position: absolute;
  border-radius: 50%;
  filter: blur(56px);
  pointer-events: none;
}

.login-brand__glow--teal {
  width: 240px;
  height: 240px;
  top: -60px;
  right: -70px;
  background: rgba(45, 212, 191, 0.24);
}

.login-brand__glow--red {
  width: 200px;
  height: 200px;
  left: -80px;
  bottom: -60px;
  background: rgba(211, 58, 44, 0.16);
}

.login-brand__helix {
  position: absolute;
  top: -14px;
  right: -52px;
  width: 186px;
  height: 306px;
  opacity: 0.55;
  pointer-events: none;
  -webkit-mask-image: linear-gradient(to bottom, #000 12%, rgba(0, 0, 0, 0.1) 92%);
  mask-image: linear-gradient(to bottom, #000 12%, rgba(0, 0, 0, 0.1) 92%);
}

.login-brand__top,
.login-brand__copy {
  position: relative;
  z-index: 1;
}

.login-brand__top {
  padding: 28px 26px 0;
}

.login-brand__chip {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 9px 13px;
  border-radius: 12px;
  background: #fff;
  box-shadow: 0 14px 30px rgba(0, 0, 0, 0.3);
}

.login-brand__chip img {
  display: block;
  width: 148px;
  height: auto;
}

.login-brand__eyebrow {
  margin: 16px 0 0;
  font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  font-size: 10px;
  letter-spacing: 0.2em;
  color: rgba(232, 246, 244, 0.58);
}

.login-brand__copy {
  position: absolute;
  left: 26px;
  right: 26px;
  bottom: 30px;
}

.login-brand__copy h2 {
  margin: 0 0 10px;
  font-size: 22px;
  font-weight: 800;
  line-height: 1.24;
  letter-spacing: -0.01em;
  color: #effbf8;
}

.login-brand__copy p {
  margin: 0;
  font-size: 12px;
  letter-spacing: 0.06em;
  color: rgba(232, 246, 244, 0.5);
}

/* ---------- 表单区细节 ---------- */
.login-modal-panel .login-modal-body input:focus-visible {
  outline: none;
  border-color: #0d9488;
  box-shadow: 0 0 0 3px rgba(13, 148, 136, 0.16);
}

.login-modal-panel .login-modal-body button[type='submit'] {
  background: linear-gradient(135deg, #11a596 0%, #0d8579 100%);
  box-shadow: 0 14px 28px -16px rgba(13, 133, 121, 0.9);
}

.login-modal-panel .login-modal-body button[type='submit']:hover:not(:disabled) {
  background: linear-gradient(135deg, #13b3a2 0%, #0e9184 100%);
}

/* ---------- 桌面端深色主题 ---------- */
html.platform-desktop.theme-dark .login-modal-backdrop {
  background: rgba(2, 6, 15, 0.74) !important;
  backdrop-filter: blur(3px);
}

html.platform-desktop.theme-dark .login-modal-panel {
  color: #dbe7f5;
  background: #1b2637 !important;
  box-shadow: 0 28px 80px rgba(0, 0, 0, 0.56), 0 0 0 1px rgba(148, 163, 184, 0.08) !important;
}

html.platform-desktop.theme-dark .login-modal-body h1 {
  color: #f1f6fc;
}

html.platform-desktop.theme-dark .login-modal-body header p,
html.platform-desktop.theme-dark .login-modal-body label {
  color: #9fb0c7 !important;
}

html.platform-desktop.theme-dark .login-modal-panel input,
html.platform-desktop.theme-dark .login-modal-panel select {
  border-color: #52627a !important;
  color: #f8fafc !important;
  background: #111b2a !important;
}

html.platform-desktop.theme-dark .login-modal-panel input::placeholder {
  color: #8fa0b7 !important;
}

html.platform-desktop.theme-dark .login-modal-panel input:focus,
html.platform-desktop.theme-dark .login-modal-panel select:focus {
  border-color: #2dd4bf !important;
  box-shadow: 0 0 0 3px rgba(45, 212, 191, 0.18);
}

html.platform-desktop.theme-dark .login-modal-panel button[type='submit'] {
  color: #fff !important;
  background: linear-gradient(135deg, #11a596 0%, #0d8579 100%) !important;
}

html.platform-desktop.theme-dark .login-modal-panel button[type='submit']:hover:not(:disabled) {
  background: linear-gradient(135deg, #13b3a2 0%, #0e9184 100%) !important;
}

html.platform-desktop.theme-dark .login-modal-panel form > p:not([role='alert']),
html.platform-desktop.theme-dark .login-modal-panel #desktop-login-server-settings {
  border-color: #36475e !important;
  background: #152033 !important;
}
</style>
