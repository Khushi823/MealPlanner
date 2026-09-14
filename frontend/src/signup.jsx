import { useState } from "react";
import "./Signup.css";

function Signup({ onBackToHome, onLogin }) {
  const [username, setUsername] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");

  const handleSubmit = (e) => {
    e.preventDefault();

    if (!username || !email || !password || !confirmPassword) {
      alert("Please fill in all fields.");
      return;
    }

    if (password !== confirmPassword) {
      alert("Passwords do not match.");
      return;
    }

    if (password.length < 6) {
      alert("Password must contain at least 6 characters.");
      return;
    }

    alert("Sign Up form is valid!");
  };

  return (
    <div className="signup-page">

      <div className="signup-left">
        <button className="back-home" onClick={onBackToHome}>
          ← Back to Home
        </button>

        <div className="signup-brand">
          🍴 NutriPlan
        </div>

        <div className="signup-message">
          <p>START YOUR JOURNEY</p>

          <h1>
            Eat better.
            <br />
            Feel better.
          </h1>

          <span>
            Create your account and start planning
            meals made for you.
          </span>
        </div>
      </div>


      <div className="signup-right">

        <div className="signup-box">

          <h2>Create your account</h2>

          <p className="signup-subtitle">
            Join NutriPlan and make meal planning easier.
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
              <label>Email</label>

              <input
                type="email"
                placeholder="Enter your email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
              />
            </div>


            <div className="form-group">
              <label>Password</label>

              <input
                type="password"
                placeholder="Create a password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
              />
            </div>


            <div className="form-group">
              <label>Confirm Password</label>

              <input
                type="password"
                placeholder="Confirm your password"
                value={confirmPassword}
                onChange={(e) => setConfirmPassword(e.target.value)}
              />
            </div>


            <button type="submit" className="create-account-btn">
              Create Account →
            </button>

          </form>


          <p className="login-text">
            Already have an account?{" "}
            <button onClick={onLogin}>
              Login
            </button>
          </p>

        </div>

      </div>

    </div>
  );
}

export default Signup;