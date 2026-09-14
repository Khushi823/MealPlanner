import "./Dashboard.css";

function Dashboard({ username, email, onLogout ,onNavigate}) {
  return (
    <div className="dashboard">

      {/* Sidebar */}
      <aside className="sidebar">

        <div className="dashboard-logo">
          🍴 NutriPlan
        </div>

        <nav className="sidebar-nav">

          <button className="nav-item active">
            🏠
            <span>Dashboard</span>
          </button>

         <button
           className="nav-item"
            onClick={() => {
            alert("My Details clicked");
            onNavigate("details");
          }}
        >
           👤
          <span>My Details</span>
         </button>

          <button
           className="nav-item"
           onClick={() => onNavigate("mealplan")}
          >
          🍽️
          <span>Meal Plan</span>
          </button>

          <button
            className="nav-item"
            onClick={() => onNavigate("kitchen")}
          >
            🥕
            <span>Kitchen Availability</span>
          </button>

        </nav>

        <button className="logout-btn" onClick={onLogout}>
          🚪
          <span>Logout</span>
        </button>

      </aside>


      {/* Main Content */}
      <main className="dashboard-main">

        <header className="dashboard-header">

          <div>
            <p className="dashboard-small-text">
              YOUR PERSONAL MEAL ASSISTANT
            </p>

            <h1>
              Welcome, {username}! 👋
            </h1>

            <p className="dashboard-subtitle">
              Let's make today's meals healthy and delicious.
            </p>
          </div>

          <div className="profile-circle">
            {username?.charAt(0).toUpperCase()}
          </div>

        </header>


        {/* Quick Actions */}
        <section className="quick-section">

          <h2>What would you like to do?</h2>

          <div className="dashboard-cards">

            <div className="dashboard-card">
              <div className="card-icon">🍽️</div>

              <h3>Get My Meal Plan</h3>

              <p>
                Get a personalized daily meal plan
                based on your nutritional requirements.
              </p>
              
              <button onClick={() => onNavigate("mealplan")}>
               Create Meal Plan →
              </button>
              
            </div>

            
            <div className="dashboard-card">
              <div className="card-icon">🥕</div>

              <h3>What's in My Kitchen?</h3>

              <p>
                Tell us what ingredients you have
                and discover meals you can make.
              </p>

              <button onClick={() => onNavigate("kitchen")}>
                Find Meals →
              </button>
            </div>


            <div className="dashboard-card">
              <div className="card-icon">👤</div>

              <h3>My Details</h3>

              <p>
                View your account information and
                manage your NutriPlan account.
              </p>

              <button onClick={() => onNavigate("details")}>
               View Details →
              </button>
              
            </div>

          </div>

        </section>


        {/* Today's Recommendation */}
        <section className="recommendation-section">

          <div className="recommendation-header">
            <div>
              <p>AI RECOMMENDATION</p>
              <h2>Start planning your meals</h2>
            </div>
          </div>

          <div className="recommendation-box">

            <div className="recommendation-food">
              🥗
            </div>

            <div>
              <h3>Your personalized meals are waiting!</h3>

              <p>
                Enter your nutritional details to let
                NutriPlan create a meal plan designed
                around your goals.
              </p>

              <button>
                Get Started →
              </button>
            </div>

          </div>

        </section>

      </main>

    </div>
  );
}

export default Dashboard;