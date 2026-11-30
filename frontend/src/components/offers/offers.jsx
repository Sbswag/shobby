import React from 'react';
import { Link } from 'react-router-dom';
import './offers.css';
import exclusiveImg from '../assets/exclusive_image.png';

const Offers = () => {
  return (
    <div className="offers">
      <div className="offers-left">
        <h1>Exclusive</h1>
        <h1>Offers for <span style={{ color: '#c44d4d' }}>$Y0U</span></h1>
        <p>Only on Best Seller Products</p>
        <Link to="/womens">
          <button>Check Now</button>
        </Link>
      </div>
      <div className="offers-right">
        <img src={exclusiveImg} alt="Exclusive Offer" />
      </div>
    </div>
  );
};

export default Offers;
