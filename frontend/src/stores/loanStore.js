import { defineStore } from 'pinia'
import http from '../api/http'

export const useLoanStore = defineStore('loan', {
  state: () => ({
    loans: [],
    loading: false,
    error: null
  }),

  actions: {
    async fetchLoans() {
      this.loading = true
      this.error = null
      try {
        const response = await http.get('/loans')
        // Ensure all loans have id field
        this.loans = (response.data || []).map(loan => {
          if (!loan) return null
          if (loan._id && !loan.id) {
            loan.id = String(loan._id)
          }
          if (!loan.id) {
            loan.id = 'unknown-' + Date.now()
          }
          return loan
        }).filter(loan => loan != null)
      } catch (error) {
        console.error('Error fetching loans:', error)
        this.error = error.response?.data?.detail || error.message || 'Failed to fetch loans'
      } finally {
        this.loading = false
      }
    },

    async createLoan(loan) {
      this.loading = true
      this.error = null
      try {
        const response = await http.post('/loans', loan)
        console.log('Loan created successfully:', response.data)
        // Ensure the loan has an id field
        const loanData = response.data || {}
        if (loanData._id && !loanData.id) {
          loanData.id = String(loanData._id)
        }
        if (!loanData.id) {
          loanData.id = 'unknown-' + Date.now()
        }
        this.loans.unshift(loanData)
        return loanData
      } catch (error) {
        console.error('Error creating loan:', error)
        this.error = error.response?.data?.detail || error.message || 'Failed to create loan'
        throw error
      } finally {
        this.loading = false
      }
    },

    async updateLoan(loanId, loan) {
      this.loading = true
      this.error = null
      try {
        const response = await http.put(`/loans/${loanId}`, loan)
        const loanData = response.data
        if (loanData._id && !loanData.id) {
          loanData.id = loanData._id
        }
        const index = this.loans.findIndex(l => (l.id || l._id) === loanId)
        if (index !== -1) {
          this.loans[index] = loanData
        }
        return loanData
      } catch (error) {
        console.error('Error updating loan:', error)
        this.error = error.response?.data?.detail || error.message || 'Failed to update loan'
        throw error
      } finally {
        this.loading = false
      }
    },

    async deleteLoan(loanId) {
      this.loading = true
      this.error = null
      try {
        await http.delete(`/loans/${loanId}`)
        this.loans = this.loans.filter(l => (l.id || l._id) !== loanId)
      } catch (error) {
        console.error('Error deleting loan:', error)
        this.error = error.response?.data?.detail || error.message || 'Failed to delete loan'
        throw error
      } finally {
        this.loading = false
      }
    }
  }
})
