import React, { useContext, useMemo, useState } from 'react';
import './CSS/shopcategory.css';
import { ShopContext } from '../context/shopcontext.jsx';
import Item from '../components/item/item.jsx';

const ShopCategory = (props) => {
  const { all_products } = useContext(ShopContext);
  const [sortBy, setSortBy] = useState('default');
  const [visibleCount, setVisibleCount] = useState(12);

  const filteredProducts = useMemo(() => {
    const target = props.category.toLowerCase();
    const list = all_products.filter((item) => {
      if (!item.category) return false;
      const cat = item.category.toLowerCase();
      return cat === target || cat.startsWith(target.slice(0, 3));
    });

    if (sortBy === 'price-asc') {
      return [...list].sort((a, b) => Number(a.new_price) - Number(b.new_price));
    }
    if (sortBy === 'price-desc') {
      return [...list].sort((a, b) => Number(b.new_price) - Number(a.new_price));
    }
    return list;
  }, [all_products, props.category, sortBy]);

  const displayed = filteredProducts.slice(0, visibleCount);

  return (
    <div className="shop-category">
      <img className="shopcategory-banner" src={props.banner} alt="Category Banner" />
      <div className="shopcategory-indexSort">
        <p>
          <span>Showing {displayed.length}</span> out of {filteredProducts.length} products
        </p>
        <select
          className="shopcategory-sort"
          value={sortBy}
          onChange={(e) => setSortBy(e.target.value)}
          aria-label="Sort products"
        >
          <option value="default">Sort by: Featured</option>
          <option value="price-asc">Price: Low to High</option>
          <option value="price-desc">Price: High to Low</option>
        </select>
      </div>
      <div className="shopcategory-products">
        {displayed.map((item, i) => (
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
      {filteredProducts.length > visibleCount && (
        <button
          type="button"
          className="shopcategory-loadmore"
          onClick={() => setVisibleCount((prev) => prev + 12)}
        >
          Explore More
        </button>
      )}
    </div>
  );
};

export default ShopCategory;
