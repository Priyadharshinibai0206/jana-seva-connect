
<template>
  <main class="wrap">
    <div class="page-intro">
      <p class="eyebrow">{{ t('citizenPortal') }}</p>
      <h1>{{ t('trackTitle') }}</h1>
      <p class="muted">{{ t('trackDescription') }}</p>
    </div>

    <div v-if="alert" class="banner error">{{ alert }}</div>

    <section class="card">
      <label for="complaint-id">{{ t('complaintId') }}</label>

      <div class="track-search">
        <input
          id="complaint-id"
          v-model.trim="complaintId"
          :placeholder="t('complaintIdPlaceholder')"
          @keyup.enter="track"
        />

        <button class="btn" type="button" :disabled="busy" @click="track">
          {{ busy ? t('trackChecking') : t('trackButton') }}
        </button>
      </div>

      <p class="muted small">{{ t('privateId') }}</p>
    </section>

    <section v-if="complaint" class="card tracking-result">
      <div class="tracking-head">
        <div>
          <p class="eyebrow">{{ t('complaintDetails') }}</p>
          <div class="idbox">{{ complaint.public_id }}</div>
        </div>

        <StatusBadge :value="complaint.status" />
      </div>

      <div class="tracking-grid">
        <div>
          <span class="field-label">{{ t('department') }}</span>
          <strong>{{ complaint.department }}</strong>
        </div>

        <div>
          <span class="field-label">{{ t('issueType') }}</span>
          <strong>{{ complaint.issue_type }}</strong>
        </div>

        <div>
          <span class="field-label">{{ t('area') }}</span>
          <strong>{{ complaint.area }}</strong>
        </div>

        <div>
          <span class="field-label">{{ t('wardNumber') }}</span>
          <strong>{{ complaint.ward_number || t('notAvailable') }}</strong>
        </div>

        <div>
          <span class="field-label">{{ t('submitted') }}</span>
          <strong>{{ formatDate(complaint.created_at) }}</strong>
        </div>

        <div>
          <span class="field-label">{{ t('relatedGroup') }}</span>
          <strong>
            {{ complaint.cluster_id ? `${t('group')} ${complaint.cluster_id}` : t('notGrouped') }}
          </strong>
        </div>
      </div>

      <div class="review-block">
        <span class="field-label">{{ t('complaintSummary') }}</span>
        <p>{{ complaint.summary || t('noSummary') }}</p>
      </div>

      <div v-if="complaint.needs_review" class="banner warn">
        {{ t('flaggedReview') }}
      </div>

      <div class="status-history">
        <h2>{{ t('statusHistory') }}</h2>

        <div v-if="statusHistory.length" class="history-list">
          <div
            v-for="(item, index) in statusHistory"
            :key="item.id"
            class="history-item"
          >
            <div class="history-marker">
              <span :class="[
                'history-dot',
                item.new_status === 'Resolved'
                  ? 'resolved'
                  : item.new_status === 'In Progress'
                    ? 'in-progress'
                    : 'pending'
              ]"></span>

              <span
                v-if="index !== statusHistory.length - 1"
                class="history-line"
              ></span>
            </div>

            <div class="history-content">
              <div class="history-title">
                <strong>{{ statusLabel(item.new_status) }}</strong>
                <span class="history-date">
                  {{ formatDate(item.changed_at) }}
                </span>
              </div>

              <p v-if="item.note" class="history-note">
                {{ item.note }}
              </p>

              <p v-else class="history-note no-note">
                {{ t('noUpdateNote') }}
              </p>
            </div>
          </div>
        </div>

        <p v-else class="muted small">
          {{ t('noStatusUpdates') }}
        </p>
      </div>

      <div class="listen-actions">
        <button class="btn secondary" type="button" @click="readStatus">
          🔊 {{ t('listenStatus') }}
        </button>

        <span v-if="listenNote" class="muted small">{{ listenNote }}</span>
      </div>
    </section>
  </main>
</template>

<script setup>
import { onBeforeUnmount, onMounted, ref, watch } from "vue";
import { useRoute } from "vue-router";
import StatusBadge from "../components/StatusBadge.vue";
import { api, formatDate } from "../services/api";
import { language, t } from "../services/language.js";

const route = useRoute();

const complaintId = ref(String(route.query.id || ""));
const complaint = ref(null);
const statusHistory = ref([]);
const alert = ref("");
const busy = ref(false);
const listenNote = ref("");

