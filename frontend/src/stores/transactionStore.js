import { defineStore } from 'pinia'
import http from '../api/http'

export const useTransactionStore = defineStore('transaction', {
  state: () => ({
    transactions: [],
    loading: false,
    error: null
  }),

  actions: {
    async fetchTransactions() {
      this.loading = true
      this.error = null
      try {
        const response = await http.get('/transactions')
        this.transactions = response.data
      } catch (error) {
        this.error = error.message
      } finally {
        this.loading = false
      }
    },

    async createTransaction(transaction) {
      this.loading = true
      this.error = null
      try {
        const response = await http.post('/transactions', transaction)
        this.transactions.push(response.data)
        return response.data
      } catch (error) {
        this.error = error.message
        throw error
      } finally {
        this.loading = false
      }
    }
  }
})
