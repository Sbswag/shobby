import React, { useEffect, useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import './Sidebar.css';
import { API_BASE_URL } from '../../api/config';

const Sidebar = () => {
  const location = useLocation();
  const [apiInfo, setApiInfo] = useState({ connected: false, label: 'API Disconnected' });

  useEffect(() => {
    fetch(`${API_BASE_URL}/`)
      .then((res) => res.json())
      .then((data) => {
        if (data && data.status === 'ok') {
          const authDb = data.auth_database || 'postgres';
          const storeDb = data.data_database || 'mongodb';
          setApiInfo({ connected: true, label: `FastAPI (${authDb} + ${storeDb})` });
        }
      })
      .catch(() => {
        setApiInfo({ connected: false, label: 'API Disconnected' });
      });
  }, []);

  const isListActive = location.pathname === '/listproduct' || location.pathname === '/';
  const isAddActive = location.pathname === '/addproduct';

  return (
    <aside className="admin-sidebar">
      <div className="sidebar-section">
        <span className="sidebar-heading">MANAGEMENT</span>
        <nav className="sidebar-nav">
          <Link
            to="/listproduct"
            className={`sidebar-nav-item ${isListActive ? 'active' : ''}`}
          >
            <div className="nav-item-icon">
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <rect x="3" y="3" width="7" height="7"></rect>
                <rect x="14" y="3" width="7" height="7"></rect>
                <rect x="14" y="14" width="7" height="7"></rect>
                <rect x="3" y="14" width="7" height="7"></rect>
              </svg>
            </div>
            <div className="nav-item-content">
              <span className="nav-item-title">Product Inventory</span>
              <span className="nav-item-desc">View & manage all items</span>
            </div>
            {isListActive && <div className="active-pill"></div>}
          </Link>

          <Link
            to="/addproduct"
            className={`sidebar-nav-item ${isAddActive ? 'active' : ''}`}
          >
            <div className="nav-item-icon">
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <circle cx="12" cy="12" r="10"></circle>
                <line x1="12" y1="8" x2="12" y2="16"></line>
                <line x1="8" y1="12" x2="16" y2="12"></line>
              </svg>
            </div>
            <div className="nav-item-content">
              <span className="nav-item-title">Add New Product</span>
              <span className="nav-item-desc">Create item & upload</span>
            </div>
            {isAddActive && <div className="active-pill"></div>}
          </Link>
        </nav>
      </div>

      <div className="sidebar-bottom-card">
        <div className="status-badge">
          <span className="status-indicator" style={!apiInfo.connected ? { background: '#ef4444' } : undefined}></span>
          <span>{apiInfo.label}</span>
        </div>
        <p className="server-info">Backend: {API_BASE_URL}</p>
      </div>
    </aside>
  );
};

export default Sidebar;
