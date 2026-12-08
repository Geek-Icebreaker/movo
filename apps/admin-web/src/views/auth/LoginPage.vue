<template>
  <div class="login-page" :class="{ 'is-dark': activeTheme === 'dark' }">
    <div class="login-shell">
      <!-- 左侧：品牌视觉 -->
      <aside class="brand-panel">
        <div class="brand-grid" aria-hidden="true"></div>
        <div class="brand-glow brand-glow--teal" aria-hidden="true"></div>
        <div class="brand-glow brand-glow--red" aria-hidden="true"></div>
        <div class="helix-slot" aria-hidden="true">
          <GeneHelixBackdrop />
        </div>

        <div class="brand-top">
          <div class="brand-chip">
            <img class="brand-logo" :src="brandLogo" alt="中科基因 Precision Genes" />
          </div>
          <p class="brand-eyebrow">ZKJY · GENE INTELLIGENCE</p>
        </div>

        <div class="brand-copy">
          <h1>{{ t('legacy.movo_agent_console') }}</h1>
          <p class="brand-lede">{{ t('legacy.manage_organizations_models_and_process_configurations_to_ensure_stable') }}</p>
          <ul class="brand-points">
            <li v-for="point in brandPoints" :key="point">
              <span class="brand-points__dot" aria-hidden="true"></span>
              <span>{{ point }}</span>
            </li>
          </ul>
        </div>

        <p class="brand-foot">{{ t('login.brandTag') }}</p>
      </aside>

      <!-- 右侧：登录表单 -->
      <main class="form-panel">
        <div class="form-inner">
          <header class="form-head">
            <h2>{{ t('login.formTitle') }}</h2>
            <p>{{ t('login.formSubtitle') }}</p>
          </header>

          <n-form class="login-form" label-placement="top" @submit.prevent="handleLogin">
            <n-form-item :label="t('legacy.username_email')">
              <n-input
                v-model:value="form.username"
                size="large"
                :placeholder="t('legacy.please_enter_your_username')"
                @keydown.enter.prevent="handleLogin"
              />
            </n-form-item>
            <n-form-item :label="t('legacy.password')">
              <n-input
                v-model:value="form.password"
                size="large"
                type="password"
                show-password-on="click"
                :placeholder="t('legacy.enter_password')"
                @keydown.enter.prevent="handleLogin"
              />
            </n-form-item>
            <n-button class="login-submit" block type="primary" size="large" :loading="loading" attr-type="submit">
              {{ t('legacy.sign_in_3481b81') }}
            </n-button>
          </n-form>

          <p class="secure-note">
            <svg class="secure-note__icon" viewBox="0 0 24 24" fill="none" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <rect x="4" y="10.5" width="16" height="10" rx="2.5" />
              <path d="M8 10.5V7.8a4 4 0 0 1 8 0v2.7" />
            </svg>
            <span>{{ t('login.secureNote') }}</span>
          </p>
        </div>
      </main>
    </div>

    <n-modal v-model:show="tenantModalVisible" preset="card" :title="t('legacy.please_select_an_organization_to_enter')" style="width: 520px" :mask-closable="false">
      <div class="tenant-list">
        <button
          v-for="candidate in tenantCandidates"
          :key="candidate.mainId"
          class="tenant-option"
          type="button"
          :disabled="selectingTenant"
          @click="handleTenantSelect(candidate)"
        >
          <span class="tenant-copy">
            <strong>{{ candidate.orgName || t('legacy.unnamed_organization') }}</strong>
            <small>{{ candidate.roleName || t('legacy.organization_administrator') }}</small>
          </span>
          <span class="tenant-arrow" aria-hidden="true">›</span>
        </button>
      </div>
      <div v-if="!tenantCandidates.length" class="tenant-empty">{{ t('legacy.no_organizations_available_please_sign_in_again') }}</div>
      <template #footer>
        <n-space justify="end">
          <n-button :disabled="selectingTenant" @click="resetTenantSelection">{{ t('legacy.sign_in_again') }}</n-button>
        </n-space>
      </template>
    </n-modal>
  </div>
</template>

