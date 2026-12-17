import React from 'react';
import { useNavigate } from 'react-router-dom';
import { FaGoogle, FaGithub } from 'react-icons/fa';
import './App.css';

function Login() {
  const navigate = useNavigate();

  return (
    <div className="auth-container">
      <div className="auth-box">
        {/* ❌ Close (X) button */}
        <button className="close-btn" onClick={() => navigate('/')}>×</button>

        <h2>Login</h2>

        <input type="email" placeholder="Email" />
        <input type="password" placeholder="Password" />

        <a href="#" className="forgot-password">Forgot Password?</a>

        <button className="login-btn">Login</button>

        {/* ✅ Match the old CSS classes */}
        <p className="social-text">Or login with</p>
        <div className="social-buttons">
          <button className="social google">
            <FaGoogle /> Google
          </button>
          <button className="social github">
            <FaGithub /> GitHub
          </button>
        </div>

        <p>
          Don’t have an account?{' '}
          <span onClick={() => navigate('/signup')}>Sign Up</span>
        </p>
      </div>
    </div>
  );
}

export default Login;
