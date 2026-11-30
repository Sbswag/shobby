import React, { useContext } from 'react';
import Item from '../item/item.jsx';
import data_product from '../assets/data.js';
import { ShopContext } from '../../context/shopcontext.jsx';
import './relatedproducts.css';

const RelatedProducts = ({ currentProduct }) => {
  const { all_products } = useContext(ShopContext);

  let related = data_product;
  if (currentProduct && Array.isArray(all_products) && all_products.length > 0) {
    const matches = all_products.filter(
      (p) => p.category === currentProduct.category && p.id !== currentProduct.id
    );
    if (matches.length > 0) {
      related = matches.slice(0, 4);
    }
  }

  return (
    <div className="relatedproducts">
      <h1>Related Products</h1>
      <hr />
      <div className="relatedproducts-items">
        {related.map((item, i) => (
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

export default RelatedProducts;
