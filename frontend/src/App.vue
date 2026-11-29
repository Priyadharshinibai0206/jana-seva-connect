<script setup>
import { computed } from 'vue'
import { RouterView, useRoute, useRouter } from 'vue-router'

import Navbar from './components/Navbar.vue'
import MunicipalityHeader from './components/MunicipalityHeader.vue'

import { t } from './services/language.js'
import { api } from './services/api'

const route = useRoute()
const router = useRouter()

const isMunicipalityRoute = computed(() =>
  route.path.startsWith('/municipality')
)

const showLogout = computed(() =>
  isMunicipalityRoute.value &&
  route.path !== '/municipality/login'
)

async function logout() {
  try {
    await api('/officer/logout', {
      method: 'POST'
    })
  } catch {
    // Continue to login even if the request fails.
  }

  router.replace('/municipality/login')
}
</script>

<template>
  <div>

    <Navbar v-if="!isMunicipalityRoute" />

    <MunicipalityHeader
      v-else
      :showLogout="showLogout"
      @logout="logout"
    />

    <RouterView />

    <footer v-if="!isMunicipalityRoute" class="footer">
      <div class="container footer-inner">
        <span>© 2026 Jana Seva Connect</span>
        <span>{{ t('footerText') }}</span>
      </div>
    </footer>

  </div>
</template>