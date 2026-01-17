<template>
  <div class="health-check">
    <h2>Backend Health Check</h2>
    <button @click="checkHealth" :disabled="loading">
      {{ loading ? 'Checking...' : 'Check Health' }}
    </button>
    <div v-if="status" class="status">
      <p><strong>Status:</strong> {{ status.status }}</p>
      <p><strong>Database:</strong> {{ status.database }}</p>
    </div>
    <div v-if="error" class="error">
      <p>Error: {{ error }}</p>
    </div>
  </div>
</template>

<script>
import http from '../api/http'

export default {
  name: 'HealthCheck',
  data() {
    return {
      status: null,
      error: null,
      loading: false
    }
  },
  methods: {
    async checkHealth() {
      this.loading = true
      this.error = null
      try {
        const response = await http.get('/health')
        this.status = response.data
      } catch (error) {
        this.error = error.message
      } finally {
        this.loading = false
      }
    }
  }
}
</script>

<style scoped>
.health-check {
  margin: 20px;
}

button {
  padding: 10px 20px;
  font-size: 16px;
  cursor: pointer;
  background-color: #42b983;
  color: white;
  border: none;
  border-radius: 4px;
}

button:disabled {
  background-color: #ccc;
  cursor: not-allowed;
}

.status {
  margin-top: 20px;
  padding: 10px;
  background-color: #f0f0f0;
  border-radius: 4px;
}

.error {
  margin-top: 20px;
  padding: 10px;
  background-color: #fee;
  color: #c33;
  border-radius: 4px;
}
</style>
