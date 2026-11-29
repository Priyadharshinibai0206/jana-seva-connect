
<template>
  <div class="municipality-app">

    <MunicipalitySidebar
      :username="username"
      @departments-click="resetView"
    />

    <main class="main">

      <!-- PAGE HEADER -->
      <header class="dashboard-top">
        <div>
          <p class="eyebrow">MUNICIPALITY WORKSPACE</p>

          <h1 v-if="!selectedDepartment">Departments</h1>
          <h1 v-else-if="!selectedCluster">{{ selectedDepartment.name }}</h1>
          <h1 v-else>Complaint Group Details</h1>

          <p class="muted">
            <template v-if="!selectedDepartment">
              View complaints grouped by municipality department.
            </template>

            <template v-else-if="!selectedCluster">
              View complaint groups under {{ selectedDepartment.name }}.
            </template>

            <template v-else>
              Review group information and update its progress.
            </template>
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
        Loading...
      </div>

      <template v-else>

        <template v-if="!selectedDepartment">

          <section class="grid3">
            <div
              v-for="department in departments"
              :key="department.id"
              class="card dept-card"
              @click="openDepartment(department)"
            >
              <div class="department-icon">
                {{ departmentIcon(department.name) }}
              </div>

              <h2>{{ department.name }}</h2>

              <div class="dept-card-count">
                <span class="n">{{ department.complaint_count || 0 }}</span>
                <span class="muted small"> complaints</span>
              </div>

              <p class="muted small">
                Click to view complaint groups →
              </p>
            </div>
          </section>

        </template>

        <template v-else-if="!selectedCluster">

          <div class="table-heading">
            <button class="btn secondary small" @click="resetView">
              ← Back to Departments
            </button>

            <span class="muted small">
              {{ groups.length }} groups
            </span>
          </div>

          <section class="card">

            <div class="filters">

              <div>
                <label for="group-search">Search groups</label>

                <input
                  id="group-search"
                  v-model="groupSearch"
                  type="text"
                  placeholder="Search by group ID, area or issue..."
                />
              </div>

              <div>
                <label for="group-status">Status</label>

                <select id="group-status" v-model="groupStatus">
                  <option value="">All status</option>
                  <option value="Pending">Pending</option>
                  <option value="In Progress">In Progress</option>
                  <option value="Resolved">Resolved</option>
                </select>
              </div>

            </div>

            <div v-if="!filteredGroups.length" class="empty">
              No complaint groups found for this department.
            </div>

            <div v-else class="table-wrap">

              <table>
                <thead>
                  <tr>
                    <th>Group ID</th>
                    <th>Issue type</th>
                    <th>Area</th>
                    <th>Complaints</th>
                    <th>Priority</th>
                    <th>Status</th>
                    <th>Action</th>
                  </tr>
                </thead>

                <tbody>
                  <tr
                    v-for="group in filteredGroups"
                    :key="group.id"
                  >
                    <td>
                      <strong>{{ groupCode(group.id) }}</strong>
                    </td>

                    <td>{{ group.issue_type }}</td>
                    <td>{{ group.area }}</td>
                    <td>{{ group.complaint_count }}</td>

                    <td>
                      <strong>{{ group.priority_score ?? 0 }}/100</strong>
                      <br />
                      <StatusBadge
                        :value="priorityLabel(group.priority_score)"
                      />
                    </td>

                    <td>
                      <StatusBadge :value="group.status" />
                    </td>

                    <td>
                      <button
                        class="btn small"
                        @click="openGroup(group)"
                      >
                        Details
                      </button>
                    </td>
                  </tr>
                </tbody>
              </table>

            </div>
          </section>

        </template>

        <template v-else>

          <div class="table-heading">
            <button class="btn secondary small" @click="backToGroups">
              ← Back to Groups
            </button>
          </div>

          <section class="card cluster-detail">

            <div class="modal-head">
              <div>
                <p class="eyebrow">COMPLAINT GROUP</p>

                <h2>{{ groupCode(selectedCluster.id) }}</h2>

                <p class="muted small">
                  {{ selectedCluster.department }} · {{ selectedCluster.area }}
                </p>
              </div>

              <StatusBadge :value="selectedCluster.status" />
            </div>

            <div class="divider-line"></div>

            <div class="grid3">

              <div class="stat">
                <div class="n">{{ selectedCluster.complaint_count }}</div>
                <div class="l">Linked complaints</div>
              </div>

              <div class="stat">
                <div class="n">{{ selectedCluster.priority_score ?? 0 }}</div>
                <div class="l">Priority score / 100</div>
              </div>

              <div class="stat">
                <div class="n">{{ selectedCluster.severity ?? 0 }}</div>
                <div class="l">Severity level</div>
              </div>

            </div>

            <div class="divider-line"></div>

            <div class="table-heading">
              <div>
                <h2>Linked complaints</h2>

                <p class="muted small">
                  View all individual complaints belonging to this group.
                </p>
              </div>

              <button
                class="btn"
                @click="viewLinkedComplaints"
              >
                View Linked Complaints →
              </button>
            </div>

            <div class="divider-line"></div>

            <h2>Group information</h2>

            <dl class="group-info">

              <div>
                <dt>Department</dt>
                <dd>{{ selectedCluster.department }}</dd>
              </div>

              <div>
                <dt>Issue type</dt>
                <dd>{{ selectedCluster.issue_type }}</dd>
              </div>

              <div>
                <dt>Area</dt>
                <dd>{{ selectedCluster.area }}</dd>
              </div>

              <div>
                <dt>Created on</dt>
                <dd>{{ formatDate(selectedCluster.created_at) }}</dd>
              </div>

              <div class="full">
                <dt>Group summary</dt>
                <dd>{{ selectedCluster.summary || "No summary available." }}</dd>
              </div>

            </dl>

            <div class="divider-line"></div>

            <h2>Update group status</h2>

            <div class="form-row">

              <div>
                <label for="new-status">New status</label>

                <select id="new-status" v-model="newStatus">
                  <option value="Pending">Pending</option>
                  <option value="In Progress">In Progress</option>
                  <option value="Resolved">Resolved</option>
                </select>
              </div>

              <div>
                <label for="status-note">Update note</label>

                <input
                  id="status-note"
                  v-model.trim="statusNote"
                  placeholder="Enter an optional progress note"
                />
              </div>

            </div>

            <button
              class="btn"
              :disabled="updating || newStatus === selectedCluster.status"
              @click="updateStatus"
            >
              {{ updating ? "Updating..." : "Save Status" }}
            </button>

            <div class="divider-line"></div>

            <h2>Status history</h2>

            <div v-if="!history.length" class="empty">
              No status updates recorded yet.
            </div>

            <div v-else class="history-list">

              <div
                v-for="item in history"
                :key="item.id"
                class="history-item"
              >
                <div>
                  <strong>
                    {{ item.old_status || "Created" }}
                    → {{ item.new_status }}
                  </strong>

                  <p class="muted small">
                    {{ item.note || "No additional note" }}
                  </p>

                  <span class="muted small">
                    {{ formatDate(item.changed_at) }}
                  </span>
                </div>

                <StatusBadge :value="item.new_status" />
              </div>

            </div>

          </section>

        </template>

      </template>
    </main>
  </div>
