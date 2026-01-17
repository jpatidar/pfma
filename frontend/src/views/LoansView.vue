<template>
  <div class="loans-view">
    <h1>Finance App - Loans</h1>
    <LoanForm @loan-created="refreshLoanList" />
    <LoanList ref="loanList" />
  </div>
</template>

<script>
import LoanForm from '../components/LoanForm.vue'
import LoanList from '../components/LoanList.vue'

export default {
  name: 'LoansView',
  components: {
    LoanForm,
    LoanList
  },
  methods: {
    async refreshLoanList() {
      // Force refresh the loan list
      const loanStore = this.$refs.loanList?.loanStore
      if (loanStore) {
        await loanStore.fetchLoans()
      }
    }
  }
}
</script>

<style scoped>
.loans-view {
  font-family: Avenir, Helvetica, Arial, sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  color: #2c3e50;
  margin: 0;
  padding: 20px;
}

h1 {
  text-align: center;
  margin-bottom: 30px;
}
</style>
