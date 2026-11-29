
<script setup>
import { RouterLink } from 'vue-router'
import { language, t, toggleLanguage } from '../services/language.js'
</script>

<template>
  <header class="navbar">
    <div class="container navbar-inner">

      <RouterLink to="/" class="brand">
        <div class="brand-mark">J</div>

        <div>
          <div class="brand-name">{{ t('brand') }}</div>
          <div class="brand-tagline">{{ t('tagline') }}</div>
        </div>
      </RouterLink>

      <nav class="nav-links">
        <RouterLink to="/" class="nav-item-button">
          {{ t('home') }}
        </RouterLink>

        <a href="/#how-it-works" class="nav-item-button">
          {{ t('how') }}
        </a>

        <a href="/#departments" class="nav-item-button">
          {{ t('departments') }}
        </a>

        <RouterLink to="/municipality/login" class="nav-button">
          Officer Login
        </RouterLink>

        <button
          class="language-toggle"
          type="button"
          @click="toggleLanguage"
          :aria-label="language === 'en' ? 'தமிழுக்கு மாற்றவும்' : 'Switch to English'"
        >
          {{ language === 'en' ? 'தமிழ்' : 'English' }}
        </button>
      </nav>

    </div>
  </header>
</template>
