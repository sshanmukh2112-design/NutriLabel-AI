const NUTRITION_ROWS = [
  { key: 'energy_kcal', label: 'Energy (kcal)' },
  { key: 'protein_g', label: 'Protein (g)' },
  { key: 'carbs_g', label: 'Carbs (g)' },
  { key: 'fat_g', label: 'Fat (g)' },
  { key: 'fiber_g', label: 'Fiber (g)' },
  { key: 'calcium_mg', label: 'Calcium (mg)' },
  { key: 'iron_mg', label: 'Iron (mg)' },
]

function levelClass(level) {
  const map = {
    Excess: 'level-excess',
    High: 'level-high',
    Moderate: 'level-moderate',
    Low: 'level-low',
    'Very Low': 'level-very-low',
  }
  return map[level] || 'level-low'
}

function complianceClass(status) {
  const map = {
    Compliant: 'status-compliant',
    'Review Recommended': 'status-review',
    'Non-Compliant': 'status-non-compliant',
  }
  return map[status] || 'status-review'
}

function Results({ result }) {
  const rdaEntries = Object.entries(result.rda_percentages || {})
  const analysisEntries = Object.entries(result.rda_analysis || {})
  const compliance = result.compliance || { status: 'Review Recommended', warnings: [] }
  const allergenInfo = result.allergen_info || {
    contains: [],
    suggested_alternatives: {},
  }

  return (
    <section className="results-grid">
      <div className="card">
        <h2>Recipe Summary</h2>
        <p>
          <strong>Name:</strong> {result.recipe_name}
        </p>
        <p>
          <strong>Total Weight:</strong> {result.total_weight} g
        </p>
      </div>

      <div className="card">
        <h2>Nutrition per 100g</h2>
        <table className="data-table">
          <thead>
            <tr>
              <th>Nutrient</th>
              <th>Value</th>
            </tr>
          </thead>
          <tbody>
            {NUTRITION_ROWS.map((row) => (
              <tr key={row.key}>
                <td>{row.label}</td>
                <td>{result.nutrition_per_100g?.[row.key] ?? 0}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="card">
        <h2>RDA Percentages</h2>
        <table className="data-table">
          <thead>
            <tr>
              <th>Nutrient</th>
              <th>%RDA</th>
            </tr>
          </thead>
          <tbody>
            {rdaEntries.map(([name, value]) => (
              <tr key={name}>
                <td>{name}</td>
                <td>{value}%</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="card">
        <h2>RDA Analysis</h2>
        <table className="data-table">
          <thead>
            <tr>
              <th>Nutrient</th>
              <th>Level</th>
              <th>Message</th>
            </tr>
          </thead>
          <tbody>
            {analysisEntries.map(([name, detail]) => (
              <tr key={name}>
                <td>{name}</td>
                <td>
                  <span className={`level-pill ${levelClass(detail.level)}`}>{detail.level}</span>
                </td>
                <td>{detail.message}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="card">
        <h2>Compliance Status</h2>
        <span className={`status-badge ${complianceClass(compliance.status)}`}>
          {compliance.status}
        </span>
        <h3>Warnings</h3>
        {compliance.warnings?.length > 0 ? (
          <ul>
            {compliance.warnings.map((warning) => (
              <li key={warning}>{warning}</li>
            ))}
          </ul>
        ) : (
          <p>No warnings.</p>
        )}
      </div>

      <div className="card">
        <h2>Allergen Info</h2>
        <h3>Contains</h3>
        {allergenInfo.contains?.length > 0 ? (
          <ul>
            {allergenInfo.contains.map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ul>
        ) : (
          <p>None detected.</p>
        )}

        <h3>Suggested Alternatives</h3>
        {Object.keys(allergenInfo.suggested_alternatives || {}).length > 0 ? (
          <ul>
            {Object.entries(allergenInfo.suggested_alternatives).map(([allergen, alternative]) => (
              <li key={allergen}>
                <strong>{allergen}:</strong> {alternative}
              </li>
            ))}
          </ul>
        ) : (
          <p>No alternatives needed.</p>
        )}
      </div>
    </section>
  )
}

export default Results