</template>


<script setup>
import { computed, onMounted, ref } from "vue";
import { useRoute, useRouter } from "vue-router";

import StatusBadge from "../components/StatusBadge.vue";
import { api, formatDate } from "../services/api";
import MunicipalitySidebar from "../components/MunicipalitySidebar.vue";


const router = useRouter();
const route = useRoute();

const loading = ref(true);
const updating = ref(false);

const error = ref("");
const success = ref("");

const username = ref("municipality");

const departments = ref([]);
const groups = ref([]);

const selectedDepartment = ref(null);
const selectedCluster = ref(null);

const history = ref([]);

const groupSearch = ref("");
const groupStatus = ref("");

const newStatus = ref("Pending");
const statusNote = ref("");


const filteredGroups = computed(() => {
  return groups.value.filter(group => {

    const search = groupSearch.value.toLowerCase().trim();

    const matchesSearch =
      !search ||
      groupCode(group.id).toLowerCase().includes(search) ||
      (group.issue_type || "").toLowerCase().includes(search) ||
      (group.area || "").toLowerCase().includes(search);

    const matchesStatus =
      !groupStatus.value || group.status === groupStatus.value;

    return matchesSearch && matchesStatus;
  });
});


function resetView() {
  selectedDepartment.value = null;
  selectedCluster.value = null;

  groups.value = [];
  history.value = [];

  groupSearch.value = "";
  groupStatus.value = "";

  success.value = "";
  error.value = "";
}


