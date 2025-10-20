import axios from 'axios'

const API_BASE = 'http://localhost:8000'

export async function uploadFile(file) {
  const form = new FormData()
  form.append('file', file)
  return axios.post(`${API_BASE}/upload`, form, {
    headers: { 'Content-Type': 'multipart/form-data' }
  })
}

export async function askQuestion(question, k=4) {
  return axios.post(`${API_BASE}/ask`, { question, k })
}

export async function listDocs() {
  return axios.get(`${API_BASE}/list`)
}
