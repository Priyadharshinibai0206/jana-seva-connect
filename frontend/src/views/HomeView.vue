
<script setup>
import { computed } from 'vue'
import { RouterLink } from 'vue-router'
import { t, language } from '../services/language.js'

const departments = computed(() => [
  { icon: '⚡', name: t('electricity'), example: t('electricityExample') },
  { icon: '💧', name: t('water'), example: t('waterExample') },
  { icon: '🛣️', name: t('roads'), example: t('roadsExample') },
  { icon: '🚰', name: t('drainage'), example: t('drainageExample') },
  { icon: '🗑️', name: t('garbage'), example: t('garbageExample') },
  { icon: '🏥', name: t('health'), example: t('healthExample') }
])
</script>

<template>
  <main class="home-page">

    <!-- Full-width hero -->
    <section class="hero-home">
      <div class="hero-overlay">
        <div class="container hero-content">

          <p class="eyebrow">{{ t('citizenEyebrow') }}</p>

          <h1>{{ t('heroTitle') }}</h1>

          <p class="hero-lead">
            {{ t('heroDescription') }}
          </p>

          <div class="cta-row">
            <RouterLink class="btn" to="/report">
              {{ t('reportProblem') }}
            </RouterLink>
            <RouterLink class="btn button-outline" to="/track">
            {{ t('trackComplaint') }}
            </RouterLink>
          </div>

        </div>
      </div>
    </section>

    <section id="how-it-works" class="home-section container">

      <div class="section-heading">
        <p class="eyebrow">{{ t('howEyebrow') }}</p>
        <h2>{{ t('stepsTitle') }}</h2>
      </div>

      <div class="row g-4">

        <div class="col-12 col-md-6 col-lg-4">
          <article class="step-card h-100">
            <span class="step-number">01</span>
            <h3>{{ t('step1Title') }}</h3>
            <p>{{ t('step1Text') }}</p>
          </article>
        </div>

        <div class="col-12 col-md-6 col-lg-4">
          <article class="step-card h-100">
            <span class="step-number">02</span>
            <h3>{{ t('step2Title') }}</h3>
            <p>{{ t('step2Text') }}</p>
          </article>
        </div>

        <div class="col-12 col-md-6 col-lg-4">
          <article class="step-card h-100">
            <span class="step-number">03</span>
            <h3>{{ t('step3Title') }}</h3>
            <p>{{ t('step3Text') }}</p>
          </article>
        </div>

      </div>
    </section>

    <section id="departments" class="home-section departments-section">

      <div class="container">

        <div class="section-heading">
          <p class="eyebrow">{{ t('reportEyebrow') }}</p>
          <h2>{{ t('departmentTitle') }}</h2>
        </div>

        <div class="row g-4">

          <div
            v-for="item in departments"
            :key="item.name"
            class="col-12 col-md-6 col-lg-4"
          >
            <article class="department-card h-100">
              <div class="department-icon">{{ item.icon }}</div>

              <div>
                <h3>{{ item.name }}</h3>
                <p>{{ item.example }}</p>
              </div>
            </article>
          </div>

        </div>
      </div>
    </section>

    <section class="container home-bottom">
      <div>
        <p class="eyebrow">{{ t('updateEyebrow') }}</p>
        <h2>{{ t('journeyTitle') }}</h2>
        <p>{{ t('journeyText') }}</p>
      </div>

      <RouterLink class="btn" to="/report">
        {{ t('reportProblem') }}
      </RouterLink>
    </section>

  </main>
</template>
