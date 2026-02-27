import { useState } from 'react'

const API_URL = 'http://localhost:8000/calculate'

function createIngredient() {
  return {
    id: `${Date.now()}-${Math.random().toString(16).slice(2)}`,
    name: '',
    quantity: '',
  }
}

function formatLabel(key) {
  const labels = {
    energy_kcal: 'Energy (kcal)',
    protein: 'Protein (g)',
    carbs: 'Carbs (g)',
    fat: 'Fat (g)',
    sugar: 'Sugar (g)',
    sodium: 'Sodium (mg)',
    calcium: 'Calcium (mg)',
    iron: 'Iron (mg)',
    fiber: 'Fiber (g)',
    saturated_fat: 'Saturated Fat (g)',
    trans_fat: 'Trans Fat (g)',
  }
  return labels[key] || key
}

function App() {
  const [recipeName, setRecipeName] = useState('')
  const [ingredients, setIngredients] = useState([createIngredient()])
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  function updateIngredient(id, field, value) {
    setIngredients((prev) =>
      prev.map((item) => (item.id === id ? { ...item, [field]: value } : item)),
    )
  }

  function addIngredient() {
    setIngredients((prev) => [...prev, createIngredient()])
  }

  function removeIngredient(id) {
    setIngredients((prev) => {
      if (prev.length === 1) {
        return [{ ...prev[0], name: '', quantity: '' }]
      }
      return prev.filter((item) => item.id !== id)
    })
  }

  async function handleSubmit(event) {
    event.preventDefault()
    setError('')
    setResult(null)

    const cleanedIngredients = ingredients
      .map((item) => ({
        name: item.name.trim(),
        quantity: Number(item.quantity),
      }))
      .filter((item) => item.name && item.quantity > 0)

    if (!recipeName.trim()) {
      setError('Please enter recipe name.')
      return
    }

    if (cleanedIngredients.length === 0) {
      setError('Please add at least one valid ingredient.')
      return
    }

    const payload = {
      recipe_name: recipeName.trim(),
      ingredients: cleanedIngredients,
    }

    try {
      setLoading(true)
      const response = await fetch(API_URL, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(payload),
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Failed to calculate nutrition.')
      }

      setResult(data)
    } catch (submitError) {
      setError(submitError.message || 'Something went wrong.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="page">
      <main className="card">
        <h1>NutriLabel AI</h1>
        <p className="subtitle">Recipe Nutrition Calculator</p>

        <form onSubmit={handleSubmit} className="form">
          <label className="field">
            <span>Recipe Name</span>
            <input
              type="text"
              value={recipeName}
              onChange={(event) => setRecipeName(event.target.value)}
              placeholder="e.g. Vegetable Upma"
            />
          </label>

          <section>
            <h2>Ingredients</h2>
            {ingredients.map((ingredient, index) => (
              <div key={ingredient.id} className="ingredient-row">
                <input
                  type="text"
                  placeholder={`Ingredient ${index + 1} name`}
                  value={ingredient.name}
                  onChange={(event) =>
                    updateIngredient(ingredient.id, 'name', event.target.value)
                  }
                />
                <input
                  type="number"
                  min="0"
                  step="0.1"
                  placeholder="Quantity (g)"
                  value={ingredient.quantity}
                  onChange={(event) =>
                    updateIngredient(ingredient.id, 'quantity', event.target.value)
                  }
                />
                <button
                  type="button"
                  className="btn-danger"
                  onClick={() => removeIngredient(ingredient.id)}
                >
                  Remove
                </button>
              </div>
            ))}

            <button type="button" className="btn-secondary" onClick={addIngredient}>
              Add Ingredient
            </button>
          </section>

          <button type="submit" className="btn-primary" disabled={loading}>
            {loading ? 'Calculating...' : 'Calculate Nutrition'}
          </button>

          {error && <p className="error">{error}</p>}
        </form>

        {result && (
          <section className="results">
            <h2>Result</h2>
            <p>
              <strong>Recipe:</strong> {result.recipe_name}
            </p>
            <p>
              <strong>Total Weight:</strong> {result.total_weight} g
            </p>

            <h3>Nutrition per 100g</h3>
            <table className="nutrition-table">
              <thead>
                <tr>
                  <th>Nutrient</th>
                  <th>Value</th>
                </tr>
              </thead>
              <tbody>
                {Object.entries(result.nutrition_per_100g).map(([key, value]) => (
                  <tr key={key}>
                    <td>{formatLabel(key)}</td>
                    <td>{value}</td>
                  </tr>
                ))}
              </tbody>
            </table>

            <h3>%RDA</h3>
            <table className="nutrition-table">
              <thead>
                <tr>
                  <th>Nutrient</th>
                  <th>%RDA</th>
                </tr>
              </thead>
              <tbody>
                {Object.entries(result.rda_percentages).map(([key, value]) => (
                  <tr key={key}>
                    <td>{key}</td>
                    <td>{value}%</td>
                  </tr>
                ))}
              </tbody>
            </table>

            <h3>Allergens</h3>
            {result.allergens.length > 0 ? (
              <ul className="allergen-list">
                {result.allergens.map((allergen) => (
                  <li key={allergen}>{allergen}</li>
                ))}
              </ul>
            ) : (
              <p>No allergens detected.</p>
            )}
          </section>
        )}
      </main>
    </div>
  )
}

export default App
