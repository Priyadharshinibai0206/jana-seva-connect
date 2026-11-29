<template>
  <main class="wrap">

    <!-- HOME BUTTON ON THE LEFT SIDE OF THE BODY -->
    <div class="home-navigation">
      <button
        type="button"
        class="btn secondary small"
        @click="goHome"
      >
        ← Home Page
      </button>
    </div>

    <section class="card login">
      <p class="eyebrow">Municipality access</p>

      <h1>Municipality login</h1>

      <p class="muted">
        Sign in to view and manage civic complaint groups.
      </p>

      <div v-if="error" class="banner error">
        {{ error }}
      </div>

      <form @submit.prevent="login">
        <label for="username">Username</label>
        <input
          id="username"
          v-model.trim="username"
          autocomplete="username"
          placeholder="Enter username"
          required
        />

        <label for="password">Password</label>
        <input
          id="password"
          v-model="password"
          type="password"
          autocomplete="current-password"
          placeholder="Enter password"
          required
        />

        <div class="actions">
          <button class="btn" type="submit" :disabled="busy">
            {{ busy ? "Signing in..." : "Sign in" }}
          </button>
        </div>
      </form>
    </section>
  </main>
</template>

<script setup>
import { ref } from "vue";
import { useRouter } from "vue-router";
import { api } from "../services/api";

const router = useRouter();

const username = ref("municipality");
const password = ref("");
const error = ref("");
const busy = ref(false);

function goHome() {
  router.push("/");
}

async function login() {
  error.value = "";
  busy.value = true;

  try {
    await api("/officer/login", {
      method: "POST",
      body: {
        username: username.value,
        password: password.value
      }
    });

    await router.push("/municipality/dashboard");

  } catch (e) {
    error.value = e.message || "Login failed. Please try again.";
  } finally {
    busy.value = false;
  }
}
</script>
