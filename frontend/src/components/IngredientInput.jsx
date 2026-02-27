function IngredientInput({ index, ingredient, canRemove, onChange, onRemove }) {
  return (
    <div className="ingredient-row">
      <input
        type="text"
        value={ingredient.name}
        placeholder={`Ingredient ${index + 1} (e.g. Milk / Hindi text)`}
        onChange={(event) => onChange(ingredient.id, 'name', event.target.value)}
      />
      <input
        type="number"
        min="0"
        step="0.1"
        value={ingredient.quantity}
        placeholder="Quantity (g)"
        onChange={(event) => onChange(ingredient.id, 'quantity', event.target.value)}
      />
      <button
        type="button"
        className="btn btn-danger"
        onClick={() => onRemove(ingredient.id)}
        disabled={!canRemove}
      >
        Remove
      </button>
    </div>
  )
}

export default IngredientInput