<script setup lang="ts">
import { deploymentErrorMessage } from '@/api/deploymentError';
import { computed, reactive, ref } from 'vue';
import { useRouter } from 'vue-router';
import { useMessage } from 'naive-ui';
import { login, selectTenantLogin, type TenantCandidate } from '@/api/auth';
import { useAuthStore } from '@/stores/auth';
import { t } from '@/composables/i18n';
import { useTheme } from '@/composables/theme';
import GeneHelixBackdrop from '@/components/GeneHelixBackdrop.vue';
import brandLogo from '@/assets/images/zkjy-logo.png';

const router = useRouter();
const message = useMessage();
const authStore = useAuthStore();
const { activeTheme } = useTheme();
const loading = ref(false);
const tenantModalVisible = ref(false);
const selectingTenant = ref(false);
const challengeToken = ref('');
const tenantCandidates = ref<TenantCandidate[]>([]);
const form = reactive({
  username: '',
  password: '',
});

const brandPoints = computed(() => [
  t('login.point.agent'),
  t('login.point.knowledge'),
  t('login.point.governance'),
]);

async function handleLogin() {
  loading.value = true;
  try {
    const result = await login(form);
    if ('requiresTenantSelection' in result && result.requiresTenantSelection) {
      challengeToken.value = result.challengeToken;
      tenantCandidates.value = result.candidates || [];
      tenantModalVisible.value = true;
      return;
    }
    authStore.login(result);
    message.success(t('legacy.logged_in_successfully'));
    router.push('/dashboard');
  } catch (error) {
    console.error(error);
    message.error(deploymentErrorMessage(error, t('legacy.login_failed_please_check_username_password_or_if_the')));
  } finally {
    loading.value = false;
  }
}

async function handleTenantSelect(candidate: TenantCandidate) {
  if (!challengeToken.value) return;
  selectingTenant.value = true;
  try {
    const result = await selectTenantLogin({
      challengeToken: challengeToken.value,
      mainId: candidate.mainId,
    });
    authStore.login(result);
    message.success(t('legacy.entered', { org: candidate.orgName || t('legacy.organization') }));
    router.push('/dashboard');
  } catch (error) {
    console.error(error);
    message.error(deploymentErrorMessage(error, t('legacy.failed_to_enter_organization_please_sign_in_again')));
    resetTenantSelection();
  } finally {
    selectingTenant.value = false;
  }
}

async function resetTenantSelection() {
  tenantModalVisible.value = false;
  challengeToken.value = '';
  tenantCandidates.value = [];
}
</script>

<style scoped>
/* ------------------------------------------------------------------
   调色板用自定义属性承载：构建期暗色转换插件只改写 --n-* 与裸色值，
   不含色值的 var() 引用不会被改写，因此深浅两套可以精确控制。
   ------------------------------------------------------------------ */
.login-page {
  --z-page: #f4f7f8;
  --z-surface: #ffffff;
  --z-ink: #0b2430;
  --z-muted: #64748b;
  --z-label: #475569;
  --z-subtle: #94a3b8;
  --z-line: #edf2f4;
  --z-input-bg: #f6f9fa;
  --z-input-ink: #0b2430;
  --z-chip: #ffffff;

  min-height: 100vh;
  display: grid;
  place-items: center;
  padding: 28px;
  background:
    radial-gradient(55% 50% at 12% 8%, rgba(45, 212, 191, 0.1) 0%, transparent 62%),
    radial-gradient(50% 45% at 88% 92%, rgba(99, 132, 180, 0.1) 0%, transparent 62%),
    var(--z-page);
}

.login-page.is-dark {
  --z-page: #0d141d;
  --z-surface: #17222f;
  --z-ink: #e7edf7;
  --z-muted: #9fb0c4;
  --z-label: #b9c7d8;
  --z-subtle: #7d8ea6;
  --z-line: #243244;
  --z-input-bg: #1e2b3d;
  --z-input-ink: #e7edf7;
  --z-chip: #ffffff;
}

