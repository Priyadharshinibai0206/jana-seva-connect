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
import { onMounted, ref } from "vue";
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

function readStatus() {
  const c = complaint.value;

  if (!c) return;

  if (!("speechSynthesis" in window)) {
    listenNote.value = "Speech is not supported in this browser.";
    return;
  }

  window.speechSynthesis.cancel();

  const isTamil = language.value === "ta";

  let statusMessage = "";

  if (isTamil) {
    if (c.status === "Pending") {
      statusMessage = "உங்கள் புகார் இன்னும் பரிசீலனைக்காக காத்திருக்கிறது.";
    } else if (c.status === "In Progress") {
      statusMessage = "உங்கள் புகாருக்கான பணி தற்போது நடைபெற்று வருகிறது.";
    } else if (c.status === "Resolved") {
      statusMessage = "உங்கள் புகார் தீர்க்கப்பட்டுவிட்டது.";
    } else {
      statusMessage = `உங்கள் புகாரின் தற்போதைய நிலை ${c.status}.`;
    }
  } else {
    if (c.status === "Pending") {
      statusMessage = "Your complaint is pending.";
    } else if (c.status === "In Progress") {
      statusMessage = "Work on your complaint is currently in progress.";
    } else if (c.status === "Resolved") {
      statusMessage = "Your complaint has been resolved.";
    } else {
      statusMessage = `The current status of your complaint is ${c.status}.`;
    }
  }

  const complaintNumber = c.public_id.split("").join(" ");

  const speechText = isTamil
    ? `உங்கள் புகார் எண் ${complaintNumber}. ${statusMessage}`
    : `Your complaint ID is ${complaintNumber}. ${statusMessage}`;

  const utterance = new SpeechSynthesisUtterance(speechText);

  utterance.lang = isTamil ? "ta-IN" : "en-IN";
  utterance.rate = 0.9;
  utterance.pitch = 0.9;

  const voices = window.speechSynthesis.getVoices();

  const targetLanguage = isTamil ? "ta" : "en";

  const maleVoice = voices.find(voice =>
    voice.lang.toLowerCase().startsWith(targetLanguage) &&
    /male|david|mark|daniel/i.test(voice.name)
  );

  const selectedVoice = maleVoice || voices.find(voice =>
    voice.lang.toLowerCase().startsWith(targetLanguage)
  );

  if (selectedVoice) {
    utterance.voice = selectedVoice;
  }

  window.speechSynthesis.speak(utterance);
}

onMounted(() => {
  if (complaintId.value) {
    track();
  }
});
</script>
