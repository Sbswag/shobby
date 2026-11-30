import React, { useContext } from 'react';
import { useParams } from 'react-router-dom';
import { ShopContext } from '../context/shopcontext.jsx';
import Breadcrum from '../components/breadcrums/breadcrums.jsx';
import Productdisplay from '../components/productdisplay/productdisplay.jsx';
import Descriptionbox from '../components/descriptionbox/descriptionbox.jsx';
import Relatedproducts from '../components/relatedproducts/relatedproducts.jsx';

const Product = () => {
  const { all_products } = useContext(ShopContext);
  const { productId } = useParams();

  const selectedProduct = all_products.find((item) => item.id === Number(productId));

  return (
    <div>
      <Breadcrum product={selectedProduct} />
      <Productdisplay product={selectedProduct} />
      <Descriptionbox />
      <Relatedproducts currentProduct={selectedProduct} />
    </div>
  );
};

export default Product;
