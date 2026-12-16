import axios from 'axios'

const baseURL = import.meta.env.VITE_API_BASE_URL?.trim() || 'http://localhost:8000'

export class ApiError extends Error {
  constructor(message, status = null, cause) {
    super(message, { cause })
    this.name = 'ApiError'
    this.status = status
  }
}

const api = axios.create({
  baseURL: baseURL.replace(/\/+$/, ''),
  timeout: 120000,
  headers: {
    'Content-Type': 'application/json',
  },
})

api.interceptors.request.use(
  (config) => config,
  (error) => Promise.reject(new ApiError('The API request could not be prepared.', null, error)),
)

api.interceptors.response.use(
  (response) => response,
  (error) => {
    const status = error.response?.status ?? null
    const detail = error.response?.data?.detail ?? error.response?.data?.error
    let message

    if (typeof detail === 'string') {
      message = detail
    } else if (status) {
      message = `The API returned an error (${status}). Please try again.`
    } else if (error.code === 'ECONNABORTED') {
      message = 'The request took too long. The backend may still be processing the optimizer.'
    } else {
      message = 'Cannot reach the F1 StratPredict API. Check that the backend is running.'
    }

    return Promise.reject(new ApiError(message, status, error))
  },
)

export default api
