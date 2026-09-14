import "./MyDetails.css";

function MyDetails({ username, email, onBack, onLogout }) {
  return (
    <div className="details-page">

      <div className="details-top">
        <button onClick={onBack}>
          ← Back to Dashboard
        </button>

        <h1>My Details</h1>
        <p>Manage your account information.</p>
      </div>

      <div className="details-card">

        <div className="details-row">
          <span>Username</span>
          <strong>{username}</strong>
        </div>

        <div className="details-row">
          <span>Email</span>
          <strong>{email}</strong>
        </div>

        <div className="details-row">
          <span>Password</span>
          <strong>••••••••</strong>
        </div>

        <button
          className="details-logout-btn"
          onClick={onLogout}
        >
          Logout
        </button>

      </div>

    </div>
  );
}

export default MyDetails;