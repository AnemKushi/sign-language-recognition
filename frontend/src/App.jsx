import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { FaGoogle, FaGithub } from "react-icons/fa";
import "./App.css";

const App = () => {
  const [showLogin, setShowLogin] = useState(false);
  const [showSignup, setShowSignup] = useState(false);
  const navigate = useNavigate();

  const handleStartCommunication = () => {
    navigate("/communication");
  };

  return (
    <div className="app">
      {/* Navbar */}
      <nav className="navbar">
        <div className="nav-left">
          <img src="/images/logo.jpeg" alt="Logo" className="nav-logo" />
          <h1 className="nav-title">Sign Language Recognition System</h1>
        </div>
        <div className="nav-buttons">
          <button className="nav-btn" onClick={() => setShowLogin(true)}>
            Login
          </button>
          <button
            className="nav-btn signup"
            onClick={() => setShowSignup(true)}
          >
            Sign Up
          </button>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="hero">
        <div className="hero-text">
          <p>
            <i>
              “Turn your hand gestures into words! Real-time sign language
              recognition with text and speech output.”
            </i>
          </p>
        </div>
        <div className="hero-image">
          <img src="/images/sign-language.jpeg" alt="Sign Language" />
        </div>
      </section>

      {/* Features Section */}
      <section className="features">
        <h2>Key Features</h2>
        <div className="feature-list">
          <div className="feature-item">
            <img
              src="/images/gesture-recognition.png"
              alt="Gesture Detection"
            />
            <h3>Gesture Detection</h3>
          </div>
          <div className="feature-item">
            <img
              src="/images/text-speech-translation.png"
              alt="Text Translation"
            />
            <h3>Text & Speech Translation</h3>
          </div>
          <div className="feature-item">
            <img src="/images/audio-output.png" alt="Audio Output" />
            <h3>Audio Output</h3>
          </div>
        </div>
      </section>

      {/* Start Communication Button */}
      <section className="start-section">
        <button className="start-btn" onClick={handleStartCommunication}>
          Start Communication
        </button>
      </section>

      {/* Footer */}
      <footer className="footer">
        <h4>Contact Us</h4>
        <p>Email: support@signlangproject.com</p>
        <p>Phone: +91 98765 43210</p>
        <p>Address: Hyderabad, India</p>
      </footer>

      {/* ---------------------- LOGIN MODAL ---------------------- */}
      {showLogin && (
        <div className="modal-overlay" onClick={() => setShowLogin(false)}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <button
              className="close-btn"
              onClick={() => setShowLogin(false)}
            >
              ×
            </button>
            <h2>Login</h2>
            <input type="email" placeholder="Enter your email" />
            <input type="password" placeholder="Enter your password" />
            <a href="#" className="forgot-password">
              Forgot Password?
            </a>
            <button className="modal-btn">Login</button>

            {/* Social Buttons */}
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
              Don’t have an account?{" "}
              <span
                onClick={() => {
                  setShowSignup(true);
                  setShowLogin(false);
                }}
              >
                Sign Up
              </span>
            </p>
          </div>
        </div>
      )}

      {/* ---------------------- SIGNUP MODAL ---------------------- */}
      {showSignup && (
        <div className="modal-overlay" onClick={() => setShowSignup(false)}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <button
              className="close-btn"
              onClick={() => setShowSignup(false)}
            >
              ×
            </button>
            <h2>Sign Up</h2>
            <input type="text" placeholder="Enter your name" />
            <input type="email" placeholder="Enter your email" />
            <input type="password" placeholder="Create password" />
            <button className="modal-btn">Sign Up</button>

            {/* Social Buttons */}
            <p className="social-text">Or sign up with</p>
            <div className="social-buttons">
              <button className="social google">
                <FaGoogle /> Google
              </button>
              <button className="social github">
                <FaGithub /> GitHub
              </button>
            </div>

            <p>
              Already have an account?{" "}
              <span
                onClick={() => {
                  setShowLogin(true);
                  setShowSignup(false);
                }}
              >
                Login
              </span>
            </p>
          </div>
        </div>
      )}
    </div>
  );
};

export default App;
