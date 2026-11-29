<template>
  <div class="municipality-app">
    <MunicipalitySidebar :username="username" />

    <main class="main">

      <header class="dashboard-top">
        <div>
          <p class="eyebrow">MUNICIPALITY WORKSPACE</p>

          <h1>
            {{ selectedComplaint ? "Complaint Details" : "All Complaints" }}
          </h1>

          <p class="muted">
            {{
              selectedComplaint
                ? "Review the complete information submitted by the citizen."
                : "View and manage individual citizen complaints."
            }}
          </p>
        </div>

        <div class="table-heading">
          <button
            v-if="route.query.group_id"
            class="btn secondary small"
            @click="backToGroup"
          >
            ← Back to Group Details
          </button>

          <button
            v-if="!selectedComplaint"
            class="btn secondary small"
            @click="loadComplaints"
            :disabled="loading"
          >
            {{ loading ? "Refreshing..." : "↻ Refresh" }}
          </button>
        </div>
      </header>

      <div v-if="error" class="banner error">{{ error }}</div>
      <div v-if="success" class="banner ok">{{ success }}</div>

      <div v-if="loading" class="loading">
        Loading complaints...
      </div>

      <template v-else>

        <template v-if="!selectedComplaint">

          <section class="stats complaint-summary">
            <div class="stat">
              <div class="n">{{ pagination.total }}</div>
              <div class="l">Total complaints</div>
            </div>

            <div class="stat warn">
              <div class="n">{{ statusCounts.pending }}</div>
              <div class="l">Pending</div>
            </div>

            <div class="stat info">
              <div class="n">{{ statusCounts.inProgress }}</div>
              <div class="l">In progress</div>
            </div>

            <div class="stat ok">
              <div class="n">{{ statusCounts.resolved }}</div>
              <div class="l">Resolved</div>
            </div>

            <div class="stat danger">
              <div class="n">{{ statusCounts.needsReview }}</div>
              <div class="l">Needs review</div>
            </div>
          </section>

          <section class="card">
            <h2>Search and filter complaints</h2>

            <div class="filters">

              <div>
                <label for="complaint-search">Search</label>
                <input
                  id="complaint-search"
                  v-model="search"
                  placeholder="ID, citizen, area or issue..."
                  @keyup.enter="applyFilters"
                />
              </div>

              <div>
                <label for="group-id-filter">Group ID</label>
                <input
                  id="group-id-filter"
                  v-model="groupIdFilter"
                  placeholder="JSC-GROUP-001 or 1"
                  @keyup.enter="applyFilters"
                />
              </div>

              <div>
                <label for="department-filter">Department</label>
                <select id="department-filter" v-model="departmentFilter">
                  <option value="">All departments</option>
                  <option
                    v-for="department in departments"
                    :key="department.id"
                    :value="department.id"
                  >
                    {{ department.name }}
                  </option>
                </select>
              </div>

              <div>
                <label for="status-filter">Status</label>
                <select id="status-filter" v-model="statusFilter">
                  <option value="">All status</option>
                  <option value="Pending">Pending</option>
                  <option value="In Progress">In Progress</option>
                  <option value="Resolved">Resolved</option>
                </select>
              </div>

              <div class="filter-action">
                <button class="btn" @click="applyFilters">
                  Search
                </button>

                <button class="btn secondary" @click="clearFilters">
                  Clear
                </button>
              </div>

            </div>
          </section>

          <section class="card">

            <div class="table-heading">
              <div>
                <h2>Complaint records</h2>

                <p class="muted small">
                  Showing {{ complaints.length }} of {{ pagination.total }} complaints
                </p>
              </div>

              <a
                class="btn secondary small"
                href="http://127.0.0.1:5000/api/officer/reports.csv"
                target="_blank"
                rel="noopener"
              >
                Export CSV
              </a>
            </div>

            <div v-if="!complaints.length" class="empty">
              No complaints found.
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
                    <th>Group ID</th>
                    <th>Status</th>
                    <th>Review</th>
                    <th>Action</th>
                  </tr>
                </thead>

                <tbody>
                  <tr
                    v-for="complaint in complaints"
                    :key="complaint.id"
                  >
                    <td><strong>{{ complaint.public_id }}</strong></td>
                    <td>{{ complaint.resident_name }}</td>
                    <td>{{ complaint.department }}</td>
                    <td>{{ complaint.issue_type }}</td>
                    <td>{{ complaint.area }}</td>

                    <td>
                      {{
                        complaint.cluster_id
                          ? groupCode(complaint.cluster_id)
                          : "—"
                      }}
                    </td>

                    <td>
                      <StatusBadge :value="complaint.status" />
                    </td>

                    <td>
                      <StatusBadge
                        :value="complaint.needs_review ? 'Needs Review' : 'Reviewed'"
                      />
                    </td>

                    <td>
                      <button
                        class="btn small"
                        @click="openComplaint(complaint)"
                      >
                        Details
                      </button>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>

            <div v-if="pagination.pages > 1" class="pagination">

              <button
                class="btn secondary small"
                :disabled="!pagination.has_prev"
                @click="changePage(pagination.page - 1)"
              >
                ← Previous
              </button>

              <span class="muted small">
                Page {{ pagination.page }} of {{ pagination.pages }}
              </span>

              <button
                class="btn secondary small"
                :disabled="!pagination.has_next"
                @click="changePage(pagination.page + 1)"
              >
                Next →
              </button>

            </div>
          </section>

        </template>

        <template v-else>

          <div class="table-heading">
            <button class="btn secondary small" @click="backToList">
              ← Back to Complaints
            </button>
          </div>

          <section class="card cluster-detail">

            <div class="modal-head">
              <div>
                <p class="eyebrow">CITIZEN COMPLAINT</p>
                <h2>{{ selectedComplaint.public_id }}</h2>

                <p class="muted small">
                  Submitted {{ formatDate(selectedComplaint.created_at) }}
                </p>
              </div>

              <StatusBadge :value="selectedComplaint.status" />
            </div>

            <div class="divider-line"></div>

            <h2>Citizen information</h2>

            <dl class="group-info">

              <div>
                <dt>Citizen name</dt>
                <dd>{{ selectedComplaint.resident_name }}</dd>
              </div>

              <div>
                <dt>Phone number</dt>
                <dd>{{ selectedComplaint.phone || "Not provided" }}</dd>
              </div>

              <div>
                <dt>Area / Locality</dt>
                <dd>{{ selectedComplaint.area }}</dd>
              </div>

              <div>
                <dt>Ward number</dt>
                <dd>{{ selectedComplaint.ward_number || "Not provided" }}</dd>
              </div>

              <div>
                <dt>Pincode</dt>
                <dd>{{ selectedComplaint.pincode || "Not provided" }}</dd>
              </div>

              <div>
                <dt>Department</dt>
                <dd>{{ selectedComplaint.department }}</dd>
              </div>

              <div>
                <dt>Issue type</dt>
                <dd>{{ selectedComplaint.issue_type }}</dd>
              </div>

              <div>
                <dt>Severity</dt>
                <dd>{{ selectedComplaint.severity }}</dd>
              </div>

              <div>
                <dt>Complaint group</dt>
                <dd>
                  {{
                    selectedComplaint.cluster_id
                      ? groupCode(selectedComplaint.cluster_id)
                      : "Not assigned"
                  }}
                </dd>
              </div>

              <div>
                <dt>Review status</dt>
                <dd>
                  {{ selectedComplaint.needs_review ? "Needs review" : "Reviewed" }}
                </dd>
              </div>

            </dl>

            <div class="divider-line"></div>

            <h2>Complaint description</h2>

            <div class="review-block">
              <p class="field-label">Original citizen submission</p>
              <p>{{ selectedComplaint.original_text || "Not available" }}</p>
            </div>

            <div class="review-block">
              <p class="field-label">English translation</p>
              <p>{{ selectedComplaint.english_text || "Not available" }}</p>
            </div>

            <div class="divider-line"></div>

            <div class="table-heading">
              <div>
                <h2>Review action</h2>
                <p class="muted small">
                  Mark this complaint as reviewed after checking its information.
                </p>
              </div>

              <StatusBadge
                :value="selectedComplaint.needs_review ? 'Needs Review' : 'Reviewed'"
              />
            </div>

            <button
              v-if="selectedComplaint.needs_review"
              class="btn"
              :disabled="reviewing"
              @click="markReviewed"
            >
              {{ reviewing ? "Saving..." : "Mark as Reviewed" }}
            </button>

            <div v-else class="banner ok">
              This complaint has already been reviewed.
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