async function track() {
  alert.value = "";
  complaint.value = null;
  statusHistory.value = [];
  listenNote.value = "";

  if (!complaintId.value.trim()) {
    alert.value = t("enterComplaintId");
    return;
  }

  busy.value = true;

  try {
    const result = await api(
      `/complaints/${encodeURIComponent(complaintId.value.trim())}`
    );

    complaint.value = result.complaint;
    statusHistory.value = result.status_history || [];
  } catch (error) {
    alert.value = error.message;
  } finally {
    busy.value = false;
  }
}

function statusLabel(status) {
  const statusKeys = {
    "Pending": "pending",
    "In Progress": "inProgress",
    "Resolved": "resolved"
  };

  return t(statusKeys[status] || status);
}

const VOICE_CONFIG = {
  en: {
    lang: "en-IN",
    prefix: "en"
  },
  ta: {
    lang: "ta-IN",
    prefix: "ta"
  }
};

function getAvailableVoices() {
  return new Promise((resolve) => {
    const voices = window.speechSynthesis.getVoices();

    if (voices.length > 0) {
      resolve(voices);
      return;
    }

    let finished = false;
    let timeoutId;

    const finish = () => {
      if (finished) return;
      finished = true;

      window.speechSynthesis.removeEventListener(
        "voiceschanged",
        handleVoicesChanged
      );

      clearTimeout(timeoutId);
      resolve(window.speechSynthesis.getVoices());
    };

    const handleVoicesChanged = () => {
      if (window.speechSynthesis.getVoices().length > 0) {
        finish();
      }
    };

    window.speechSynthesis.addEventListener(
      "voiceschanged",
      handleVoicesChanged
    );

    timeoutId = setTimeout(finish, 2000);
  });
}

function selectVoiceForLanguage(voices, config) {
  const matchingVoices = voices.filter(
    (voice) =>
      voice.lang &&
      voice.lang.toLowerCase().startsWith(config.prefix)
  );

  if (!matchingVoices.length) {
    return null;
  }

  return (
    matchingVoices.find(
      (voice) =>
        voice.lang.toLowerCase() === config.lang.toLowerCase()
    ) || matchingVoices[0]
  );
}

function buildStatusSpeech(c, activeLang) {
  const currentStatus = String(c.status || "").trim().toLowerCase();

  if (activeLang === "ta") {
    if (currentStatus === "pending") {
      return "உங்கள் புகார் நிலுவையில் உள்ளது.";
    }

    if (currentStatus === "in progress") {
      return "உங்கள் புகார் மீதான பணி தற்போது நடைபெற்று வருகிறது.";
    }

    if (currentStatus === "resolved") {
      return "உங்கள் புகார் தீர்க்கப்பட்டுவிட்டது.";
    }

    return "உங்கள் புகாரின் நிலை புதுப்பிக்கப்பட்டுள்ளது.";
  }

  if (currentStatus === "pending") {
    return "Your complaint is pending.";
  }

  if (currentStatus === "in progress") {
    return "Your complaint is currently in progress.";
  }

  if (currentStatus === "resolved") {
    return "Your complaint has been resolved.";
  }

  return "Your complaint status has been updated.";
}

async function readStatus() {
  const c = complaint.value;

  if (!c) return;

  if (
    !("speechSynthesis" in window) ||
    typeof SpeechSynthesisUtterance === "undefined"
  ) {
    listenNote.value = t("listenUnavailable");
    return;
  }

  const activeLang = language.value === "ta" ? "ta" : "en";
  const config = VOICE_CONFIG[activeLang];

  listenNote.value = "";

  window.speechSynthesis.cancel();

  const voices = await getAvailableVoices();

  if (language.value !== activeLang) return;

  const selectedVoice = selectVoiceForLanguage(voices, config);

  if (!selectedVoice) {
    listenNote.value = t("listenUnavailable");
    return;
  }

  const utterance = new SpeechSynthesisUtterance(
    buildStatusSpeech(c, activeLang)
  );

  utterance.lang = config.lang;
  utterance.voice = selectedVoice;
  utterance.rate = 0.9;
  utterance.pitch = 0.9;

  utterance.onerror = (event) => {
    if (
      event.error !== "interrupted" &&
      event.error !== "canceled"
    ) {
      listenNote.value = t("listenUnavailable");
    }
  };

  window.speechSynthesis.speak(utterance);
}

watch(language, () => {
  listenNote.value = "";

  if ("speechSynthesis" in window) {
    window.speechSynthesis.cancel();
  }
});

onMounted(() => {
  if ("speechSynthesis" in window) {
    window.speechSynthesis.getVoices();
  }

  if (complaintId.value) {
    track();
  }
});

onBeforeUnmount(() => {
  if ("speechSynthesis" in window) {
    window.speechSynthesis.cancel();
  }
});
</script>
