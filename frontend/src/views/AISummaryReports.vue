
<template>
  <div class="municipality-app">
    <MunicipalitySidebar :username="username" />

    <main class="main">

      <header class="dashboard-top">
        <div>
          <p class="eyebrow">MUNICIPALITY WORKSPACE</p>
          <h1>AI Report Generation</h1>
          <p class="muted">
            Generate AI-powered reports from citizen complaints.
          </p>
        </div>
      </header>

      <div v-if="error" class="banner error">
        {{ error }}
      </div>

      <div v-if="success" class="banner ok">
        {{ success }}
      </div>

      <div v-if="loading" class="loading">
        Loading complaint data...
      </div>

      <template v-else>

        <section class="card report-section">

          <div class="section-heading">
            <div>
              <h2>Group-wise AI Report</h2>
              <p class="muted">
                Generate an AI analysis of a selected complaint group.
              </p>
            </div>
          </div>

          <div class="filters">

            <div>
              <label>Select complaint group</label>

              <select v-model="selectedGroup">
                <option value="">Choose a complaint group</option>

                <option
                  v-for="group in groups"
                  :key="group.id"
                  :value="String(group.id)"
                >
                  {{ groupCode(group.id) }} -
                  {{ group.issue_type }} ({{ group.area }})
                </option>
              </select>
            </div>

            <div class="filter-action">
              <button
                class="btn"
                :disabled="!selectedGroup || generating"
                @click="generateGroupReport"
              >
                {{ generating && reportType === "group"
                  ? "Generating AI Report..."
                  : "✦ Generate AI Report"
                }}
              </button>
            </div>

          </div>
        </section>

        <section class="card report-section">

          <div class="section-heading">
            <div>
              <h2>Department-wise AI Report</h2>
              <p class="muted">
                Generate an AI analysis of complaints received by a department.
              </p>
            </div>
          </div>

          <div class="filters">

            <div>
              <label>Select department</label>

              <select v-model="selectedDepartment">
                <option value="">Choose a department</option>

                <option
                  v-for="department in departments"
                  :key="department.id"
                  :value="String(department.id)"
                >
                  {{ department.name }}
                </option>
              </select>
            </div>

            <div class="filter-action">
              <button
                class="btn"
                :disabled="!selectedDepartment || generating"
                @click="generateDepartmentReport"
              >
                {{ generating && reportType === "department"
                  ? "Generating AI Report..."
                  : "✦ Generate AI Report"
                }}
              </button>
            </div>

          </div>
        </section>

        <section v-if="generating" class="card report-loading">
          <div class="loading">
            <strong>AI is preparing your report...</strong>
            <p class="muted">
              Analysing complaint information and preparing recommendations.
              Please wait.
            </p>
          </div>
        </section>

        <section v-if="generatedReport" class="card report-section">

          <div class="section-heading">
            <div>
              <p class="eyebrow">AI-GENERATED REPORT</p>

              <h2>{{ generatedReport.title }}</h2>

              <p class="muted small">
                Generated: {{ formattedGeneratedAt }}
              </p>
            </div>
          </div>

          <div class="divider-line"></div>

          <div class="ai-report-content">

            <template v-if="reportSections.length">

              <article
                v-for="(section, index) in reportSections"
                :key="index"
                class="report-content-section"
              >

                <h3>
                  <span class="report-number">
                    {{ String(index + 1).padStart(2, "0") }}
                  </span>

                  {{ section.heading }}
                </h3>

                <p
                  v-for="(paragraph, pIndex) in section.paragraphs"
                  :key="'p-' + pIndex"
                  class="report-paragraph"
                >
                  {{ paragraph }}
                </p>

                <ul
                  v-if="section.bullets.length"
                  class="report-bullets"
                >
                  <li
                    v-for="(bullet, bIndex) in section.bullets"
                    :key="'b-' + bIndex"
                  >
                    {{ bullet }}
                  </li>
                </ul>

              </article>

            </template>

            <div v-else class="empty">
              The AI response did not contain report text.
            </div>

          </div>

          <div class="divider-line"></div>

          <p class="muted small">
            This report was generated using AI analysis of complaint records.
          </p>

        </section>

        <div
          v-if="!generatedReport && !generating"
          class="empty"
        >
          Select a complaint group or department to generate an AI report.
        </div>

      </template>
    </main>
  </div>
</template>


