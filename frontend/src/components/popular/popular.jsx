import React, { useState, useEffect } from 'react';
import './popular.css';
import data_product_fallback from '../assets/data.js';
import Item from '../item/item.jsx';
import { API_BASE_URL } from '../../api/config.js';

const Popular = () => {
  const [popularProducts, setPopularProducts] = useState(data_product_fallback);

  useEffect(() => {
    fetch(`${API_BASE_URL}/popularinwomen`)
      .then((response) => response.json())
      .then((data) => {
        if (Array.isArray(data) && data.length > 0) {
          setPopularProducts(data);
        }
      })
      .catch((err) => {
        console.warn('Backend popularinwomen not reachable, using local fallback.', err.message);
      });
  }, []);

  return (
    <div className="popular">
      <h1>POPULAR IN WOMEN</h1>
      <hr />
      <div className="popular-item">
        {popularProducts.map((item, i) => (
          <Item
            key={item.id || i}
            id={item.id}
            image={item.image}
            name={item.name}
            new_price={item.new_price}
            old_price={item.old_price}
          />
        ))}
      </div>
    </div>
  );
};

export default Popular;
