import Navbar from './components/navbar/navbar.jsx';
import './App.css';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import Shop from './pages/shop.jsx';
import Product from './pages/product.jsx';
import ShopCategory from './pages/shopcategory.jsx';
import LoginSignup from './pages/loginsignup.jsx';
import Cart from './pages/cart.jsx';
import Footer from './components/footer/footer.jsx';
import Men_banner from './components/assets/banner_mens.png';
import Women_banner from './components/assets/banner_women.png';
import Kids_banner from './components/assets/banner_kids.png';

function App() {
  return (
    <BrowserRouter>
      <div>
        <Navbar />
        <Routes>
          <Route path="/" element={<Shop />} />
          <Route path="/mens" element={<ShopCategory banner={Men_banner} category="men" />} />
          <Route path="/womens" element={<ShopCategory banner={Women_banner} category="women" />} />
          <Route path="/kids" element={<ShopCategory banner={Kids_banner} category="kid" />} />
          <Route path="/product" element={<Product />} />
          <Route path="/product/:productId" element={<Product />} />
          <Route path="/login" element={<LoginSignup />} />
          <Route path="/cart" element={<Cart />} />
        </Routes>
      </div>
      <Footer />
    </BrowserRouter>
  );
}

export default App;
