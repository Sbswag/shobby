import React from 'react';
import './breadcrums.css';
import arrow_icon from '../assets/arrow.png';

const Breadcrums = (props) => {
  const { product } = props;
  if (!product) {
    return <div className="breadcrum">Home <img src={arrow_icon} alt="arrow" /> Shop</div>;
  }

  return (
    <div className="breadcrum">
      Home <img src={arrow_icon} alt="arrow" /> Shop <img src={arrow_icon} alt="arrow" /> {product.category} <img src={arrow_icon} alt="arrow" /> {product.name}
    </div>
  );
};

export default Breadcrums;