.login-shell {
  display: grid;
  grid-template-columns: minmax(0, 1.12fr) minmax(380px, 430px);
  width: min(1160px, 100%);
  min-height: min(700px, calc(100vh - 56px));
  border-radius: 26px;
  overflow: hidden;
  background: var(--z-surface);
  box-shadow: 0 40px 90px -32px rgba(8, 38, 45, 0.38), 0 0 0 1px rgba(8, 38, 45, 0.06);
}

/* ---------- 左侧品牌区（始终为深色科技底） ---------- */
.brand-panel {
  position: relative;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  gap: 28px;
  padding: 46px 52px 34px;
  overflow: hidden;
  color: #e8f6f4;
  background:
    radial-gradient(120% 80% at 92% 0%, rgba(45, 212, 191, 0.2), transparent 58%),
    linear-gradient(160deg, #06202a 0%, #082a33 46%, #05151b 100%);
}

.brand-grid {
  position: absolute;
  inset: 0;
  pointer-events: none;
  background-image:
    linear-gradient(rgba(255, 255, 255, 0.05) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255, 255, 255, 0.05) 1px, transparent 1px);
  background-size: 46px 46px;
  -webkit-mask-image: radial-gradient(80% 70% at 18% 18%, #000 18%, transparent 78%);
  mask-image: radial-gradient(80% 70% at 18% 18%, #000 18%, transparent 78%);
}

.brand-glow {
  position: absolute;
  border-radius: 50%;
  filter: blur(60px);
  pointer-events: none;
}

.brand-glow--teal {
  width: 320px;
  height: 320px;
  top: -50px;
  right: -70px;
  background: rgba(45, 212, 191, 0.22);
}

.brand-glow--red {
  width: 260px;
  height: 260px;
  left: -90px;
  bottom: -70px;
  background: rgba(211, 58, 44, 0.16);
}

.helix-slot {
  position: absolute;
  top: 50%;
  right: -54px;
  width: 330px;
  height: 420px;
  transform: translateY(-50%);
  pointer-events: none;
}

.brand-top,
.brand-copy,
.brand-foot {
  position: relative;
  z-index: 1;
}

/* 品牌组合标是深色字，任何主题下都保持白底 */
.brand-chip {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 12px 18px;
  border-radius: 14px;
  background: var(--z-chip);
  box-shadow: 0 16px 40px rgba(0, 0, 0, 0.28);
}

.brand-logo {
  display: block;
  width: 196px;
  height: auto;
  object-fit: contain;
}

.brand-eyebrow {
  margin: 18px 0 0;
  font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  font-size: 11.5px;
  letter-spacing: 0.22em;
  color: rgba(232, 246, 244, 0.6);
}

.brand-copy h1 {
  margin: 0 0 14px;
  font-size: clamp(30px, 3vw, 40px);
  font-weight: 800;
  line-height: 1.14;
  letter-spacing: -0.015em;
}

.brand-lede {
  margin: 0;
  max-width: 36ch;
  font-size: 14.5px;
  line-height: 1.75;
  color: rgba(232, 246, 244, 0.72);
}

.brand-points {
  display: grid;
  gap: 12px;
  margin: 26px 0 0;
  padding: 0;
  list-style: none;
}

.brand-points li {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 13.5px;
  color: rgba(232, 246, 244, 0.85);
}

.brand-points__dot {
  flex: none;
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: #2dd4bf;
  box-shadow: 0 0 0 4px rgba(45, 212, 191, 0.16);
}

.brand-foot {
  margin: 0;
  font-size: 11.5px;
  letter-spacing: 0.16em;
  text-transform: uppercase;
  color: rgba(232, 246, 244, 0.38);
}

/* ---------- 右侧表单区 ---------- */
.form-panel {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 48px 44px;
  background: var(--z-surface);
}

.form-inner {
  width: 100%;
  max-width: 336px;
}

.form-head h2 {
  margin: 0;
  font-size: 25px;
  font-weight: 800;
  letter-spacing: -0.01em;
  color: var(--z-ink);
}

.form-head p {
  margin: 10px 0 0;
  font-size: 13.5px;
  line-height: 1.65;
  color: var(--z-muted);
}

.login-form {
  margin-top: 30px;
}

.login-form :deep(.n-form-item-label),
.login-form :deep(.n-form-item-label__text) {
  font-size: 12.5px;
  font-weight: 600;
  color: var(--z-label);
}

.login-form :deep(.n-input) {
  border-radius: 10px;
  background-color: var(--z-input-bg);
  --n-border-focus: 1px solid #0d9488;
}

.login-form :deep(.n-input__border),
.login-form :deep(.n-input__state-border) {
  border-radius: 10px;
}

.login-form :deep(.n-input__input-el) {
  color: var(--z-input-ink);
}

.login-form :deep(.n-input__placeholder) {
  color: var(--z-subtle);
}

/* ---------- 提交按钮 ---------- */
.login-submit.n-button {
  margin-top: 10px;
  border: none;
  border-radius: 10px;
  font-weight: 700;
  letter-spacing: 0.02em;
  color: #fff;
  background: linear-gradient(135deg, #11a596 0%, #0d8579 100%);
  box-shadow: 0 14px 28px -14px rgba(13, 133, 121, 0.75);
  transition: background 0.2s ease, box-shadow 0.2s ease, transform 0.12s ease;
}

.login-submit.n-button:hover {
  color: #fff;
  background: linear-gradient(135deg, #13b3a2 0%, #0e9184 100%);
  box-shadow: 0 16px 30px -14px rgba(13, 133, 121, 0.85);
}

.login-submit.n-button:active {
  color: #fff;
  background: linear-gradient(135deg, #0d8579 0%, #0a6c62 100%);
  transform: translateY(1px);
}

.login-submit.n-button:focus-visible {
  outline: 2px solid rgba(13, 148, 136, 0.45);
  outline-offset: 3px;
}

/* ---------- 页脚安全提示 ---------- */
.secure-note {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  margin: 22px 0 0;
  padding-top: 18px;
  border-top: 1px solid var(--z-line);
  font-size: 12px;
  line-height: 1.6;
  color: var(--z-subtle);
}

.secure-note__icon {
  flex: none;
  width: 15px;
  height: 15px;
  margin-top: 1px;
  stroke: var(--z-subtle);
}

/* ---------- 多组织选择弹窗 ---------- */
.tenant-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.tenant-option {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  width: 100%;
  padding: 14px 16px;
  border: 1px solid var(--z-line);
  border-radius: 10px;
  background: var(--z-surface);
  cursor: pointer;
  text-align: left;
  transition: border-color 0.2s ease, background-color 0.2s ease, box-shadow 0.2s ease;
}

.tenant-option:hover:not(:disabled) {
  border-color: #7fd8cd;
  background: rgba(45, 212, 191, 0.08);
  box-shadow: 0 8px 20px rgba(13, 148, 136, 0.1);
}

.tenant-option:disabled {
  cursor: not-allowed;
  opacity: 0.62;
}

.tenant-copy {
  min-width: 0;
}

.tenant-copy strong,
.tenant-copy small {
  display: block;
}

.tenant-copy strong {
  color: var(--z-ink);
  font-size: 15px;
  font-weight: 800;
}

.tenant-copy small {
  margin-top: 4px;
  color: var(--z-muted);
  font-size: 13px;
}

.tenant-arrow {
  color: var(--z-subtle);
  font-size: 22px;
}

.tenant-empty {
  padding: 24px 0;
  color: var(--z-muted);
  text-align: center;
}

/* ---------- 响应式 ---------- */
@media (max-width: 1020px) {
  .login-shell {
    grid-template-columns: 1fr;
    min-height: 0;
  }

  .brand-panel {
    gap: 22px;
    padding: 34px 32px;
  }

  .helix-slot {
    right: -140px;
    opacity: 0.45;
  }

  .brand-copy h1 {
    font-size: 30px;
  }

  .brand-points {
    display: none;
  }

  .form-panel {
    padding: 34px 26px 40px;
  }
}

@media (max-width: 560px) {
  .login-page {
    padding: 0;
  }

  .login-shell {
    border-radius: 0;
    min-height: 100vh;
  }

  .brand-logo {
    width: 160px;
  }
}

@media (prefers-reduced-motion: reduce) {
  .tenant-option {
    transition: none;
  }
}
</style>
