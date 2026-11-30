import React, { createContext, useState, useEffect } from 'react';
import all_product_fallback from '../components/assets/all_product.js';
import { API_BASE_URL } from '../api/config.js';

export const ShopContext = createContext(null);

const getDefaultCart = () => {
  const cart = {};
  for (let i = 0; i <= 300; i++) {
    cart[i] = 0;
  }
  return cart;
};

const ShopContextProvider = ({ children }) => {
  const [all_products, setAllProducts] = useState(all_product_fallback);
  const [cartItems, setCartItems] = useState(getDefaultCart());

  useEffect(() => {
    fetch(`${API_BASE_URL}/allproducts`)
      .then((response) => response.json())
      .then((data) => {
        if (Array.isArray(data) && data.length > 0) {
          setAllProducts(data);
        }
      })
      .catch((err) => {
        console.warn('Backend allproducts not reachable, using local catalog fallback.', err.message);
      });

    const token = localStorage.getItem('auth-token');
    if (token) {
      fetch(`${API_BASE_URL}/getcart`, {
        method: 'POST',
        headers: {
          Accept: 'application/json',
          'auth-token': token,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({}),
      })
        .then((response) => (response.ok ? response.json() : null))
        .then((data) => {
          if (data && typeof data === 'object' && !data.detail && !data.errors) {
            setCartItems((prev) => ({ ...prev, ...data }));
          }
        })
        .catch((err) => {
          console.error('Error fetching user cart:', err);
        });
    }
  }, []);

  const addToCart = (itemId) => {
    setCartItems((prev) => ({ ...prev, [itemId]: (prev[itemId] || 0) + 1 }));
    const token = localStorage.getItem('auth-token');
    if (token) {
      fetch(`${API_BASE_URL}/addtocart`, {
        method: 'POST',
        headers: {
          Accept: 'application/json',
          'auth-token': token,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ itemId }),
      })
        .then((response) => response.text())
        .catch((err) => console.error('Error adding to backend cart:', err));
    }
  };

  const removeFromCart = (itemId) => {
    setCartItems((prev) => ({
      ...prev,
      [itemId]: (prev[itemId] || 0) > 0 ? prev[itemId] - 1 : 0,
    }));
    const token = localStorage.getItem('auth-token');
    if (token) {
      fetch(`${API_BASE_URL}/removefromcart`, {
        method: 'POST',
        headers: {
          Accept: 'application/json',
          'auth-token': token,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ itemId }),
      })
        .then((response) => response.text())
        .catch((err) => console.error('Error removing from backend cart:', err));
    }
  };

  const clearCart = () => {
    setCartItems(getDefaultCart());
  };

  const getCartTotalPrice = () => {
    let totalAmount = 0;
    for (const item in cartItems) {
      if (cartItems[item] > 0) {
        const itemInfo = all_products.find((product) => product.id === Number(item));
        if (itemInfo) {
          totalAmount += Number(itemInfo.new_price) * cartItems[item];
        }
      }
    }
    return totalAmount;
  };

  const getTotalCartItems = () => {
    let totalItem = 0;
    for (const item in cartItems) {
      if (cartItems[item] > 0) {
        totalItem += Number(cartItems[item]);
      }
    }
    return totalItem;
  };

  const contextValue = {
    getCartTotalPrice,
    getTotalCartItems,
    all_products,
    cartItems,
    addToCart,
    removeFromCart,
    clearCart,
  };

  return <ShopContext.Provider value={contextValue}>{children}</ShopContext.Provider>;
};

export default ShopContextProvider;
