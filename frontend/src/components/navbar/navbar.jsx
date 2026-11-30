import React, { useContext } from 'react';
import { Link, useLocation } from 'react-router-dom';
import './navbar.css';
import logo from '../assets/logo.jpg';
import cart_icon from '../assets/cart_icon.png';
import { ShopContext } from '../../context/shopcontext.jsx';

const Navbar = () => {
  const location = useLocation();
  const { getTotalCartItems } = useContext(ShopContext);

  const handleLogout = () => {
    localStorage.removeItem('auth-token');
    window.location.replace('/');
  };

  const activePath = location.pathname;

  return (
    <div className="navbar">
      <Link to="/" className="navbar-logo" style={{ textDecoration: 'none' }}>
        <img src={logo} alt="Logo" />
        <p>Shobby</p>
      </Link>

      <ul className="navbar-links">
        <li>
          <Link to="/">Shop</Link>
          {activePath === '/' ? <hr /> : null}
        </li>
        <li>
          <Link to="/mens">Men</Link>
          {activePath === '/mens' ? <hr /> : null}
        </li>
        <li>
          <Link to="/womens">Women</Link>
          {activePath === '/womens' ? <hr /> : null}
        </li>
        <li>
          <Link to="/kids">Kids</Link>
          {activePath === '/kids' ? <hr /> : null}
        </li>
      </ul>

      <div className="navbar-login-cart">
        {localStorage.getItem('auth-token') ? (
          <button onClick={handleLogout}>Logout</button>
        ) : (
          <Link to="/login">
            <button>Login</button>
          </Link>
        )}

        <Link to="/cart">
          <img src={cart_icon} alt="Cart" />
        </Link>
        <div className="navbar-cart-count">{getTotalCartItems()}</div>
      </div>
    </div>
  );
};

export default Navbar;
