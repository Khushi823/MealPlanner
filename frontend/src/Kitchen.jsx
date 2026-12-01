import { useState } from "react";
import "./Kitchen.css";
import API_BASE_URL from "./api";

function Kitchen({ onBack }) {
  const [form, setForm] = useState({
    height: "",
    weight: "",
    age: "",
    gender: "",
    activity_level: "",
    goal: "",
    diet: "",
    ingredients: ""
  });

  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleChange = (e) => {
    setForm({
      ...form,
      [e.target.name]: e.target.value
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    setLoading(true);
    setResults(null);

    const ingredientsList = form.ingredients
      .split(",")
      .map((item) => item.trim())
      .filter((item) => item !== "");

    try {
      const response = await fetch(
        `${API_BASE_URL}/recommend-meals/kitchen`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json"
          },
          body: JSON.stringify({
            height: Number(form.height),
            weight: Number(form.weight),
            age: Number(form.age),
            gender: form.gender,
            activity_level: form.activity_level,
            goal: form.goal,
            diet: form.diet,
            ingredients: ingredientsList
          })
        }
      );

      const result = await response.json();

      if (!response.ok) {
        alert("Could not find suitable meals.");
        return;
      }

      setResults(result);

    } catch (error) {
      console.error("Kitchen error:", error);
      alert("Could not connect to the server.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="kitchen-page">

      <div className="kitchen-top">
        <button onClick={onBack}>
          ← Back to Dashboard
        </button>

        <h1>What's in My Kitchen?</h1>

        <p>
          Enter your available ingredients and find suitable meals.
        </p>
      </div>

      <form className="kitchen-form" onSubmit={handleSubmit}>

        <div className="input-group">
          <label>Height (cm)</label>
          <input
            type="number"
            name="height"
            value={form.height}
            onChange={handleChange}
            placeholder="e.g. 170"
            required
          />
        </div>

        <div className="input-group">
          <label>Weight (kg)</label>
          <input
            type="number"
            name="weight"
            value={form.weight}
            onChange={handleChange}
            placeholder="e.g. 60"
            required
          />
        </div>

        <div className="input-group">
          <label>Age</label>
          <input
            type="number"
            name="age"
            value={form.age}
            onChange={handleChange}
            placeholder="e.g. 21"
            required
          />
        </div>

        <div className="input-group">
          <label>Gender</label>
          <select
            name="gender"
            value={form.gender}
            onChange={handleChange}
            required
          >
            <option value="">Select gender</option>
            <option value="male">Male</option>
            <option value="female">Female</option>
          </select>
        </div>

        <div className="input-group">
          <label>Activity Level</label>
          <select
            name="activity_level"
            value={form.activity_level}
            onChange={handleChange}
            required
          >
            <option value="">Select activity level</option>
            <option value="sedentary">Sedentary</option>
            <option value="light">Light</option>
            <option value="moderate">Moderate</option>
            <option value="active">Active</option>
          </select>
        </div>

        <div className="input-group">
          <label>Goal</label>
          <select
            name="goal"
            value={form.goal}
            onChange={handleChange}
            required
          >
            <option value="">Select your goal</option>
            <option value="weight-loss">Weight Loss</option>
            <option value="weight-maintenance">Weight Maintenance</option>
            <option value="weight-gain">Weight Gain</option>
          </select>
        </div>

        <div className="input-group">
          <label>Diet Preference</label>
          <select
            name="diet"
            value={form.diet}
            onChange={handleChange}
            required
          >
            <option value="">Select diet</option>
            <option value="vegetarian">Vegetarian</option>
            <option value="non-vegetarian">Non-Vegetarian</option>
          </select>
        </div>

        <div className="input-group full-width">
          <label>Available Ingredients</label>
          <textarea
            name="ingredients"
            value={form.ingredients}
            onChange={handleChange}
            placeholder="e.g. rice, tomato, onion, paneer"
            required
          />
          <small>Separate ingredients using commas.</small>
        </div>

        <button
          type="submit"
          className="generate-btn"
          disabled={loading}
        >
          {loading
            ? "Finding Meals..."
            : "Find Meals From My Kitchen →"}
        </button>

      </form>

      {results && (
        <section className="kitchen-results">

          <h2>Recommended Kitchen Meals</h2>

          {results.nutrition && (
            <div className="kitchen-nutrition">
              <div>
                <span>Target Calories</span>
                <strong>
                  {results.nutrition.target_calories} kcal
                </strong>
              </div>

              <div>
                <span>Protein Requirement</span>
                <strong>
                  {results.nutrition.protein_requirement} g
                </strong>
              </div>
            </div>
          )}

          <div className="kitchen-meal-cards">

            {results.recommended_meals?.map((meal) => (
              <div className="kitchen-meal-card" key={meal.id}>

                <span className="meal-type">
                  {meal.meal_type}
                </span>

                <h3>{meal.name}</h3>

                <p>
                  🔥 {meal.calories} kcal
                </p>

                <p>
                  💪 {meal.protein} g protein
                </p>

                <p>
                  🍚 {meal.carbs} g carbs
                </p>

                <p>
                  🥑 {meal.fat} g fat
                </p>

                <p>
                  ✅ Match: {meal.match_percentage}%
                </p>

                {meal.missing_ingredients?.length > 0 && (
                  <p>
                    Missing: {meal.missing_ingredients.join(", ")}
                  </p>
                )}

              </div>
            ))}

          </div>

        </section>
      )}

    </div>
  );
}

export default Kitchen;