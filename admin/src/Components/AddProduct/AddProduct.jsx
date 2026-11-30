import React, { useState } from 'react';
import './AddProduct.css';
import { API_BASE_URL } from '../../api/config';

const AddProduct = () => {
  const [image, setImage] = useState(null);
  const [productDetails, setProductDetails] = useState({
    name: '',
    image: '',
    category: 'women',
    new_price: '',
    old_price: '',
  });
  const [loading, setLoading] = useState(false);
  const [statusMessage, setStatusMessage] = useState({ type: '', text: '' });
  const [dragActive, setDragActive] = useState(false);

  const imageHandler = (e) => {
    if (e.target.files && e.target.files[0]) {
      setImage(e.target.files[0]);
    }
  };

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      setImage(e.dataTransfer.files[0]);
    }
  };

  const changeHandler = (e) => {
    setProductDetails({ ...productDetails, [e.target.name]: e.target.value });
  };

  const oldP = Number(productDetails.old_price) || 0;
  const newP = Number(productDetails.new_price) || 0;
  const discount = oldP > newP ? Math.round(((oldP - newP) / oldP) * 100) : 0;

  const Add_Product = async () => {
    if (!productDetails.name.trim()) {
      setStatusMessage({ type: 'error', text: 'Please enter a product title.' });
      return;
    }
    if (!productDetails.old_price || !productDetails.new_price) {
      setStatusMessage({ type: 'error', text: 'Please enter valid pricing details.' });
      return;
    }
    if (!image) {
      setStatusMessage({ type: 'error', text: 'Please choose or drop an image for the product.' });
      return;
    }

    setLoading(true);
    setStatusMessage({ type: '', text: '' });

    try {
      const formData = new FormData();
      formData.append('product', image);

      const uploadRes = await fetch(`${API_BASE_URL}/upload`, {
        method: 'POST',
        headers: { Accept: 'application/json' },
        body: formData,
      });

      const responseData = await uploadRes.json();

      if (responseData.success) {
        const productPayload = {
          ...productDetails,
          image: responseData.image_url,
          new_price: Number(productDetails.new_price),
          old_price: Number(productDetails.old_price),
        };

        const addProductRes = await fetch(`${API_BASE_URL}/addproduct`, {
          method: 'POST',
          headers: {
            Accept: 'application/json',
            'Content-Type': 'application/json',
          },
          body: JSON.stringify(productPayload),
        });

        const addData = await addProductRes.json();

        if (addData.success) {
          setStatusMessage({ type: 'success', text: `"${productDetails.name}" added successfully to catalog!` });
          setProductDetails({
            name: '',
            image: '',
            category: 'women',
            new_price: '',
            old_price: '',
          });
          setImage(null);
        } else {
          setStatusMessage({ type: 'error', text: 'Failed to add product into database.' });
        }
      } else {
        setStatusMessage({ type: 'error', text: 'Image upload failed on server.' });
      }
    } catch (err) {
      console.error(err);
      setStatusMessage({ type: 'error', text: `Server connection error. Make sure FastAPI is running at ${API_BASE_URL}.` });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="add-product-container">
      <div className="dashboard-header">
        <div>
          <h2 className="dashboard-title">Add New Product</h2>
          <p className="dashboard-subtitle">Create a new item and publish it directly to your live store</p>
        </div>
      </div>

      {statusMessage.text && (
        <div className={`toast-notification ${statusMessage.type}`}>
          <span>{statusMessage.text}</span>
        </div>
      )}

      <div className="add-product-grid">
        <div className="form-card">
          <h3 className="section-title">General Information</h3>

          <div className="form-group">
            <label>Product Title <span className="req">*</span></label>
            <input
              value={productDetails.name}
              onChange={changeHandler}
              type="text"
              name="name"
              placeholder="e.g. Slim Fit Cotton Oxford Shirt"
            />
          </div>

          <div className="form-group">
            <label>Category <span className="req">*</span></label>
            <div className="category-select-wrapper">
              <select
                value={productDetails.category}
                onChange={changeHandler}
                name="category"
                className="custom-select"
              >
                <option value="women">Women's Fashion</option>
                <option value="men">Men's Fashion</option>
                <option value="kid">Kids' Collection</option>
              </select>
            </div>
          </div>

          <h3 className="section-title mt-4">Pricing Details</h3>
          <div className="price-inputs-grid">
            <div className="form-group">
              <label>Original Price ($) <span className="req">*</span></label>
              <div className="price-input-wrapper">
                <span className="currency-symbol">$</span>
                <input
                  value={productDetails.old_price}
                  onChange={changeHandler}
                  type="number"
                  name="old_price"
                  placeholder="89.99"
                  min="0"
                  step="0.01"
                />
              </div>
            </div>

            <div className="form-group">
              <label>Offer / Sale Price ($) <span className="req">*</span></label>
              <div className="price-input-wrapper">
                <span className="currency-symbol">$</span>
                <input
                  value={productDetails.new_price}
                  onChange={changeHandler}
                  type="number"
                  name="new_price"
                  placeholder="49.99"
                  min="0"
                  step="0.01"
                />
              </div>
            </div>
          </div>

          {discount > 0 && (
            <div className="discount-calc-box">
              <span>🎉 Customer saves {discount}% off regular price!</span>
            </div>
          )}

          <button
            onClick={Add_Product}
            disabled={loading}
            className="btn-submit-product"
          >
            {loading ? (
              <>
                <span className="btn-spinner"></span>
                <span>Uploading & Publishing...</span>
              </>
            ) : (
              <>
                <span>Publish Product</span>
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                  <line x1="5" y1="12" x2="19" y2="12"></line>
                  <polyline points="12 5 19 12 12 19"></polyline>
                </svg>
              </>
            )}
          </button>
        </div>

        <div className="preview-card">
          <h3 className="section-title">Product Media & Live Preview</h3>

          <div
            className={`dropzone-area ${dragActive ? 'drag-active' : ''} ${image ? 'has-file' : ''}`}
            onDragEnter={handleDrag}
            onDragLeave={handleDrag}
            onDragOver={handleDrag}
            onDrop={handleDrop}
          >
            <input
              id="product-file-upload"
              type="file"
              accept="image/*"
              onChange={imageHandler}
              hidden
            />

            {image ? (
              <div className="dropzone-preview">
                <img
                  src={URL.createObjectURL(image)}
                  alt="Upload preview"
                  className="preview-img-large"
                />
                <div className="preview-overlay">
                  <label htmlFor="product-file-upload" className="btn-change-img">
                    Change Image
                  </label>
                </div>
              </div>
            ) : (
              <label htmlFor="product-file-upload" className="dropzone-label">
                <div className="upload-cloud-icon">☁️</div>
                <h4>Drag & drop product image here</h4>
                <p>or <span>browse files</span> from your computer</p>
                <span className="upload-hint">PNG, JPG, JPEG or WEBP up to 10MB</span>
              </label>
            )}
          </div>

          <div className="store-card-preview-box">
            <span className="preview-header-label">STOREFRONT CARD PREVIEW</span>
            <div className="mini-store-card">
              <div className="mini-card-thumb">
                {image ? (
                  <img src={URL.createObjectURL(image)} alt="Preview" />
                ) : (
                  <div className="empty-thumb-placeholder">🛍️</div>
                )}
              </div>
              <div className="mini-card-details">
                <span className="mini-category-tag">{productDetails.category}</span>
                <h5 className="mini-title">{productDetails.name || 'Sample Product Name'}</h5>
                <div className="mini-pricing">
                  <span className="mini-new-price">${newP ? newP.toFixed(2) : '0.00'}</span>
                  {oldP > 0 && <span className="mini-old-price">${oldP.toFixed(2)}</span>}
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default AddProduct;
