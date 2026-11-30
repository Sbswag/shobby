import React, { useContext, useState } from 'react';
import './productdisplay.css';
import star_icon from '../assets/star_icon.png';
import star_dull_icon from '../assets/star_dull_icon.png';
import { ShopContext } from '../../context/shopcontext.jsx';

const SIZES = ['S', 'M', 'L', 'XL', 'XXL'];

const ProductDisplay = (props) => {
  const { product } = props;
  const { addToCart } = useContext(ShopContext);
  const [selectedSize, setSelectedSize] = useState('M');
  const [addedFeedback, setAddedFeedback] = useState(false);

  if (!product) {
    return <div style={{ padding: '60px', textAlign: 'center' }}>Loading product details...</div>;
  }

  const handleAdd = () => {
    addToCart(product.id);
    setAddedFeedback(true);
    setTimeout(() => setAddedFeedback(false), 1500);
  };

  return (
    <div className="productdisplay">
      <div className="productdisplay-left">
        <div className="productdisplay-img-list">
          <img src={product.image} alt="" />
          <img src={product.image} alt="" />
          <img src={product.image} alt="" />
          <img src={product.image} alt="" />
        </div>
        <div className="productdisplay-img">
          <img className="productdisplay-main-img" src={product.image} alt={product.name} />
        </div>
      </div>

      <div className="productdisplay-right">
        <h1>{product.name}</h1>
        <div className="productdisplay-right-star">
          <img src={star_icon} alt="" />
          <img src={star_icon} alt="" />
          <img src={star_icon} alt="" />
          <img src={star_icon} alt="" />
          <img src={star_dull_icon} alt="" />
          <p>(122)</p>
        </div>

        <div className="productdisplay-right-prices">
          {product.old_price && (
            <div className="productdisplay-right-price-old">${product.old_price}</div>
          )}
          <div className="productdisplay-right-price-new">${product.new_price}</div>
        </div>

        <div className="productdisplay-right-description">
          A lightweight, usually knitted, pullover shirt, close-fitting and with a round neckline and short sleeves, worn as an undershirt or outer garment.
        </div>

        <div className="productdisplay-right-size">
          <h1>Select Size</h1>
          <div className="productdisplay-right-size-options">
            {SIZES.map((sz) => (
              <div
                key={sz}
                onClick={() => setSelectedSize(sz)}
                style={
                  selectedSize === sz
                    ? { backgroundColor: '#0077cc', color: '#fff', borderColor: '#0077cc' }
                    : undefined
                }
              >
                {sz}
              </div>
            ))}
          </div>
        </div>

        <button onClick={handleAdd}>
          {addedFeedback ? `ADDED (${selectedSize}) ✓` : 'ADD TO CART'}
        </button>

        <p className="productdisplay-right-category">
          <span>Category:</span> {product.category || 'Apparel'}
        </p>
        <p className="productdisplay-right-category">
          <span>Tags:</span> Modern, Latest
        </p>
      </div>
    </div>
  );
};

export default ProductDisplay;