<script setup>
import { ref, computed, onMounted } from "vue";

import MunicipalitySidebar from "../components/MunicipalitySidebar.vue";
import { api } from "../services/api";


const username = ref("municipality");

const departments = ref([]);
const groups = ref([]);

const loading = ref(true);
const generating = ref(false);

const error = ref("");
const success = ref("");

const selectedGroup = ref("");
const selectedDepartment = ref("");

const reportType = ref("");
const generatedReport = ref(null);


function groupCode(id) {
  return `JSC-GROUP-${String(id).padStart(3, "0")}`;
}


const formattedGeneratedAt = computed(() => {

  const value = generatedReport.value?.generated_at;

  if (!value) return "Recently generated";

  const date = new Date(value);

  if (Number.isNaN(date.getTime())) {
    return value;
  }

  return date.toLocaleString("en-IN", {
    dateStyle: "medium",
    timeStyle: "short"
  });
});


function parseReport(content) {

  const headings = [
    "Executive Summary",
    "Major Complaint Patterns",
    "Affected Areas and Common Issues",
    "Severity and Public Impact",
    "Current Resolution Status",
    "Recommended Actions",
    "Conclusion"
  ];

  const sections = [];
  let currentSection = null;

  const lines = (content || "").split(/\r?\n/);

  for (const rawLine of lines) {

    const line = rawLine.trim();

    // Ignore blank lines and horizontal separators.
    if (!line || /^[-_*]{3,}$/.test(line)) {
      continue;
    }

    const cleanLine = line
      .replace(/^#{1,6}\s*/, "")
      .replace(/^\*\*(.*?)\*\*$/, "$1")
      .replace(/^\d+[\.)]\s*/, "")
      .replace(/^\d+\.\s*/, "")
      .replace(/:$/, "")
      .trim();

    const matchedHeading = headings.find(
      heading =>
        cleanLine.toLowerCase() === heading.toLowerCase()
    );

    if (matchedHeading) {

      currentSection = {
        heading: matchedHeading,
        paragraphs: [],
        bullets: []
      };

      sections.push(currentSection);
      continue;
    }

    if (!currentSection) {
      continue;
    }

    if (/^[-*•]\s+/.test(line) || /^\d+[.)]\s+/.test(line)) {

      const bullet = line
        .replace(/^[-*•]\s+/, "")
        .replace(/^\d+[.)]\s+/, "")
        .replace(/\*\*/g, "")
        .trim();

      currentSection.bullets.push(bullet);

    } else {

      // Handle normal paragraphs.
      const paragraph = line
        .replace(/\*\*/g, "")
        .replace(/^\\\|/, "|")
        .trim();

      if (paragraph) {
        currentSection.paragraphs.push(paragraph);
      }
    }
  }

  return sections;
}


const reportSections = computed(() => {
  return parseReport(generatedReport.value?.content || "");
});


async function generateGroupReport() {

  if (!selectedGroup.value || generating.value) return;

  await requestAIReport(
    "group",
    `/officer/reports/group/${selectedGroup.value}`
  );
}


async function generateDepartmentReport() {

  if (!selectedDepartment.value || generating.value) return;

  await requestAIReport(
    "department",
    `/officer/reports/department/${selectedDepartment.value}`
  );
}


async function requestAIReport(type, endpoint) {

  generating.value = true;
  reportType.value = type;

  error.value = "";
  success.value = "";
  generatedReport.value = null;

  try {

    const response = await api(endpoint, {
      method: "POST"
    });

    if (!response || !response.content) {
      throw new Error("The AI returned an empty report. Please try again.");
    }

    generatedReport.value = {
      title: response.title,
      content: response.content,
      generated_at: response.generated_at
    };

    success.value = "AI report generated successfully.";

  } catch (err) {

    generatedReport.value = null;

    error.value =
      err.message || "Unable to generate the AI report.";

  } finally {

    generating.value = false;
    reportType.value = "";

  }
}


async function loadReports() {

  loading.value = true;
  error.value = "";

  try {

    const [statsResult, groupResult] = await Promise.all([
      api("/officer/stats"),
      api("/officer/clusters")
    ]);

    departments.value = statsResult.departments || [];
    groups.value = groupResult.clusters || [];

  } catch (err) {

    error.value =
      err.message || "Unable to load complaint information.";

  } finally {

    loading.value = false;

  }
}


onMounted(loadReports);
</script>
