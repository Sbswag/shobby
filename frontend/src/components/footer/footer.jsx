import React from 'react';
import './footer.css';
import logo from '../assets/logo.jpg';
import facebookIcon from '../assets/facebook_icon.png';
import InstagramIcon from '../assets/instagram_icon.png';
import linkedinIcon from '../assets/linkedin_icon.png';
import WhatsappIcon from '../assets/whatsapp_icon.png';

const Footer = () => {
  return (
    <div className="footer">
      <div className="footer-logo">
        <img src={logo} alt="Shobby Logo" />
        <p>Shobby</p>
      </div>

      <ul className="footer-links">
        <li>Company</li>
        <li>Products</li>
        <li>Offers</li>
        <li>About</li>
        <li>Contact</li>
      </ul>

      <div className="footer-social-icon">
        <div className="footer-icons">
          <img src={InstagramIcon} alt="Instagram" />
        </div>
        <div className="footer-icons">
          <img src={facebookIcon} alt="Facebook" />
        </div>
        <div className="footer-icons">
          <img src={linkedinIcon} alt="LinkedIn" />
        </div>
        <div className="footer-icons">
          <img src={WhatsappIcon} alt="WhatsApp" />
        </div>
      </div>

      <div className="footer-copyright">
        <hr />
        <p>© 2026 Shobby - All Rights Reserved</p>
      </div>
    </div>
  );
};

export default Footer;
