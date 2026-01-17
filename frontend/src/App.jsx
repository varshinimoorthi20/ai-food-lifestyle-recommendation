import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { BrowserRouter as Router, Routes, Route, Navigate, Link } from 'react-router-dom';
import ProfileForm from './components/ProfileForm';
import Recommendations from './components/Recommendations';
import Login from './components/Login';
import Register from './components/Register';
import History from './components/History';
import './App.css';

const API_BASE_URL = 'http://localhost:8000';

// Protected Dashboard Layout
const Dashboard = ({ auth, onLogout }) => {
  const [recommendations, setRecommendations] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [lastProfile, setLastProfile] = useState(null);

  const handleProfileSubmit = async (profileData) => {
    setLoading(true);
    setError(null);
    try {
      // Pass token in headers
      const response = await axios.post(
        `${API_BASE_URL}/recommend`,
        profileData,
        { headers: { Authorization: auth.token } }
      );
      setRecommendations(response.data);
      setLastProfile(profileData);
    } catch (err) {
      console.error("Error fetching recommendations:", err);
      if (err.response && err.response.status === 401) {
        setError("Session expired. Please login again.");
        onLogout();
      } else {
        setError("Failed to generate recommendations. Please check backend.");
      }
    } finally {
      setLoading(false);
    }
  };

  const handleReset = async () => {
    try {
      if (auth && auth.token) {
        await axios.post(`${API_BASE_URL}/reset-plan`, {}, {
          headers: { Authorization: auth.token }
        });
      }
    } catch (e) {
      console.error("Reset backend failed", e);
    }
    setRecommendations(null);
    setError(null);
    setLastProfile(null);
  };

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem', borderBottom: '1px solid #eee', paddingBottom: '1rem' }}>
        <div>
          <span style={{ marginRight: '20px' }}>User: <strong>{auth.name}</strong></span>
          <Link to="/history" style={{ textDecoration: 'none', color: '#2196f3', fontWeight: 'bold' }}>📜 View History</Link>
          <span style={{ margin: '0 10px' }}>|</span>
          <Link to="/dashboard" style={{ textDecoration: 'none', color: '#4caf50', fontWeight: 'bold' }}>🏠 New Plan</Link>
        </div>
        <button onClick={onLogout} style={{ padding: '8px 15px', background: '#d32f2f', color: 'white', border: 'none', borderRadius: '5px', cursor: 'pointer' }}>
          Logout
        </button>
      </div>

      {error && <div className="error-message">{error}</div>}

      {!recommendations ? (
        <ProfileForm onSubmit={handleProfileSubmit} isLoading={loading} />
      ) : (
        <Recommendations
          data={recommendations}
          onReset={handleReset}
          auth={auth}
          profile={lastProfile}
        />
      )}
    </div>
  );
};

function App() {
  const [auth, setAuth] = useState(null);

  useEffect(() => {
    const token = localStorage.getItem('auth_token');
    const name = localStorage.getItem('auth_name');
    if (token && name) {
      setAuth({ token, name });
    }
  }, []);

  const handleLogout = () => {
    setAuth(null);
    localStorage.removeItem('auth_token');
    localStorage.removeItem('auth_name');
  };

  return (
    <Router>
      <div className="app-container">
        <header className="app-header">
          <h1>🥑 AI Lifestyle & Food Assistant</h1>
          <p>Personalized Recommendations V3</p>
        </header>

        <main className="app-content">
          <Routes>
            <Route path="/" element={!auth ? <Login setAuth={setAuth} /> : <Navigate to="/dashboard" />} />
            <Route path="/register" element={!auth ? <Register /> : <Navigate to="/dashboard" />} />
            <Route path="/dashboard" element={
              auth ? <Dashboard auth={auth} onLogout={handleLogout} /> : <Navigate to="/" />
            } />
            <Route path="/history" element={
              auth ? (
                <div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
                    <Link to="/dashboard" style={{ textDecoration: 'none', color: '#4caf50', fontWeight: 'bold' }}>← Back to Dashboard</Link>
                    <button onClick={handleLogout} style={{ padding: '5px 10px', background: '#d32f2f', color: 'white', border: 'none', borderRadius: '5px', cursor: 'pointer' }}>Logout</button>
                  </div>
                  <History auth={auth} />
                </div>
              ) : <Navigate to="/" />
            } />
          </Routes>
        </main>

        <footer className="app-footer">
          <p>&copy; 2026 AI Food Assistant | Authenticated & Personalized</p>
        </footer>
      </div>
    </Router>
  );
}

export default App;
