import { useState } from "react";
import Signup from "./signup.jsx";
import "./App.css";
import Dashboard from "./Dashboard.jsx";
import Login from "./Login.jsx";
import MealPlan from "./MealPlan.jsx";
import Kitchen from "./Kitchen.jsx";
import MyDetails from "./MyDetail.jsx";

function App() {

  const [page, setPage] = useState("home");
  const [username, setUsername] = useState("");
  const [email, setEmail] = useState("");
 

  if (page === "signup") {
    return (
      <Signup
        onBackToHome={() => setPage("home")}
        onLogin={() => setPage("login")}
      />
    );
  }

   const handleLoginSuccess = (username, email) => {
    setUsername(username);
    setEmail(email);
    setPage("dashboard");
  };

  const handleLogout = () => {
    setUsername("");
    setEmail("");
    setPage("home");
  };

  if (page === "login") {
    return (
      <Login
        onBackToHome={() => setPage("home")}
        onSignup={() => setPage("signup")}
        onLoginSuccess={handleLoginSuccess}
      />
    );
  }

  if (page === "mealplan") {
  return (
    <MealPlan
      onBack={() => setPage("dashboard")}
      onNavigate={setPage}
    />
  );
 }


 if (page === "kitchen") {
  return (
    <Kitchen
      onBack={() => setPage("dashboard")}
    />
  );
 }

 
 if (page === "details") {
  return (
    <MyDetails
      username={username}
      email={email}
      onBack={() => setPage("dashboard")}
      onLogout={handleLogout}
    />
  );
 }

  if (page === "dashboard") {
    return (
      <Dashboard
        username={username}
        email={email}
        onLogout={handleLogout}
        onNavigate={setPage}
      />
    );
  }

  return (
    <div className="landing-page">

      {/* Navigation */}
      <header className="navbar">

        <div className="logo">
          <span>🍴</span>
          NutriEase
        </div>

        <div className="nav-actions">

          
          <button
             className="login-btn"
             onClick={() => setPage("login")}
>
             Login
          </button>

          <button
            className="signup-btn"
            onClick={() => setPage("signup")}
          >
            Sign Up
          </button>

        </div>

      </header>


      {/* Hero */}
      <main className="hero-section">

        <div className="hero-content">

          <div className="tag">
            ✨ YOUR PERSONAL AI MEAL ASSISTANT
          </div>

          <h1>
            Eat better.
            <br />
            <span>Plan smarter.</span>
          </h1>

          <p className="hero-description">
            Get personalized meal recommendations based on
            your nutrition requirements, health goals,
            dietary preferences, and what's available in
            your kitchen.
          </p>

          <div className="hero-buttons">

            <button
              className="get-started"
              onClick={() => setPage("signup")}
            >
              Get Started
              <span>→</span>
            </button>

          </div>

          <div className="features">

            <div>
              <span>✓</span>
              Personalized meals
            </div>

            <div>
              <span>✓</span>
              Nutrition-based
            </div>

            <div>
              <span>✓</span>
              Kitchen friendly
            </div>

          </div>

        </div>


        {/* Food Visual */}
        <div className="food-section">

          <div className="food-glow"></div>

          <div className="food-card main-food-card">

            <div className="food-image">
              🥗
            </div>

            <div className="food-info">

              <span>
                Today's recommendation
              </span>

              <h3>
                Healthy Veggie Bowl
              </h3>

              <div className="nutrition">
                <span>🔥 420 kcal</span>
                <span>💪 24g protein</span>
              </div>

            </div>

          </div>

        </div>

      </main>


      <section className="bottom-section">
        <p>
          Your goals. Your preferences.
          <strong> Your meals.</strong>
        </p>
      </section>

    </div>
  );
}

export default App;