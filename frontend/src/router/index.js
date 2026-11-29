import { createRouter, createWebHistory } from 'vue-router'

import HomeView from '../views/HomeView.vue'
import ReportComplaint from '../views/ReportComplaint.vue'
import TrackComplaint from '../views/TrackComplaint.vue'

import MunicipalityLogin from '../views/MunicipalityLogin.vue'
import MunicipalityDashboard from '../views/MunicipalityDashboard.vue'
import Departments from '../views/Departments.vue'
import AllComplaints from '../views/AllComplaints.vue'
import AISummaryReports from '../views/AISummaryReports.vue'

const routes = [
  {
    path: '/',
    name: 'home',
    component: HomeView
  },
  {
    path: '/report',
    name: 'report',
    component: ReportComplaint
  },
  {
    path: '/track',
    name: 'track',
    component: TrackComplaint
  },
  {
    path: '/municipality/login',
    name: 'municipality-login',
    component: MunicipalityLogin
  },
  {
    path: '/municipality/dashboard',
    name: 'municipality-dashboard',
    component: MunicipalityDashboard
  },
  {
    path: '/municipality/departments',
    name: 'municipality-departments',
    component: Departments
  },
  {
    path: '/municipality/complaints',
    name: 'municipality-complaints',
    component: AllComplaints
  },
  {
    path: '/municipality/reports',
    name: 'municipality-reports',
    component: AISummaryReports
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
