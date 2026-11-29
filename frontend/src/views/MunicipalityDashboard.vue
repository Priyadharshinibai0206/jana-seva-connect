
<template>
  <div class="municipality-app">
      <MunicipalitySidebar
        :username="username"
        @logout="logout"/>

    <main class="main">
      <header class="dashboard-top">
        <div>
          <p class="eyebrow">MUNICIPALITY WORKSPACE</p>
          <h1>Overview</h1>
          <p class="muted">
            Monitor citizen complaints and municipality progress.
          </p>
        </div>

        <button class="btn secondary small" @click="refreshDashboard" :disabled="loading">
          {{ loading ? "Refreshing..." : "↻ Refresh" }}
        </button>
      </header>

      <div v-if="error" class="banner error">
        {{ error }}
      </div>

      <div v-if="loading" class="loading">
        Loading dashboard...
      </div>

      <template v-else>
        <section class="stats">
          <div class="stat">
            <div class="n">{{ stats.total_complaints ?? 0 }}</div>
            <div class="l">Total complaints</div>
          </div>

          <div class="stat">
            <div class="n">{{ stats.total_clusters ?? 0 }}</div>
            <div class="l">Complaint groups</div>
          </div>

          <div class="stat warn">
            <div class="n">{{ stats.pending ?? 0 }}</div>
            <div class="l">Pending groups</div>
          </div>

          <div class="stat info">
            <div class="n">{{ stats.in_progress ?? 0 }}</div>
            <div class="l">Groups in progress</div>
          </div>

          <div class="stat ok">
            <div class="n">{{ stats.resolved ?? 0 }}</div>
            <div class="l">Resolved groups</div>
          </div>

          <div class="stat danger">
            <div class="n">{{ stats.needs_review ?? 0 }}</div>
            <div class="l">Needs review</div>
          </div>
        </section>

        <section class="card">
          <h2>Complaint group status</h2>
          <p class="muted small">
            Current distribution of groups by their progress status.
          </p>

          <div class="grid3">
            <div>
              <div class="department-bar-head">
                <span>Pending</span>
                <strong>{{ stats.pending ?? 0 }}</strong>
              </div>
              <div class="bar-track">
                <div
                  class="bar-fill"
                  :style="{
                    width: statusPercent('pending') + '%',
                    background: '#e5a13b'
                  }"
                ></div>
              </div>
            </div>

            <div>
              <div class="department-bar-head">
                <span>In Progress</span>
                <strong>{{ stats.in_progress ?? 0 }}</strong>
              </div>
              <div class="bar-track">
                <div
                  class="bar-fill"
                  :style="{
                    width: statusPercent('in_progress') + '%',
                    background: '#438ac7'
                  }"
                ></div>
              </div>
            </div>

            <div>
              <div class="department-bar-head">
                <span>Resolved</span>
                <strong>{{ stats.resolved ?? 0 }}</strong>
              </div>
              <div class="bar-track">
                <div
                  class="bar-fill"
                  :style="{
                    width: statusPercent('resolved') + '%',
                    background: '#229b76'
                  }"
                ></div>
              </div>
            </div>
          </div>
        </section>

        <div class="grid2">
          <!-- DEPARTMENT CHART -->
          <section class="card">
            <h2>Department-wise complaints</h2>
            <p class="muted small">
              Number of complaints received by each department.
            </p>

            <div v-if="!stats.departments?.length" class="empty">
              No department data available.
            </div>

            <div
              v-for="department in stats.departments || []"
              :key="department.id"
              class="department-bar"
            >
              <div class="department-bar-head">
                <span>{{ department.name }}</span>
                <strong>{{ department.complaint_count }}</strong>
              </div>

              <div class="bar-track">
                <div
                  class="bar-fill"
                  :style="{
                    width: departmentPercent(department.complaint_count) + '%'
                  }"
                ></div>
              </div>
            </div>
          </section>

          <section class="card">
            <h2>Locality-wise complaints</h2>
            <p class="muted small">
              Areas receiving the highest number of complaints.
            </p>

            <div v-if="!stats.localities?.length" class="empty">
              No locality data available.
            </div>

            <div
              v-for="locality in stats.localities || []"
              :key="locality.area"
              class="department-bar"
            >
              <div class="department-bar-head">
                <span>{{ locality.area }}</span>
                <strong>{{ locality.complaint_count }}</strong>
              </div>

              <div class="bar-track">
                <div
                  class="bar-fill"
                  :style="{
                    width: localityPercent(locality.complaint_count),
                    background: '#229b76'
                  }"
                ></div>
              </div>
            </div>
          </section>
        </div>

        <section class="card">
          <div class="table-heading">
            <div>
              <h2>Recent complaints</h2>
              <p class="muted small">
                Latest complaints submitted by citizens.
              </p>
            </div>
          </div>

          <div v-if="!recentComplaints.length" class="empty">
            No complaints received yet.
          </div>

          <div v-else class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Complaint ID</th>
                  <th>Citizen</th>
                  <th>Department</th>
                  <th>Issue</th>
                  <th>Area</th>
                  <th>Status</th>
                  <th>Date</th>
                </tr>
              </thead>

              <tbody>
                <tr v-for="complaint in recentComplaints" :key="complaint.id">
                  <td><strong>{{ complaint.public_id }}</strong></td>
                  <td>{{ complaint.resident_name }}</td>
                  <td>{{ complaint.department }}</td>
                  <td>{{ complaint.issue_type }}</td>
                  <td>{{ complaint.area }}</td>
                  <td>
                    <StatusBadge :value="complaint.status" />
                  </td>
                  <td>{{ formatDate(complaint.created_at) }}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </section>
      </template>
    </main>
  </div>
