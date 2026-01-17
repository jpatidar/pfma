<template>
  <div v-if="show" class="modal-overlay" @click="closeModal">
    <div class="modal-content" @click.stop>
      <div class="modal-header">
        <h2>Edit Loan</h2>
        <button class="close-btn" @click="closeModal">&times;</button>
      </div>
      <form @submit.prevent="handleSubmit">
        <div class="form-group" v-for="field in editableFields" :key="field.key">
          <label :for="field.key">{{ formatFieldName(field.key) }}</label>
          <input
            v-if="isDateField(field.key)"
            type="date"
            :id="field.key"
            v-model="formData[field.key]"
          />
          <input
            v-else-if="isNumberField(field.key)"
            type="number"
            :id="field.key"
            v-model.number="formData[field.key]"
            step="0.01"
          />
          <input
            v-else
            type="text"
            :id="field.key"
            v-model="formData[field.key]"
          />
        </div>
        <div class="modal-actions">
          <button type="button" @click="closeModal" class="cancel-btn">Cancel</button>
          <button type="submit" :disabled="loading" class="save-btn">
            {{ loading ? 'Saving...' : 'Save' }}
          </button>
        </div>
        <div v-if="error" class="error">{{ error }}</div>
      </form>
    </div>
  </div>
</template>

<script>
import { useLoanStore } from '../stores/loanStore'

export default {
  name: 'LoanEditModal',
  props: {
    show: Boolean,
    loan: Object
  },
  setup() {
    const loanStore = useLoanStore()
    return { loanStore }
  },
  data() {
    return {
      formData: {},
      loading: false,
      error: null
    }
  },
  computed: {
    editableFields() {
      if (!this.loan) return []
      // Get all fields except internal ones
      const excludeFields = ['_id', 'id', '__v']
      return Object.keys(this.loan)
        .filter(key => !key.startsWith('_original_') && !excludeFields.includes(key))
        .map(key => ({
          key,
          value: this.loan[key]
        }))
    }
  },
  watch: {
    loan: {
      immediate: true,
      handler(newLoan) {
        if (newLoan) {
          this.formData = { ...newLoan }
          // Convert dates to YYYY-MM-DD format for date inputs
          Object.keys(this.formData).forEach(key => {
            if (this.isDateField(key) && this.formData[key]) {
              const date = new Date(this.formData[key])
              if (!isNaN(date.getTime())) {
                this.formData[key] = date.toISOString().split('T')[0]
              }
            }
          })
        }
      }
    }
  },
  methods: {
    closeModal() {
      this.$emit('close')
      this.formData = {}
      this.error = null
    },
    formatFieldName(key) {
      return key
        .replace(/_/g, ' ')
        .replace(/\b\w/g, l => l.toUpperCase())
    },
    isDateField(key) {
      return key.includes('date') || key.includes('Date')
    },
    isNumberField(key) {
      return ['principal', 'interest', 'emi_date', 'current_installment_number'].includes(key) ||
             typeof this.loan[key] === 'number'
    },
    async handleSubmit() {
      this.loading = true
      this.error = null
      try {
        const loanId = this.loan.id || this.loan._id
        
        // Convert date strings back to ISO format
        const updateData = { ...this.formData }
        Object.keys(updateData).forEach(key => {
          if (this.isDateField(key) && updateData[key]) {
            updateData[key] = new Date(updateData[key]).toISOString()
          }
        })
        
        await this.loanStore.updateLoan(loanId, updateData)
        this.$emit('saved')
        this.closeModal()
      } catch (error) {
        this.error = error.response?.data?.detail || error.message || 'Failed to update loan'
      } finally {
        this.loading = false
      }
    }
  }
}
</script>

<style scoped>
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: rgba(0, 0, 0, 0.5);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
}

.modal-content {
  background: white;
  border-radius: 8px;
  padding: 20px;
  max-width: 600px;
  width: 90%;
  max-height: 80vh;
  overflow-y: auto;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  padding-bottom: 10px;
  border-bottom: 1px solid #eee;
}

.modal-header h2 {
  margin: 0;
}

.close-btn {
  background: none;
  border: none;
  font-size: 24px;
  cursor: pointer;
  color: #999;
}

.close-btn:hover {
  color: #333;
}

.form-group {
  margin-bottom: 15px;
}

.form-group label {
  display: block;
  margin-bottom: 5px;
  font-weight: bold;
  color: #555;
}

.form-group input {
  width: 100%;
  padding: 8px;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 14px;
  box-sizing: border-box;
}

.modal-actions {
  display: flex;
  gap: 10px;
  justify-content: flex-end;
  margin-top: 20px;
}

.cancel-btn, .save-btn {
  padding: 10px 20px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 14px;
}

.cancel-btn {
  background-color: #ccc;
  color: #333;
}

.save-btn {
  background-color: #42b983;
  color: white;
}

.save-btn:disabled {
  background-color: #ccc;
  cursor: not-allowed;
}

.error {
  margin-top: 10px;
  padding: 10px;
  background-color: #fee;
  color: #c33;
  border-radius: 4px;
}
</style>
