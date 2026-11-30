import React, { useState } from 'react';
import './descriptionbox.css';

const DescriptionBox = () => {
  const [activeTab, setActiveTab] = useState('description');

  return (
    <div className="descriptionbox">
      <div className="descriptionbox-navigator">
        <div
          className={`descriptionbox-tab ${activeTab === 'description' ? 'active' : ''}`}
          onClick={() => setActiveTab('description')}
        >
          Description
        </div>
        <div
          className={`descriptionbox-tab ${activeTab === 'reviews' ? 'active' : ''}`}
          onClick={() => setActiveTab('reviews')}
        >
          Reviews (122)
        </div>
      </div>

      <div className="descriptionbox-content">
        {activeTab === 'description' ? (
          <p>
            This product is crafted with high-quality materials and offers an exceptional experience.
            Customer satisfaction is our priority, and we continuously work to improve.
          </p>
        ) : (
          <p>
            ⭐⭐⭐⭐☆<br />
            "Great quality and value for money. Would definitely recommend!" – User123
          </p>
        )}
      </div>
    </div>
  );
};

export default DescriptionBox;
