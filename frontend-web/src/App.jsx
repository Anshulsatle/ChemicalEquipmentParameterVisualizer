import React, { useState, useEffect } from 'react';
import FileUpload from './components/FileUpload';
import Dashboard from './components/Dashboard';
import api from './api';
import './index.css';
import { FaChartPie, FaHistory, FaFileAlt, FaCog, FaCloudUploadAlt, FaSignOutAlt, FaFlask } from 'react-icons/fa';

const Login = ({ onLogin }) => {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');

  const handleSubmit = (e) => {
    e.preventDefault();
    if (username && password) onLogin();
  };

  return (
    <div className="login-overlay">
      <div className="login-box">
        <div style={{ marginBottom: '2rem' }}>
          <FaFlask style={{ fontSize: '3rem', color: '#22c55e' }} />
          <h2>ChemViz</h2>
          <p style={{ opacity: 0.7, fontSize: '0.9rem' }}>Chemical Equipment Parameter Visualizer</p>
        </div>

        <form onSubmit={handleSubmit}>
          <div style={{ textAlign: 'left', marginBottom: '0.5rem', fontSize: '0.9rem', opacity: 0.8 }}>Username</div>
          <input
            type="text"
            placeholder="Enter Username"
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            className="login-input-field"
          />

          <div style={{ textAlign: 'left', marginBottom: '0.5rem', fontSize: '0.9rem', opacity: 0.8 }}>Password</div>
          <input
            type="password"
            placeholder="Enter Password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className="login-input-field"
          />

          <button type="submit" className="login-submit-btn">Log In</button>

          <div style={{ marginTop: '1rem', fontSize: '0.85rem', opacity: 0.6, cursor: 'pointer' }}>
            Forgot Password?
          </div>
        </form>
      </div>
    </div>
  );
};

function App() {
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [activeTab, setActiveTab] = useState('dashboard');
  const [currentDataset, setCurrentDataset] = useState(null);
  const [history, setHistory] = useState([]);

  // Initial empty state for dashboard before any upload
  const [emptyDashboard, setEmptyDashboard] = useState({
    total_count: 0, avg_pressure: 0, avg_temperature: 0, type_distribution: {}
  });

  const fetchHistory = async () => {
    try {
      const response = await api.get('upload/');
      setHistory(response.data);
    } catch (err) { console.error(err); }
  };

  useEffect(() => {
    if (isLoggedIn) fetchHistory();
  }, [isLoggedIn]);

  const handleUploadSuccess = (data) => {
    setCurrentDataset(data);
    fetchHistory();
    setActiveTab('dashboard');
  };

  // If logged out
  if (!isLoggedIn) return <Login onLogin={() => setIsLoggedIn(true)} />;

  return (
    <div className="app-container">
      {/* Sidebar */}
      <aside className="sidebar">
        <div className="logo-container">
          <FaFlask className="logo-icon" />
          <span className="logo-text">ChemViz</span>
        </div>

        <ul className="nav-menu">
          <li className={`nav-item ${activeTab === 'dashboard' ? 'active' : ''}`} onClick={() => setActiveTab('dashboard')}>
            <FaChartPie className="nav-icon" /> Dashboard
          </li>
          <li className={`nav-item ${activeTab === 'upload' ? 'active' : ''}`} onClick={() => setActiveTab('upload')}>
            <FaCloudUploadAlt className="nav-icon" /> Upload Data
          </li>
        </ul>

        <div className="logout-container">
          <li className="nav-item" onClick={() => setIsLoggedIn(false)}>
            <FaSignOutAlt className="nav-icon" /> Logout
          </li>
        </div>
      </aside>

      {/* Main Content */}
      <main className="main-content">
        {/* Top Header */}
        <header className="top-header">
          <input type="text" className="search-bar" placeholder="Search..." />

          <div className="user-profile">
            <span style={{ fontWeight: 600, fontSize: '0.9rem' }}>John Doe</span>
            <div className="user-avatar">JD</div>
          </div>
        </header>

        {/* Content Area */}
        <div className="content-scroll">
          {activeTab === 'upload' && (
            <div style={{ maxWidth: '600px', margin: '4rem auto' }}>
              <FileUpload onUploadSuccess={handleUploadSuccess} />
            </div>
          )}

          {activeTab === 'dashboard' && (
            <Dashboard
              data={currentDataset ? currentDataset.data : []}
              summary={currentDataset ? currentDataset.summary : emptyDashboard}
            />
          )}

          {/* Placeholder for other tabs */}
          {(activeTab === 'history' || activeTab === 'reports' || activeTab === 'settings') && (
            <div style={{ padding: '4rem', textAlign: 'center', color: '#94a3b8' }}>
              <h3>Feature coming soon</h3>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}

export default App;
