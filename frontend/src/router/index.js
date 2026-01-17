import { createRouter, createWebHistory } from 'vue-router'
import LoansView from '../views/LoansView.vue'

const routes = [
  {
    path: '/',
    redirect: '/loans'
  },
  {
    path: '/loans',
    name: 'Loans',
    component: LoansView
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