function groupCode(id) {
  return `JSC-GROUP-${String(id).padStart(3, "0")}`;
}


function priorityLabel(score) {
  const value = Number(score || 0);

  if (value >= 75) return "High";
  if (value >= 45) return "Medium";

  return "Low";
}


function departmentIcon(name) {
  const icons = {
    "Electricity": "⚡",
    "Water Supply": "💧",
    "Roads": "🛣️",
    "Sanitation and Drainage": "🚰",
    "Garbage Collection": "🗑️",
    "Public Health": "🏥"
  };

  return icons[name] || "🏢";
}


async function loadDepartments() {
  const result = await api("/officer/stats");
  departments.value = result.departments || [];
}


async function openDepartment(department) {
  selectedDepartment.value = department;
  selectedCluster.value = null;

  groups.value = [];

  groupSearch.value = "";
  groupStatus.value = "";

  error.value = "";
  success.value = "";

  loading.value = true;

  try {
    const result = await api(
      `/officer/clusters?department_id=${encodeURIComponent(department.id)}`
    );

    groups.value = result.clusters || [];

  } catch (e) {
    error.value = e.message || "Unable to load complaint groups.";
  } finally {
    loading.value = false;
  }
}


async function openGroup(group) {
  error.value = "";
  success.value = "";

  loading.value = true;

  try {
    const [detailResult, historyResult] = await Promise.all([
      api(`/officer/clusters/${group.id}`),
      api(`/officer/clusters/${group.id}/history`)
    ]);

    selectedCluster.value = detailResult.cluster;

    history.value = historyResult.history || [];

    newStatus.value = detailResult.cluster.status;
    statusNote.value = "";

  } catch (e) {
    error.value = e.message || "Unable to load group details.";
  } finally {
    loading.value = false;
  }
}


function backToGroups() {
  selectedCluster.value = null;
  history.value = [];

  success.value = "";
  error.value = "";
}


function viewLinkedComplaints() {
  if (!selectedCluster.value || !selectedDepartment.value) return;

  router.push({
    path: "/municipality/complaints",
    query: {
      group_id: String(selectedCluster.value.id),
      department_id: String(selectedDepartment.value.id)
    }
  });
}


async function restoreGroupFromRoute() {
  const departmentId = route.query.department_id;
  const groupId = route.query.group_id;

  if (!departmentId || !groupId) return;

  const department = departments.value.find(
    item => String(item.id) === String(departmentId)
  );

  if (!department) {
    error.value = "The original department could not be found.";
    return;
  }

  await openDepartment(department);

  if (error.value) return;

  // Find the exact group inside that department.
  const group = groups.value.find(
    item => String(item.id) === String(groupId)
  );

  if (!group) {
    error.value = "The original complaint group could not be found.";
    return;
  }

  await openGroup(group);
}


async function updateStatus() {
  if (!selectedCluster.value) return;

  updating.value = true;

  error.value = "";
  success.value = "";

  try {
    await api(`/officer/clusters/${selectedCluster.value.id}/status`, {
      method: "PATCH",
      body: {
        status: newStatus.value,
        note: statusNote.value
      }
    });

    const clusterId = selectedCluster.value.id;

    await openGroup({ id: clusterId });

    const result = await api(
      `/officer/clusters?department_id=${encodeURIComponent(selectedDepartment.value.id)}`
    );

    groups.value = result.clusters || [];

    success.value = "Group status updated successfully.";

  } catch (e) {
    error.value = e.message || "Unable to update group status.";
  } finally {
    updating.value = false;
  }
}


onMounted(async () => {
  try {
    const user = await api("/officer/me");

    username.value = user.username || "municipality";

    await loadDepartments();

    // If we came back from All Complaints, restore the original group.
    await restoreGroupFromRoute();

  } catch (e) {
    error.value = e.message || "Unable to load departments.";

    if (error.value.includes("401")) {
      router.replace("/municipality/login");
    }
  } finally {
    loading.value = false;
  }
});
</script>
