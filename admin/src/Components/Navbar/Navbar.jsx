import React from 'react';
import './Navbar.css';
import logoImg from '../../assets/logo.png';
import { STOREFRONT_URL } from '../../api/config';

const Navbar = () => {
  return (
    <header className="admin-navbar">
      <div className="nav-left">
        <div className="nav-brand-container">
          <img src={logoImg} alt="Shobby Logo" className="nav-brand-logo" />
          <div className="nav-brand-text">
            <h1>SHOBBY</h1>
            <span className="brand-badge">ADMIN PRO</span>
          </div>
        </div>
      </div>

      <div className="nav-right">
        <a
          href={STOREFRONT_URL}
          target="_blank"
          rel="noopener noreferrer"
          className="nav-live-store-btn"
        >
          <span className="live-dot"></span>
          <span>View Live Store</span>
          <span className="external-arrow">↗</span>
        </a>

        <div className="nav-divider"></div>

        <div className="nav-profile-card">
          <div className="avatar-wrapper">
            <div className="avatar-initials">AD</div>
            <span className="online-indicator"></span>
          </div>
          <div className="profile-info">
            <span className="profile-name">Admin Manager</span>
            <span className="profile-role">Super Admin</span>
          </div>
        </div>
      </div>
    </header>
  );
};

export default Navbar;
