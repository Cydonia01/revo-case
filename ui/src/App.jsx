import { useEffect, useMemo, useState } from "react";
import PropTypes from "prop-types";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

function Login({ onLogin }) {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  const submit = async (e) => {
    e.preventDefault();
    setError("");

    try {
      const res = await fetch(`${API_BASE_URL}/auth/login`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username, password }),
      });

      if (!res.ok) {
        throw new Error("Invalid credentials");
      }

      const data = await res.json();
      onLogin(data.access_token);
    } catch (err) {
      setError(err.message || "Login failed");
    }
  };

  return (
    <div className="page auth-page">
      <form className="card login-card" onSubmit={submit}>
        <h1>Login</h1>
        <p>Use the configured admin credentials.</p>
        <input
          value={username}
          onChange={(e) => setUsername(e.target.value)}
          placeholder="Username"
          required
        />
        <input
          type="password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          placeholder="Password"
          required
        />
        {error && <div className="error">{error}</div>}
        <button type="submit">Login</button>
      </form>
    </div>
  );
}

function CompanyCard({ item }) {
  return (
    <article className="card company-card">
      <h3>{item.company_name}</h3>
      <div className="meta">HQ: {item.hq_info}</div>
      <div className="meta">Website: {item.website}</div>

      <h4>Main Company Summary</h4>
      <ul>
        {item.main_summary.map((point) => (
          <li key={`${item.id}-main-${point}`}>{point}</li>
        ))}
      </ul>

      <h4>Competitors</h4>
      {item.competitors.map((competitor) => (
        <div key={`${item.id}-${competitor.name}`} className="competitor">
          <strong>{competitor.name}</strong>
          <ul>
            {competitor.summary.map((point) => (
              <li key={`${competitor.name}-${point}`}>{point}</li>
            ))}
          </ul>
        </div>
      ))}
    </article>
  );
}

function CreateModal({ onClose, onCreate, loading }) {
  const [companyName, setCompanyName] = useState("");
  const [hqInfo, setHqInfo] = useState("");
  const [website, setWebsite] = useState("");

  const submit = (e) => {
    e.preventDefault();
    onCreate({ company_name: companyName, hq_info: hqInfo, website });
  };

  return (
    <div className="modal-backdrop">
      <div className="modal">
        <h3>Create Company</h3>
        <form onSubmit={submit}>
          <input
            value={companyName}
            onChange={(e) => setCompanyName(e.target.value)}
            placeholder="Company name"
            required
          />
          <input
            value={hqInfo}
            onChange={(e) => setHqInfo(e.target.value)}
            placeholder="HQ information"
            required
          />
          <input
            value={website}
            onChange={(e) => setWebsite(e.target.value)}
            placeholder="Company website"
            required
          />
          <div className="modal-actions">
            <button type="button" className="secondary" onClick={onClose}>
              Cancel
            </button>
            <button type="submit" disabled={loading}>
              {loading ? "Creating..." : "Create"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}

function Home({ token, onLogout }) {
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [showModal, setShowModal] = useState(false);

  const headers = useMemo(
    () => ({
      Authorization: `Bearer ${token}`,
      "Content-Type": "application/json",
    }),
    [token],
  );

  const loadHistory = async () => {
    setError("");
    try {
      const res = await fetch(`${API_BASE_URL}/companies/history`, { headers });
      if (!res.ok) {
        throw new Error("Unable to load history");
      }
      const data = await res.json();
      setHistory(data);
    } catch (err) {
      setError(err.message || "Failed to load history");
    }
  };

  useEffect(() => {
    loadHistory();
  }, []);

  const createCompany = async (payload) => {
    setLoading(true);
    setError("");

    try {
      const res = await fetch(`${API_BASE_URL}/companies/create`, {
        method: "POST",
        headers,
        body: JSON.stringify(payload),
      });

      if (!res.ok) {
        const body = await res.json();
        throw new Error(body.detail || "Create failed");
      }

      setShowModal(false);
      await loadHistory();
    } catch (err) {
      setError(err.message || "Failed to create company");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="page home-page">
      <header className="top-bar">
        <h1>Company Generator</h1>
        <button className="secondary" onClick={onLogout}>
          Logout
        </button>
      </header>

      <button className="create-btn" onClick={() => setShowModal(true)}>
        Create
      </button>

      {error && <div className="error">{error}</div>}

      <section className="history">
        <h2>Company History</h2>
        {history.length === 0 ? (
          <p>No companies created yet.</p>
        ) : (
          <div className="history-list">
            {history.map((item) => (
              <CompanyCard key={item.id} item={item} />
            ))}
          </div>
        )}
      </section>

      {showModal && (
        <CreateModal
          onClose={() => setShowModal(false)}
          onCreate={createCompany}
          loading={loading}
        />
      )}
    </div>
  );
}

export default function App() {
  const [token, setToken] = useState(localStorage.getItem("token") || "");

  const handleLogin = (newToken) => {
    localStorage.setItem("token", newToken);
    setToken(newToken);
  };

  const handleLogout = () => {
    localStorage.removeItem("token");
    setToken("");
  };

  if (!token) {
    return <Login onLogin={handleLogin} />;
  }

  return <Home token={token} onLogout={handleLogout} />;
}

Login.propTypes = {
  onLogin: PropTypes.func.isRequired,
};

CompanyCard.propTypes = {
  item: PropTypes.shape({
    id: PropTypes.number.isRequired,
    company_name: PropTypes.string.isRequired,
    hq_info: PropTypes.string.isRequired,
    website: PropTypes.string.isRequired,
    main_summary: PropTypes.arrayOf(PropTypes.string).isRequired,
    competitors: PropTypes.arrayOf(
      PropTypes.shape({
        name: PropTypes.string.isRequired,
        summary: PropTypes.arrayOf(PropTypes.string).isRequired,
      }),
    ).isRequired,
  }).isRequired,
};

CreateModal.propTypes = {
  onClose: PropTypes.func.isRequired,
  onCreate: PropTypes.func.isRequired,
  loading: PropTypes.bool.isRequired,
};

Home.propTypes = {
  token: PropTypes.string.isRequired,
  onLogout: PropTypes.func.isRequired,
};
