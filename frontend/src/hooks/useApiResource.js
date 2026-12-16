import { useCallback, useEffect, useState } from 'react'
import { ApiError } from '../lib/api'

const inFlightRequests = new WeakMap()

function loadResource(loader) {
  const pendingRequest = inFlightRequests.get(loader)
  if (pendingRequest) return pendingRequest

  const request = Promise.resolve().then(loader)
  inFlightRequests.set(loader, request)
  request.then(
    () => {
      if (inFlightRequests.get(loader) === request) inFlightRequests.delete(loader)
    },
    () => {
      if (inFlightRequests.get(loader) === request) inFlightRequests.delete(loader)
    },
  )
  return request
}

export function getErrorMessage(error) {
  if (error instanceof ApiError) return error.message
  if (error instanceof Error) return error.message
  return 'Something went wrong while loading this data.'
}

export function useApiResource(loader) {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const reload = useCallback(async () => {
    setLoading(true)
    setError('')
    try {
      const result = await loadResource(loader)
      setData(result)
    } catch (requestError) {
      setError(getErrorMessage(requestError))
    } finally {
      setLoading(false)
    }
  }, [loader])

  useEffect(() => {
    let active = true

    async function loadInitialData() {
      try {
        const result = await loadResource(loader)
        if (active) setData(result)
      } catch (requestError) {
        if (active) setError(getErrorMessage(requestError))
      } finally {
        if (active) setLoading(false)
      }
    }

    loadInitialData()
    return () => {
      active = false
    }
  }, [loader])

  return { data, loading, error, reload }
}
