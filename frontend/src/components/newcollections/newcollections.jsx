import React, { useState, useEffect } from 'react';
import './newcollections.css';
import new_collections_fallback from '../assets/new_collections.js';
import Item from '../item/item.jsx';
import { API_BASE_URL } from '../../api/config.js';

const NewCollections = () => {
  const [new_collection, setNew_collection] = useState(new_collections_fallback);

  useEffect(() => {
    fetch(`${API_BASE_URL}/newcollections`)
      .then((response) => response.json())
      .then((data) => {
        if (Array.isArray(data) && data.length > 0) {
          setNew_collection(data);
        }
      })
      .catch((err) => {
        console.warn('Backend newcollections not reachable, using local fallback.', err.message);
      });
  }, []);

  return (
    <div className="new-collections" id="new-collections">
      <h1>NEW COLLECTIONS</h1>
      <hr />
      <div className="collections">
        {new_collection.map((item, i) => (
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

export default NewCollections;
