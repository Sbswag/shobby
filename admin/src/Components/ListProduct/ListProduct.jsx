import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import './ListProduct.css';
import { API_BASE_URL } from '../../api/config';

const ListProduct = () => {
  const [allProducts, setAllProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('all');
  const [deleteStatus, setDeleteStatus] = useState({ show: false, message: '', type: '' });

  const fetchInfo = async () => {
    setLoading(true);
    setError('');
    try {
      const res = await fetch(`${API_BASE_URL}/allproducts`);
      const data = await res.json();
      setAllProducts(Array.isArray(data) ? data : []);
    } catch (err) {
      console.error(err);
      setError(`Could not connect to FastAPI backend server at ${API_BASE_URL}.`);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchInfo();
  }, []);

  const remove_product = async (id, name) => {
    if (!window.confirm(`Are you sure you want to remove "${name || 'this product'}"?`)) {
      return;
    }
    try {
      await fetch(`${API_BASE_URL}/removeproduct`, {
        method: 'POST',
        headers: {
          Accept: 'application/json',
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ id, name }),
      });
      setDeleteStatus({ show: true, message: `"${name}" removed successfully!`, type: 'success' });
      setTimeout(() => setDeleteStatus({ show: false, message: '', type: '' }), 3500);
      await fetchInfo();
    } catch (err) {
      console.error('Error removing product:', err);
      setDeleteStatus({ show: true, message: 'Failed to delete product', type: 'error' });
    }
  };

  const filteredProducts = allProducts.filter((product) => {
    const matchesSearch = (product.name || '').toLowerCase().includes(searchQuery.toLowerCase());
    const matchesCategory =
      selectedCategory === 'all' ||
      (product.category || '').toLowerCase() === selectedCategory.toLowerCase();
    return matchesSearch && matchesCategory;
  });

  const totalCount = allProducts.length;
  const womenCount = allProducts.filter((p) => (p.category || '').toLowerCase() === 'women').length;
  const menCount = allProducts.filter((p) => (p.category || '').toLowerCase() === 'men').length;
  const kidCount = allProducts.filter((p) => (p.category || '').toLowerCase().startsWith('kid')).length;

  return (
    <div className="list-product-container">
      <div className="dashboard-header">
        <div>
          <h2 className="dashboard-title">Product Inventory</h2>
          <p className="dashboard-subtitle">Manage store catalog, prices, and stock availability</p>
        </div>
        <div className="header-actions">
          <button onClick={fetchInfo} className="btn-refresh" title="Refresh list">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
              <path d="M21.5 2v6h-6M21.34 15.57a10 10 0 1 1-.57-8.38l5.67-5.67" />
            </svg>
            <span>Refresh</span>
          </button>
          <Link to="/addproduct" className="btn-add-product">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
              <line x1="12" y1="5" x2="12" y2="19"></line>
              <line x1="5" y1="12" x2="19" y2="12"></line>
            </svg>
            <span>Add Product</span>
          </Link>
        </div>
      </div>

      {deleteStatus.show && (
        <div className={`toast-notification ${deleteStatus.type}`}>
          <span>{deleteStatus.message}</span>
        </div>
      )}

      <div className="stats-grid">
        <div className="stat-card">
          <div className="stat-icon-wrapper purple">📦</div>
          <div>
            <span className="stat-label">Total Products</span>
            <h3 className="stat-value">{totalCount}</h3>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon-wrapper pink">👗</div>
          <div>
            <span className="stat-label">Women's Items</span>
            <h3 className="stat-value">{womenCount}</h3>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon-wrapper blue">👔</div>
          <div>
            <span className="stat-label">Men's Items</span>
            <h3 className="stat-value">{menCount}</h3>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon-wrapper amber">🧸</div>
          <div>
            <span className="stat-label">Kids' Items</span>
            <h3 className="stat-value">{kidCount}</h3>
          </div>
        </div>
      </div>

      <div className="table-card">
        <div className="table-controls">
          <div className="search-bar">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#94a3b8" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <circle cx="11" cy="11" r="8"></circle>
              <line x1="21" y1="21" x2="16.65" y2="16.65"></line>
            </svg>
            <input
              type="text"
              placeholder="Search products by title..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
            />
            {searchQuery && (
              <button className="clear-search" onClick={() => setSearchQuery('')}>✕</button>
            )}
          </div>

          <div className="category-tabs">
            {['all', 'women', 'men', 'kid'].map((cat) => (
              <button
                key={cat}
                className={`category-tab-btn ${selectedCategory === cat ? 'active' : ''}`}
                onClick={() => setSelectedCategory(cat)}
              >
                {cat.charAt(0).toUpperCase() + cat.slice(1)}
              </button>
            ))}
          </div>
        </div>

        {error && <div className="error-banner">{error}</div>}

        <div className="table-wrapper">
          <table className="custom-table">
            <thead>
              <tr>
                <th>Product</th>
                <th>Title</th>
                <th>Category</th>
                <th>Original</th>
                <th>Offer Price</th>
                <th className="text-center">Action</th>
              </tr>
            </thead>
            <tbody>
              {loading ? (
                <tr>
                  <td colSpan="6" className="table-status-cell">
                    <div className="loading-spinner"></div>
                    <p>Loading inventory...</p>
                  </td>
                </tr>
              ) : filteredProducts.length === 0 ? (
                <tr>
                  <td colSpan="6" className="table-status-cell">
                    <div className="empty-icon">🛍️</div>
                    <h4>No products found</h4>
                    <p>
                      {searchQuery || selectedCategory !== 'all'
                        ? 'Try clearing search filters or search query.'
                        : 'Your inventory is empty. Start adding products!'}
                    </p>
                  </td>
                </tr>
              ) : (
                filteredProducts.map((product) => {
                  const oldP = Number(product.old_price) || 0;
                  const newP = Number(product.new_price) || 0;
                  const discount = oldP > newP ? Math.round(((oldP - newP) / oldP) * 100) : 0;
                  const catClass = (product.category || '').toLowerCase();

                  return (
                    <tr key={product.id || product._id} className="table-row">
                      <td className="product-image-cell">
                        <img
                          src={product.image}
                          alt={product.name}
                          className="table-product-thumb"
                          onError={(e) => {
                            e.target.src = 'https://via.placeholder.com/60?text=Item';
                          }}
                        />
                      </td>
                      <td className="product-title-cell">
                        <span className="product-name">{product.name}</span>
                        <span className="product-id">ID: #{product.id}</span>
                      </td>
                      <td>
                        <span className={`badge-category ${catClass}`}>
                          {product.category || 'General'}
                        </span>
                      </td>
                      <td className="old-price-cell">${oldP.toFixed(2)}</td>
                      <td className="new-price-cell">
                        <span className="price-val">${newP.toFixed(2)}</span>
                        {discount > 0 && <span className="discount-pill">-{discount}%</span>}
                      </td>
                      <td className="text-center">
                        <button
                          onClick={() => remove_product(product.id, product.name)}
                          className="btn-delete"
                          title="Delete product"
                        >
                          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                            <polyline points="3 6 5 6 21 6"></polyline>
                            <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path>
                          </svg>
                        </button>
                      </td>
                    </tr>
                  );
                })
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default ListProduct;
