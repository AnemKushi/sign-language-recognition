import React from 'react';
import { useNavigate } from 'react-router-dom';
import { FaGoogle, FaGithub } from 'react-icons/fa'; // ✅ Added icons
import './App.css';

function Signup() {
  const navigate = useNavigate();

  return (
    <div className="auth-container">
      <div className="auth-box">
        {/* ✅ Close (X) button */}
        <button className="close-btn" onClick={() => navigate('/')}>×</button>

        <h2>Sign Up</h2>
        <input type="email" placeholder="Email" />
        <input type="password" placeholder="Password" />
        <input type="password" placeholder="Confirm Password" />
        <button className="login-btn">Sign Up</button>

        {/* ✅ Google & GitHub signup options */}
        <div className="social-login">
          <p>Or sign up with</p>
          <div className="social-icons">
            <button className="google-btn">
              <FaGoogle /> Google
            </button>
            <button className="github-btn">
              <FaGithub /> GitHub
            </button>
          </div>
        </div>

        <p>
          Already have an account?{' '}
          <span onClick={() => navigate('/login')}>Login</span>
        </p>
      </div>
    </div>
  );
}

export default Signup;
