import { useState } from "react";
import "./MealPlan.css";
import API_BASE_URL from "./api";

function MealPlan({ onBack, onNavigate }) {
  const [form, setForm] = useState({
    height: "",
    weight: "",
    age: "",
    gender: "",
    activity_level: "",
    goal: "",
    diet: ""
  });

  const [mealPlan, setMealPlan] = useState(null);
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
    setMealPlan(null);

    try {
         const response = await fetch(
         `${API_BASE_URL}/recommend-meals`,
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
            diet: form.diet
          })
        }
      );

      const result = await response.json();

      if (!response.ok) {
        alert("Could not generate meal plan.");
        return;
      }

      setMealPlan(result);

    } catch (error) {
      console.error(error);
      alert("Could not connect to the server.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="meal-plan-page">

      <div className="meal-plan-top">
        <button onClick={onBack}>
          ← Back to Dashboard
        </button>

        <h1>Create Your Meal Plan</h1>

        <p>
          Tell us about yourself and let AI create
          a personalized daily meal plan.
        </p>
      </div>


      {/* FORM */}

      <form className="meal-form" onSubmit={handleSubmit}>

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

        <button
          type="submit"
          className="generate-btn"
          disabled={loading}
        >
          {loading ? "Creating Plan..." : "Generate My Meal Plan →"}
        </button>

      </form>


      {/* RESULT */}

      {mealPlan && (
        <section className="meal-result">

          <h2>Your AI Meal Plan</h2>

        <div className="nutrition-summary">
            <div>
              <span>BMR</span>
              <strong>
              {mealPlan.nutrition?.bmr ?? "—"} kcal
              </strong>
            </div>

            <div>
              <span>Daily Calories</span>
               <strong>
               {mealPlan.nutrition?.daily_calories ?? "—"} kcal
               </strong>
            </div>

            <div>
              <span>Target Calories</span>
               <strong>
               {mealPlan.nutrition?.target_calories ?? "—"} kcal
               </strong>
            </div>

            <div>
              <span>Protein Requirement</span>
               <strong>
               {mealPlan.nutrition?.protein_requirement ?? "—"} g
               </strong>
            </div>

        </div>

          <div className="meal-cards">

            <div className="all-meal-plans">

  {mealPlan.plans?.map((plan) => (

    <div className="meal-plan-option" key={plan.plan_number}>

      <div className="plan-heading">
        <h2>Meal Plan {plan.plan_number}</h2>
        <p>Your personalized daily meal combination</p>
      </div>

      <div className="plan-nutrition">

        <div>
          <span>Total Calories</span>
          <strong>{plan.total_calories} kcal</strong>
        </div>

        <div>
          <span>Protein</span>
          <strong>{plan.total_protein} g</strong>
        </div>

        <div>
          <span>Carbohydrates</span>
          <strong>{plan.total_carbs} g</strong>
        </div>

        <div>
          <span>Fat</span>
          <strong>{plan.total_fat} g</strong>
        </div>

      </div>

      <div className="meal-cards">

        {["breakfast", "lunch", "snack", "dinner"].map((type) => {

          const meal = plan[type];

          if (!meal) return null;

          return (
            <div className="meal-card" key={type}>

              <span className="meal-type">
                {type.toUpperCase()}
              </span>

              <h3>{meal.name}</h3>

              <div className="meal-nutrition">
                <span>🔥 {meal.calories} kcal</span>
                <span>💪 {meal.protein} g protein</span>
              </div>

              <p>Carbs: {meal.carbs} g</p>
              <p>Fat: {meal.fat} g</p>

            </div>
          );

        })}

      </div>

    </div>

  ))}

</div>

          </div>

        </section>
      )}

    </div>
  );
}

export default MealPlan;