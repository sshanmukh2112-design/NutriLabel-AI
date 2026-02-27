import { useState } from 'react'

import IngredientInput from './components/IngredientInput'
import Results from './components/Results'
import { calculateNutrition } from './services/api'

function createIngredient() {
  return {
    id: `${Date.now()}-${Math.random().toString(16).slice(2)}`,
    name: '',
    quantity: '',
  }
}

function App() {
  const [recipeName, setRecipeName] = useState('')
  const [ingredients, setIngredients] = useState([createIngredient()])
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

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

    const payload = {
      recipe_name: recipeName.trim(),
      ingredients: ingredients
        .map((item) => ({
          name: item.name.trim(),
          quantity: Number(item.quantity),
        }))
        .filter((item) => item.name && item.quantity > 0),
    }

    if (!payload.recipe_name) {
      setError('Please enter recipe name.')
      return
    }

    if (payload.ingredients.length === 0) {
      setError('Please add at least one valid ingredient.')
      return
    }

    try {
      setLoading(true)
      const data = await calculateNutrition(payload)
      setResult(data)
    } catch (submitError) {
      setError(submitError.message || 'Unable to calculate nutrition.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="page">
      <main className="container">
        <section className="card">
          <h1>NutriLabel AI</h1>
          <p className="subtitle">Nutrition Label Assistant</p>
          <p className="hint">Try ingredients in English or local language (for example, Hindi text).</p>

          <form onSubmit={handleSubmit} className="form">
            <label className="field">
              <span>Recipe Name</span>
              <input
                type="text"
                value={recipeName}
                onChange={(event) => setRecipeName(event.target.value)}
                placeholder="e.g. Breakfast Bowl"
              />
            </label>

            <div className="ingredients-block">
              <div className="section-header">
                <h2>Ingredients</h2>
                <button type="button" className="btn btn-outline" onClick={addIngredient}>
                  Add Ingredient
                </button>
              </div>

              {ingredients.map((ingredient, index) => (
                <IngredientInput
                  key={ingredient.id}
                  index={index}
                  ingredient={ingredient}
                  canRemove={ingredients.length > 1}
                  onChange={updateIngredient}
                  onRemove={removeIngredient}
                />
              ))}
            </div>

            <button type="submit" className="btn btn-primary" disabled={loading}>
              {loading ? 'Calculating...' : 'Calculate'}
            </button>
          </form>

          {error && <p className="error">{error}</p>}
        </section>

        {result && <Results result={result} />}
      </main>
    </div>
  )
}

export default App
