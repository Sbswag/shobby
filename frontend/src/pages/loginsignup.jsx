import React, { useState } from 'react';
import './CSS/loginsignup.css';
import { API_BASE_URL } from '../api/config.js';

const LoginSignup = () => {
  const [state, setState] = useState('Login');
  const [formData, setFormData] = useState({
    username: '',
    password: '',
    email: '',
  });
  const [loading, setLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState('');

  const changeHandler = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

  const login = async () => {
    setErrorMsg('');
    setLoading(true);
    try {
      const res = await fetch(`${API_BASE_URL}/login`, {
        method: 'POST',
        headers: {
          Accept: 'application/json',
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(formData),
      });
      const data = await res.json();

      if (data.success) {
        localStorage.setItem('auth-token', data.token);
        window.location.replace('/');
      } else {
        setErrorMsg(data.errors || 'Login failed. Please check your credentials.');
      }
    } catch (err) {
      console.error(err);
      setErrorMsg('Failed to connect to FastAPI backend server.');
    } finally {
      setLoading(false);
    }
  };

  const signup = async () => {
    setErrorMsg('');
    setLoading(true);
    try {
      const res = await fetch(`${API_BASE_URL}/signup`, {
        method: 'POST',
        headers: {
          Accept: 'application/json',
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(formData),
      });
      const data = await res.json();

      if (data.success) {
        localStorage.setItem('auth-token', data.token);
        window.location.replace('/');
      } else {
        setErrorMsg(data.errors || 'Registration failed. Please try again.');
      }
    } catch (err) {
      console.error(err);
      setErrorMsg('Failed to connect to FastAPI backend server.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="longinsignup">
      <div className="loginsignup-container">
        <h1>{state}</h1>

        {errorMsg && (
          <div style={{ color: '#dc3545', fontSize: '14px', marginBottom: '15px' }}>
            {errorMsg}
          </div>
        )}

        <div className="loginsignup-fields">
          {state === 'Sign Up' ? (
            <input
              name="username"
              value={formData.username}
              onChange={changeHandler}
              type="text"
              placeholder="Your Name"
            />
          ) : null}
          <input
            name="email"
            value={formData.email}
            onChange={changeHandler}
            type="email"
            placeholder="Email Address"
          />
          <input
            name="password"
            value={formData.password}
            onChange={changeHandler}
            type="password"
            placeholder="Password"
          />
        </div>

        <button
          onClick={() => {
            state === 'Login' ? login() : signup();
          }}
          disabled={loading}
        >
          {loading ? 'Processing...' : 'Continue'}
        </button>

        {state === 'Sign Up' ? (
          <p className="loginsignup-login">
            Already have an account?{' '}
            <span onClick={() => { setState('Login'); setErrorMsg(''); }}>
              Login here
            </span>
          </p>
        ) : (
          <p className="loginsignup-login">
            Create an account?{' '}
            <span onClick={() => { setState('Sign Up'); setErrorMsg(''); }}>
              Click here
            </span>
          </p>
        )}

        <div className="loginsign-agree">
          <input type="checkbox" defaultChecked />
          <p>By continuing, I agree to the terms of use & privacy policy.</p>
        </div>
      </div>
    </div>
  );
};

export default LoginSignup;