const username = ref("municipality");

const loading = ref(true);
const reviewing = ref(false);

const error = ref("");
const success = ref("");

const complaints = ref([]);
const departments = ref([]);
const selectedComplaint = ref(null);

const search = ref("");
const groupIdFilter = ref(String(route.query.group_id || ""));
const departmentFilter = ref("");
const statusFilter = ref("");

const pagination = ref({
  page: 1,
  per_page: 20,
  total: 0,
  pages: 0,
  has_next: false,
  has_prev: false
});


const statusCounts = computed(() => {
  return {
    pending: complaints.value.filter(c => c.status === "Pending").length,
    inProgress: complaints.value.filter(c => c.status === "In Progress").length,
    resolved: complaints.value.filter(c => c.status === "Resolved").length,
    needsReview: complaints.value.filter(c => c.needs_review).length
  };
});


function groupCode(id) {
  return `JSC-GROUP-${String(id).padStart(3, "0")}`;
}


function backToGroup() {
  const groupId = route.query.group_id;
  const departmentId = route.query.department_id;

  if (!groupId || !departmentId) {
    router.back();
    return;
  }

  router.push({
    path: "/municipality/departments",
    query: {
      department_id: String(departmentId),
      group_id: String(groupId)
    }
  });
}


async function loadDepartments() {
  const result = await api("/officer/stats");
  departments.value = result.departments || [];
}


