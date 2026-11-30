import React, { useContext, useState } from 'react';
import { ShopContext } from '../../context/shopcontext.jsx';
import remove_icon from '../assets/cart_cross_icon.png';
import './cartitems.css';
import { API_BASE_URL } from '../../api/config.js';

const CartItems = () => {
  const { getCartTotalPrice, cartItems, all_products, addToCart, removeFromCart, clearCart } =
    useContext(ShopContext);

  const [promoCode, setPromoCode] = useState('');
  const [discountRate, setDiscountRate] = useState(0);
  const [appliedCode, setAppliedCode] = useState('');
  const [promoMsg, setPromoMsg] = useState('');
  const [checkoutStatus, setCheckoutStatus] = useState('');

  const shipping = 0;
  const subtotal = getCartTotalPrice();
  const discountAmount = subtotal * discountRate;
  const finalTotal = Math.max(0, subtotal - discountAmount + shipping);

  const activeItems = all_products.filter((product) => (cartItems[product.id] || 0) > 0);

  const handleApplyPromo = async () => {
    if (!promoCode.trim()) return;
    setPromoMsg('');
    try {
      const res = await fetch(`${API_BASE_URL}/validate-promo`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ code: promoCode.trim() }),
      });
      const data = await res.json();
      if (res.ok && data.valid) {
        setDiscountRate(data.discount_rate);
        setAppliedCode(data.code);
        setPromoMsg(`Promo ${data.code} applied (${data.discount_percent}% off)!`);
      } else {
        setDiscountRate(0);
        setAppliedCode('');
        setPromoMsg(data.message || 'Invalid promo code.');
      }
    } catch {
      setPromoMsg('Could not validate promo code.');
    }
  };

  const handleCheckout = async () => {
    if (activeItems.length === 0) {
      setCheckoutStatus('Your cart is empty.');
      return;
    }
    setCheckoutStatus('');
    try {
      const token = localStorage.getItem('auth-token');
      const headers = { 'Content-Type': 'application/json' };
      if (token) headers['auth-token'] = token;

      const res = await fetch(`${API_BASE_URL}/checkout`, {
        method: 'POST',
        headers,
        body: JSON.stringify({
          items: activeItems.map((p) => ({ id: p.id, quantity: cartItems[p.id] })),
          promo_code: appliedCode || null,
        }),
      });
      const data = await res.json();
      if (res.ok && data.success) {
        clearCart();
        setDiscountRate(0);
        setAppliedCode('');
        setPromoCode('');
        setCheckoutStatus(`Order #${data.order_id} placed! Total paid: $${Number(data.total).toFixed(2)}`);
      } else {
        setCheckoutStatus(data.message || 'Checkout failed.');
      }
    } catch {
      setCheckoutStatus('Unable to connect to backend server for checkout.');
    }
  };

  return (
    <div className="cartitems">
      <div className="cartitems-format-main">
        <p>Products</p>
        <p>Title</p>
        <p>Price</p>
        <p>Quantity</p>
        <p>Total</p>
        <p>Remove</p>
      </div>
      <hr />

      {activeItems.map((product) => {
        const price = Number(product.new_price) || 0;
        const qty = cartItems[product.id];
        return (
          <div className="cartitems-format" key={product.id}>
            <img src={product.image} alt={product.name} className="cartitems-product-icon" />
            <p>{product.name}</p>
            <p>${price.toFixed(2)}</p>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <button className="cartitems-quantity" onClick={() => removeFromCart(product.id)} style={{ cursor: 'pointer' }}>-</button>
              <span className="cartitems-quantity">{qty}</span>
              <button className="cartitems-quantity" onClick={() => addToCart(product.id)} style={{ cursor: 'pointer' }}>+</button>
            </div>
            <p>${(qty * price).toFixed(2)}</p>
            <img
              src={remove_icon}
              alt="Remove item"
              className="cartitems-remove-icon"
              onClick={() => removeFromCart(product.id)}
            />
          </div>
        );
      })}

      <div className="cartitems-down">
        <div className="cartitems-total">
          <h1>Total cart</h1>
        </div>

        <div className="cartitems-total-item">
          <p>Subtotal</p>
          <p>${Number(subtotal).toFixed(2)}</p>
        </div>
        {discountAmount > 0 && (
          <>
            <hr />
            <div className="cartitems-total-item">
              <p>Discount ({appliedCode})</p>
              <p>-${discountAmount.toFixed(2)}</p>
            </div>
          </>
        )}
        <hr />
        <div className="cartitems-total-item">
          <p>Shipping Fee</p>
          <p>${shipping.toFixed(2)}</p>
        </div>
        <hr />
        <div className="cartitems-total-item">
          <p>Total</p>
          <p>${finalTotal.toFixed(2)}</p>
        </div>
      </div>

      <button className="checkout-button" onClick={handleCheckout}>
        Proceed to Checkout
      </button>
      {checkoutStatus && (
        <p style={{ marginTop: '12px', fontWeight: 700, color: '#0f766e' }}>{checkoutStatus}</p>
      )}

      <div className="cartitems-promocode">
        <p>Have a promo code? (Try SHOBBY10 or WELCOME20)</p>
        <input
          type="text"
          placeholder="Enter promo code"
          value={promoCode}
          onChange={(e) => setPromoCode(e.target.value)}
        />
        <button type="button" onClick={handleApplyPromo}>Apply</button>
        {promoMsg && <p style={{ marginTop: '8px', fontSize: '0.9rem' }}>{promoMsg}</p>}
      </div>
    </div>
  );
};

export default CartItems;
