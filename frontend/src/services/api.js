const API_URL = 'http://127.0.0.1:8000/calculate'

export async function calculateNutrition(payload) {
  const response = await fetch(API_URL, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(payload),
  })

  let data = null
  try {
    data = await response.json()
  } catch {
    data = null
  }

  if (!response.ok) {
    const detail = typeof data?.detail === 'string' ? data.detail : 'Request failed.'
    throw new Error(detail)
  }

  return data
}
