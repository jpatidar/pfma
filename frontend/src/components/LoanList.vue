<template>
  <div class="loan-list">
    <h2>Loan Details</h2>
    
    <div v-if="loading && loans.length === 0" class="loading">Loading loans...</div>
    <div v-else-if="error" class="error">{{ error }}</div>
    <div v-else-if="loans.length === 0" class="empty">No loans found. Add a loan to get started.</div>
    <div v-else class="loans-container">
      <div v-for="(loan, index) in loans" :key="getLoanId(loan) || index" class="loan-item">
        <div class="loan-header">
          <h3>Loan #{{ getLoanIdShort(loan) || 'N/A' }}</h3>
          <div class="header-actions">
            <button @click="openEditModal(loan)" class="edit-btn">Edit</button>
            <button @click="handleDelete(getLoanId(loan))" class="delete-btn">Delete</button>
          </div>
        </div>
        <div class="loan-details">
          <div class="detail-row" v-for="field in getLoanFields(loan)" :key="field.key">
            <span class="label">{{ formatFieldName(field.key) }}:</span>
            <span class="value">{{ formatFieldValue(field.key, field.value) }}</span>
            <button @click="editField(loan, field.key)" class="field-edit-btn" title="Edit this field">✏️</button>
          </div>
        </div>
      </div>
    </div>
    
    <LoanEditModal 
      v-if="editingLoan" 
      :show="showEditModal" 
      :loan="editingLoan"
      @close="closeEditModal"
      @saved="handleLoanSaved"
    />
  </div>
</template>

<script>
import { useLoanStore } from '../stores/loanStore'
import LoanEditModal from './LoanEditModal.vue'

export default {
  name: 'LoanList',
  components: {
    LoanEditModal
  },
  setup() {
    const loanStore = useLoanStore()
    return { loanStore }
  },
  data() {
    return {
      showEditModal: false,
      editingLoan: null
    }
  },
  computed: {
    loans() {
      const loans = this.loanStore.loans || []
      console.log('Loans in list:', loans)
      // Ensure all loans have proper id field and filter out any invalid loans
      return loans
        .filter(loan => loan != null)
        .map(loan => {
          if (!loan.id && loan._id) {
            loan.id = loan._id
          }
          // Ensure id is always a string
          if (!loan.id) {
            loan.id = String(loan._id || 'unknown-' + Date.now())
          } else {
            loan.id = String(loan.id)
          }
          return loan
        })
    },
    loading() {
      return this.loanStore.loading
    },
    error() {
      return this.loanStore.error
    }
  },
  mounted() {
    this.loanStore.fetchLoans()
  },
  methods: {
    getLoanId(loan) {
      if (!loan) return 'unknown'
      const id = loan.id || loan._id
      return id ? String(id) : 'unknown'
    },
    getLoanIdShort(loan) {
      try {
        if (!loan) return 'N/A'
        const id = this.getLoanId(loan)
        if (!id) return 'N/A'
        const idStr = String(id)
        if (idStr === 'unknown' || idStr === 'null' || idStr === 'undefined') return 'N/A'
        if (idStr.length > 6) {
          return idStr.slice(-6)
        }
        return idStr || 'N/A'
      } catch (error) {
        console.error('Error in getLoanIdShort:', error, loan)
        return 'N/A'
      }
    },
    getLoanFields(loan) {
      if (!loan) return []
      const excludeFields = ['_id', 'id', '__v']
      return Object.keys(loan)
        .filter(key => !key.startsWith('_original_') && !excludeFields.includes(key))
        .map(key => ({
          key,
          value: loan[key]
        }))
    },
    formatFieldName(key) {
      return key
        .replace(/_/g, ' ')
        .replace(/\b\w/g, l => l.toUpperCase())
    },
    formatFieldValue(key, value) {
      if (value == null || value === '') return 'N/A'
      
      // Format currency fields
      if (key === 'principal') {
        return '₹' + this.formatCurrency(value)
      }
      
      // Format percentage fields
      if (key === 'interest') {
        return value + '%'
      }
      
      // Format date fields
      if (key.includes('date') || key.includes('Date')) {
        return this.formatDate(value)
      }
      
      // Format EMI date
      if (key === 'emi_date') {
        return value + 'th of each month'
      }
      
      // Format numbers
      if (typeof value === 'number') {
        return value.toLocaleString()
      }
      
      return String(value)
    },
    formatCurrency(amount) {
      return new Intl.NumberFormat('en-IN', {
        maximumFractionDigits: 2
      }).format(amount)
    },
    formatDate(dateString) {
      if (!dateString) return 'N/A'
      try {
        const date = new Date(dateString)
        return date.toLocaleDateString('en-IN', {
          year: 'numeric',
          month: 'long',
          day: 'numeric'
        })
      } catch {
        return String(dateString)
      }
    },
    openEditModal(loan) {
      this.editingLoan = { ...loan }
      this.showEditModal = true
    },
    closeEditModal() {
      this.showEditModal = false
      this.editingLoan = null
    },
    editField(loan, fieldKey) {
      this.openEditModal(loan)
    },
    async handleLoanSaved() {
      await this.loanStore.fetchLoans()
      this.closeEditModal()
    },
    async handleDelete(loanId) {
      if (!loanId || loanId === 'unknown') {
        console.error('Cannot delete: loan ID is missing')
        return
      }
      if (confirm('Are you sure you want to delete this loan?')) {
        try {
          await this.loanStore.deleteLoan(loanId)
        } catch (error) {
          console.error('Error deleting loan:', error)
        }
      }
    }
  }
}
</script>

<style scoped>
.loan-list {
  max-width: 1200px;
  margin: 20px auto;
  padding: 20px;
}

.loan-list h2 {
  margin-top: 0;
  color: #333;
}

.loading, .empty {
  text-align: center;
  padding: 20px;
  color: #666;
}

.error {
  padding: 10px;
  background-color: #fee;
  color: #c33;
  border-radius: 4px;
  margin-bottom: 20px;
}

.loans-container {
  display: grid;
  gap: 20px;
}

.loan-item {
  border: 1px solid #ddd;
  border-radius: 8px;
  padding: 20px;
  background-color: #fff;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.loan-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 15px;
  padding-bottom: 15px;
  border-bottom: 1px solid #eee;
}

.loan-header h3 {
  margin: 0;
  color: #42b983;
}

.header-actions {
  display: flex;
  gap: 10px;
}

.edit-btn, .delete-btn {
  padding: 5px 15px;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 14px;
}

.edit-btn {
  background-color: #42b983;
}

.edit-btn:hover {
  background-color: #35a372;
}

.delete-btn {
  background-color: #dc3545;
}

.delete-btn:hover {
  background-color: #c82333;
}

.loan-details {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 15px;
}

.detail-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px;
  background-color: #f9f9f9;
  border-radius: 4px;
  gap: 10px;
}

.detail-row .label {
  font-weight: bold;
  color: #555;
  flex-shrink: 0;
}

.detail-row .value {
  color: #333;
  flex: 1;
  text-align: right;
}

.field-edit-btn {
  background: none;
  border: none;
  cursor: pointer;
  font-size: 14px;
  padding: 2px 5px;
  opacity: 0.5;
}

.field-edit-btn:hover {
  opacity: 1;
}
</style>
