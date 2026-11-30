import hand_icon from '../assets/hand_icon.png';
import './hero.css';
import hero_image from '../assets/hero_image.png';
import arrow_icon from '../assets/arrow.png';

const Hero = () => {
  const scrollToCollections = () => {
    const el = document.getElementById('new-collections');
    if (el) {
      el.scrollIntoView({ behavior: 'smooth' });
    }
  };

  return (
    <div className="hero">
      <div className="hero-left">
        <h2>New Arrivals</h2>
        <div>
          <div className="hero-hand-icon">
            <p>new</p>
            <img src={hand_icon} alt="" />
          </div>
          <p>collections</p>
          <p>for everyone</p>
        </div>
        <div className="hero-latest-btn" onClick={scrollToCollections} style={{ cursor: 'pointer' }}>
          <div>latest collections</div>
          <img src={arrow_icon} alt="" />
        </div>
      </div>
      <div className="hero-right">
        <img src={hero_image} alt="Hero Showcase" />
      </div>
    </div>
  );
};

export default Hero;
