<template>
  <main class="wrap">
    <div class="page-intro">
      <p class="eyebrow">{{ t('citizenPortal') }}</p>
      <h1>{{ t('reportTitle') }}</h1>
      <p class="muted">{{ t('reportDescription') }}</p>
    </div>

    <div v-if="alert.message" class="banner" :class="alert.kind">
      {{ alert.message }}
    </div>

    <section v-if="screen === 'form'" class="card">
      <h2>{{ t('yourDetails') }}</h2>

      <div class="row">
        <div>
          <label for="name">{{ t('yourName') }}</label>
          <input id="name" v-model.trim="form.name" :placeholder="t('enterName')" autocomplete="name" />
        </div>
        <div>
          <label for="phone">
            {{ t('mobileNumber') }} <span class="muted small">{{ t('optional') }}</span>
          </label>
          <input id="phone" v-model.trim="form.phone" inputmode="numeric" maxlength="10" :placeholder="t('mobilePlaceholder')" />
        </div>
      </div>

      <div class="row">
        <div>
          <label for="area">{{ t('areaLocality') }}</label>
          <input id="area" v-model.trim="form.area" :placeholder="t('areaPlaceholder')" />
        </div>
        <div>
          <label for="ward">{{ t('wardNumber') }}</label>
          <input id="ward" v-model.trim="form.ward_number" :placeholder="t('wardPlaceholder')" />
        </div>
      </div>

      <label for="pincode">{{ t('pincode') }}</label>
      <input id="pincode" v-model.trim="form.pincode" inputmode="numeric" maxlength="6" :placeholder="t('pincodePlaceholder')" />

      <div class="divider-line"></div>

      <h2>{{ t('describeProblem') }}</h2>
      <label for="language">{{ t('chooseLanguage') }}</label>

      <select id="language" v-model="form.language">
        <option value="ta">{{ t('tamilTanglish') }}</option>
        <option value="en">{{ t('english') }}</option>
        <option value="hi">{{ t('hindiHinglish') }}</option>
        <option value="auto">{{ t('autoDetect') }}</option>
      </select>

      <div class="mic-zone">
        <button
          class="mic"
          :class="{ listening }"
          type="button"
          @click="toggleVoice"
          :aria-label="t('pressMic')"
        >
          {{ listening ? "■" : "🎙" }}
        </button>

        <div class="mic-status">
          {{ listening ? t('listening') : t('pressMic') }}
        </div>

        <p class="muted small">{{ t('micPermission') }}</p>
      </div>

      <label for="complaint-text">{{ t('complaintLabel') }}</label>
      <textarea
        id="complaint-text"
        v-model="form.text"
        rows="5"
        :placeholder="t('complaintPlaceholder')"
      ></textarea>

      <div class="actions">
        <button class="btn" type="button" :disabled="busy" @click="previewComplaint">
          {{ busy ? t('checking') : t('reviewComplaint') }}
        </button>
      </div>
    </section>

    <section v-else-if="screen === 'review'" class="card">
      <p class="eyebrow">{{ t('reviewStep') }}</p>
      <h2>{{ t('reviewTitle') }}</h2>

      <div class="review-block">
        <label>{{ t('whatYouSaid') }}</label>
        <p class="quote">{{ preview.original_text }}</p>
      </div>

      <div class="review-block">
        <label>{{ t('englishTranslation') }}</label>
        <p>{{ preview.english_translation || t('translationUnavailable') }}</p>
      </div>

      <dl class="kv review-kv">
        <dt>{{ t('department') }}</dt>
        <dd>{{ preview.department }}</dd>
        <dt>{{ t('issueType') }}</dt>
        <dd>{{ preview.issue_type }}</dd>
        <dt>{{ t('severity') }}</dt>
        <dd>{{ preview.severity }}</dd>
        <dt>{{ t('areaLocality') }}</dt>
        <dd>{{ form.area }} <span v-if="form.ward_number">· {{ t('wardNumber') }} {{ form.ward_number }}</span></dd>
      </dl>

      <div v-if="preview.needs_review" class="banner warn review-warning">
        {{ t('needsReview') }}
      </div>

      <div class="actions">
        <button class="btn secondary" type="button" @click="screen = 'form'">
          {{ t('editComplaint') }}
        </button>
        <button class="btn" type="button" :disabled="busy" @click="submitComplaint">
          {{ busy ? t('submitting') : t('submitComplaint') }}
        </button>
      </div>
    </section>

    <section v-else class="card success-card">
      <div class="success-mark">✓</div>
      <p class="eyebrow">{{ t('complaintSubmitted') }}</p>
      <h2>{{ t('thankYou') }}</h2>
      <p class="muted">{{ t('saveComplaintId') }}</p>

      <div class="idbox">{{ submittedId }}</div>

      <div class="actions">
        <RouterLink class="btn" :to="{ path: '/track', query: { id: submittedId } }">
          {{ t('trackAfterSubmit') }}
        </RouterLink>
        <button class="btn secondary" type="button" @click="resetForm">
          {{ t('reportAnother') }}
        </button>
      </div>
    </section>
  </main>
