import { useState } from "react";
import "./Login.css";
import API_BASE_URL from "./api";

function Login({ onBackToHome, onSignup, onLoginSuccess }) {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (!username || !password) {
      alert("Please enter username and password.");
      return;
    }

    try {
      const response = await fetch(`${API_BASE_URL}/login`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          username: username,
          password: password
        })
      });

      const result = await response.json();

      if (response.ok && result.message === "Login successful") {
        onLoginSuccess(result.username, result.email);
      } else {
        alert(result.message);
      }

    } catch (error) {
      console.error(error);
      alert("Could not connect to the server.");
    }
  };

  return (
    <div className="login-page">

      <div className="login-left">

        <button className="back-home" onClick={onBackToHome}>
          ← Back to Home
        </button>

        <div className="login-brand">
          🍴 NutriEase
        </div>

        <div className="login-message">
          <p>WELCOME BACK</p>

          <h1>
            Your meals.
            <br />
            Your goals.
          </h1>

          <span>
            Continue your journey towards
            healthier and smarter eating.
          </span>
        </div>

      </div>


      <div className="login-right">

        <div className="login-box">

          <h2>Welcome back</h2>

          <p className="login-subtitle">
            Login to continue to your NutriEase account.
          </p>

          <form onSubmit={handleSubmit}>

            <div className="form-group">
              <label>Username</label>

              <input
                type="text"
                placeholder="Enter your username"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
              />
            </div>


            <div className="form-group">
              <label>Password</label>

              <input
                type="password"
                placeholder="Enter your password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
              />
            </div>


            <button
              type="submit"
              className="login-submit-btn"
            >
              Login →
            </button>

          </form>


          <p className="signup-text">
            Don't have an account?{" "}

            <button onClick={onSignup}>
              Sign Up
            </button>
          </p>

        </div>

      </div>

    </div>
  );
}

export default Login;