<template>
  <div class="loan-form">
    <h2>Add Loan Details</h2>
    <form @submit.prevent="handleSubmit">
      <div class="form-group">
        <label for="principal">Principal Amount *</label>
        <input
          type="number"
          id="principal"
          v-model.number="form.principal"
          step="0.01"
          min="0"
          required
        />
      </div>

      <div class="form-group">
        <label for="interest">Interest Rate (%) *</label>
        <input
          type="number"
          id="interest"
          v-model.number="form.interest"
          step="0.01"
          min="0"
          required
        />
      </div>

      <div class="form-group">
        <label for="start_date">Start Date *</label>
        <input
          type="date"
          id="start_date"
          v-model="form.start_date"
          required
        />
      </div>

      <div class="form-group">
        <label for="end_date">End Date *</label>
        <input
          type="date"
          id="end_date"
          v-model="form.end_date"
          required
        />
      </div>

      <div class="form-group">
        <label for="emi_date">EMI Date (Day of Month) *</label>
        <input
          type="number"
          id="emi_date"
          v-model.number="form.emi_date"
          min="1"
          max="31"
          required
        />
      </div>

      <div class="form-group">
        <label for="current_installment_number">Current Installment Number</label>
        <input
          type="number"
          id="current_installment_number"
          v-model.number="form.current_installment_number"
          min="0"
        />
      </div>

      <div class="form-group">
        <label for="current_emi_date">Current EMI Date</label>
        <input
          type="date"
          id="current_emi_date"
          v-model="form.current_emi_date"
        />
      </div>

      <button type="submit" :disabled="loading">
        {{ loading ? 'Adding...' : 'Add Loan' }}
      </button>

      <div v-if="error" class="error">
        {{ error }}
      </div>
    </form>
  </div>
</template>

<script>
import { useLoanStore } from '../stores/loanStore'

export default {
  name: 'LoanForm',
  setup() {
    const loanStore = useLoanStore()
    return { loanStore }
  },
  data() {
    return {
      form: {
        principal: null,
        interest: null,
        start_date: '',
        end_date: '',
        emi_date: null,
        current_installment_number: 0,
        current_emi_date: null
      }
    }
  },
  computed: {
    loading() {
      return this.loanStore.loading
    },
    error() {
      return this.loanStore.error
    }
  },
  methods: {
    async handleSubmit() {
      try {
        const loanData = {
          principal: this.form.principal,
          interest: this.form.interest,
          start_date: new Date(this.form.start_date).toISOString(),
          end_date: new Date(this.form.end_date).toISOString(),
          emi_date: this.form.emi_date,
          current_installment_number: this.form.current_installment_number || 0,
          current_emi_date: this.form.current_emi_date 
            ? new Date(this.form.current_emi_date).toISOString() 
            : null
        }
        
        console.log('Submitting loan data:', loanData)
        await this.loanStore.createLoan(loanData)
        console.log('Loan created, resetting form')
        
        // Reset form
        this.form = {
          principal: null,
          interest: null,
          start_date: '',
          end_date: '',
          emi_date: null,
          current_installment_number: 0,
          current_emi_date: null
        }
        
        // Emit event to refresh list (though store should handle this)
        this.$emit('loan-created')
      } catch (error) {
        console.error('Error creating loan:', error)
        // Error is already set in the store, so it will be displayed
      }
    }
  }
}
</script>

<style scoped>
.loan-form {
  max-width: 600px;
  margin: 20px auto;
  padding: 20px;
  border: 1px solid #ddd;
  border-radius: 8px;
  background-color: #f9f9f9;
}

.loan-form h2 {
  margin-top: 0;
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

.form-group input:focus {
  outline: none;
  border-color: #42b983;
}

button {
  width: 100%;
  padding: 10px;
  background-color: #42b983;
  color: white;
  border: none;
  border-radius: 4px;
  font-size: 16px;
  cursor: pointer;
  margin-top: 10px;
}

button:disabled {
  background-color: #ccc;
  cursor: not-allowed;
}

button:hover:not(:disabled) {
  background-color: #35a372;
}

.error {
  margin-top: 10px;
  padding: 10px;
  background-color: #fee;
  color: #c33;
  border-radius: 4px;
}
</style>
