import React, { useState } from 'react';
import './newslatters.css';
import { API_BASE_URL } from '../../api/config.js';

const Newsletters = () => {
  const [email, setEmail] = useState('');
  const [status, setStatus] = useState('');

  const handleSubscribe = async () => {
    if (!email.trim()) {
      setStatus('Please enter your email address.');
      return;
    }
    try {
      const res = await fetch(`${API_BASE_URL}/newsletter`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email }),
      });
      const data = await res.json();
      setStatus(data.message || 'Subscribed!');
      if (data.success) setEmail('');
    } catch {
      setStatus('Unable to reach server right now. Please try again.');
    }
  };

  return (
    <div className="newsletters">
      <p className="animated-text">Welcome!</p>
      <h1>Get Exclusive Offers on Your Email</h1>
      <p>Subscribe to our newsletter and stay updated</p>

      <div>
        <input
          type="email"
          placeholder="Your email ID"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
        />
        <button type="button" onClick={handleSubscribe}>Subscribe</button>
      </div>
      {status && <p style={{ marginTop: '12px', fontWeight: 600 }}>{status}</p>}
    </div>
  );
};

export default Newsletters;