</template>

<script setup>
import { onMounted, ref } from "vue";
import { useRouter } from "vue-router";

import StatusBadge from "../components/StatusBadge.vue";
import { api, formatDate } from "../services/api";
import MunicipalitySidebar from "../components/MunicipalitySidebar.vue";

const router = useRouter();

const loading = ref(true);
const error = ref("");

const username = ref("municipality");
const stats = ref({});
const recentComplaints = ref([]);


function departmentPercent(count) {
  const values = (stats.value.departments || []).map(
    item => Number(item.complaint_count || 0)
  );

  const maximum = Math.max(1, ...values);

  return Math.max(2, (Number(count || 0) / maximum) * 100);
}

function localityPercent(count) {
  const values = (stats.value.localities || []).map(
    item => Number(item.complaint_count || 0)
  );

  const maximum = Math.max(1, ...values);

  return Math.max(2, (Number(count || 0) / maximum) * 100) + "%";
}

function statusPercent(status) {
  const pending = Number(stats.value.pending || 0);
  const progress = Number(stats.value.in_progress || 0);
  const resolved = Number(stats.value.resolved || 0);

  const total = pending + progress + resolved;

  if (!total) return 0;

  return (Number(stats.value[status] || 0) / total) * 100;
}

async function loadDashboard() {
  error.value = "";

  const [statsResult, complaintsResult] = await Promise.all([
    api("/officer/stats"),
    api("/officer/complaints?page=1&per_page=5")
  ]);

  stats.value = statsResult;
  recentComplaints.value = complaintsResult.complaints || [];
}

async function refreshDashboard() {
  loading.value = true;

  try {
    await loadDashboard();
  } catch (e) {
    error.value = e.message || "Unable to load dashboard.";
  } finally {
    loading.value = false;
  }
}

async function logout() {
  try {
    await api("/officer/logout", {
      method: "POST"
    });
  } catch {
  }

  router.replace("/municipality/login");
}

onMounted(async () => {
  try {
    const user = await api("/officer/me");
    username.value = user.username || "municipality";

    await loadDashboard();
  } catch (e) {
    error.value = e.message || "Unable to load dashboard.";

    if (
      error.value.toLowerCase().includes("unauthorized") ||
      error.value.includes("401")
    ) {
      router.replace("/municipality/login");
    }
  } finally {
    loading.value = false;
  }
});
</script>