async function loadComplaints() {
  loading.value = true;
  error.value = "";

  try {
    const params = new URLSearchParams({
      page: String(pagination.value.page),
      per_page: String(pagination.value.per_page)
    });

    if (search.value.trim()) {
      params.set("search", search.value.trim());
    }

    if (departmentFilter.value) {
      params.set("department_id", departmentFilter.value);
    }

    if (statusFilter.value) {
      params.set("status", statusFilter.value);
    }

    if (groupIdFilter.value.trim()) {
      const enteredGroupId = groupIdFilter.value.trim();

      let numericGroupId = "";

      if (/^\d+$/.test(enteredGroupId)) {
        numericGroupId = enteredGroupId;
      } else {
        const match = enteredGroupId.match(/^JSC-GROUP-(\d+)$/i);

        if (match) {
          numericGroupId = match[1];
        }
      }

      if (!numericGroupId || Number(numericGroupId) < 1) {
        complaints.value = [];
        pagination.value.total = 0;
        pagination.value.pages = 0;
        pagination.value.has_next = false;
        pagination.value.has_prev = false;

        error.value = "Enter a valid Group ID, such as JSC-GROUP-001 or 1.";
        return;
      }

      params.set("cluster_id", String(Number(numericGroupId)));
    }

    const result = await api(
      `/officer/complaints?${params.toString()}`
    );

    complaints.value = result.complaints || [];

    pagination.value = {
      ...pagination.value,
      ...(result.pagination || {})
    };

  } catch (e) {
    error.value = e.message || "Unable to load complaints.";
  } finally {
    loading.value = false;
  }
}


function applyFilters() {
  pagination.value.page = 1;
  loadComplaints();
}


function clearFilters() {
  search.value = "";
  groupIdFilter.value = "";
  departmentFilter.value = "";
  statusFilter.value = "";

  pagination.value.page = 1;

  router.replace({
    path: route.path
  });

  loadComplaints();
}


function changePage(page) {
  pagination.value.page = page;
  loadComplaints();
}


function openComplaint(complaint) {
  selectedComplaint.value = complaint;
  error.value = "";
  success.value = "";
}


function backToList() {
  selectedComplaint.value = null;
  success.value = "";
  error.value = "";
}


async function markReviewed() {
  if (!selectedComplaint.value) return;

  reviewing.value = true;
  error.value = "";
  success.value = "";

  try {
    await api(
      `/officer/complaints/${selectedComplaint.value.id}/review`,
      { method: "PATCH" }
    );

    selectedComplaint.value = {
      ...selectedComplaint.value,
      needs_review: false
    };

    success.value = "Complaint marked as reviewed successfully.";

    await loadComplaints();

  } catch (e) {
    error.value = e.message || "Unable to update review status.";
  } finally {
    reviewing.value = false;
  }
}


onMounted(async () => {
  try {
    const user = await api("/officer/me");

    username.value = user.username || "municipality";

    await loadDepartments();
    await loadComplaints();

  } catch (e) {
    error.value = e.message || "Unable to load complaints.";

    if (error.value.includes("401")) {
      router.replace("/municipality/login");
    }

    loading.value = false;
  }
});
</script>
