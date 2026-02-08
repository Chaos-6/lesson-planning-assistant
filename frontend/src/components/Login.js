import React, { useState } from 'react';
import { login } from '../utils/api';
import './Login.css';

function Login({ onLoginSuccess }) {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      const data = await login(username, password);
      
      // Save token to localStorage
      localStorage.setItem('token', data.token);
      
      // Call parent function with user data
      onLoginSuccess(data.user);
    } catch (err) {
      setError(err.response?.data?.detail || 'Login failed. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const demoAccounts = [
    { username: 'teacher1', name: 'Sarah Johnson', grade: '4', subject: 'Math' },
    { username: 'teacher2', name: 'Michael Chen', grade: '6', subject: 'ELA' },
    { username: 'teacher3', name: 'Dr. Emily Rodriguez', grade: '9', subject: 'Science' },
  ];

  const fillDemo = (account) => {
    setUsername(account.username);
    setPassword(`password${account.username.slice(-1)}`);
  };

  return (
    <div className="login-container">
      <div className="login-card">
        <h2>Login to Your Account</h2>
        
        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label htmlFor="username">Username</label>
            <input
              id="username"
              type="text"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              placeholder="Enter username"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="password">Password</label>
            <input
              id="password"
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Enter password"
              required
            />
          </div>

          {error && <div className="error-message">{error}</div>}

          <button type="submit" className="login-btn" disabled={loading}>
            {loading ? 'Logging in...' : 'Login'}
          </button>
        </form>

        <div className="demo-accounts">
          <h3>Demo Accounts:</h3>
          <div className="demo-list">
            {demoAccounts.map((account) => (
              <button
                key={account.username}
                type="button"
                className="demo-btn"
                onClick={() => fillDemo(account)}
              >
                <strong>{account.name}</strong>
                <span>Grade {account.grade} {account.subject}</span>
              </button>
            ))}
          </div>
          <p className="demo-note">
            Click any demo account to auto-fill credentials
          </p>
        </div>
      </div>
    </div>
  );
}

export default Login;