</template>


<script setup>
import { onBeforeUnmount, reactive, ref } from "vue";
import { RouterLink } from "vue-router";
import { api } from "../services/api";
import { createVoiceInput } from "../services/voice";
import { t } from "../services/language.js";

const screen = ref("form");
const busy = ref(false);
const listening = ref(false);
const preview = ref({});
const previewToken = ref("");
const submittedId = ref("");
const alert = reactive({ message: "", kind: "error" });
const form = reactive({
  name: "", phone: "", area: "", ward_number: "", pincode: "",
  language: "ta", text: ""
});

function showAlert(message, kind = "error") {
  alert.message = message;
  alert.kind = kind;
}

const voice = createVoiceInput({
  onText: (text) => { form.text = text; },
  onState: (state) => { listening.value = state === "listening"; },
  onError: (message) => { if (message) showAlert(message, "warn"); }
});

function toggleVoice() {
  alert.message = "";
  if (!voice.supported) {
    showAlert(t("speechUnsupported"), "warn");
    return;
  }
  if (listening.value) voice.stop();
  else voice.start(form.language, form.text);
}

function validate() {
  if (form.name.length < 2) return t("enterValidName");
  if (!form.area || form.area.length < 2) return t("enterArea");
  if (!/^\d{6}$/.test(form.pincode)) return t("enterPincode");
  if (!form.ward_number) return t("enterWard");
  if (form.phone && !/^[6-9]\d{9}$/.test(form.phone.replace(/\D/g, ""))) {
    return t("enterValidPhone");
  }
  if (form.text.trim().length < 8) return t("enterComplaintText");
  return "";
}

async function previewComplaint() {
  showAlert("");
  voice.stop();
  const problem = validate();
  if (problem) return showAlert(problem);
  busy.value = true;
  try {
    const result = await api("/complaints/preview", {
      method: "POST",
      body: { text: form.text.trim(), language: form.language }
    });
    preview.value = result;
    previewToken.value = result.preview_token;
    screen.value = "review";
  } catch (error) {
    showAlert(error.message);
  } finally {
    busy.value = false;
  }
}

async function submitComplaint() {
  showAlert("");
  busy.value = true;
  try {
    const result = await api("/complaints", {
      method: "POST",
      body: {
        name: form.name,
        phone: form.phone,
        area: form.area,
        ward_number: form.ward_number,
        pincode: form.pincode,
        preview_token: previewToken.value
      }
    });
    submittedId.value = result.complaint?.public_id || result.complaint_id || "";
    if (!submittedId.value) throw new Error(t("serverNoId"));
    sessionStorage.setItem("jsc_last", JSON.stringify({ id: submittedId.value }));
    screen.value = "done";
  } catch (error) {
    showAlert(error.message);
    screen.value = "form";
  } finally {
    busy.value = false;
  }
}

function resetForm() {
  Object.assign(form, {
    name: "", phone: "", area: "", ward_number: "", pincode: "",
    language: "ta", text: ""
  });
  preview.value = {};
  previewToken.value = "";
  submittedId.value = "";
  alert.message = "";
  screen.value = "form";
}

onBeforeUnmount(() => voice.stop());
</script>