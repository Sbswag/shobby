import React from 'react';
import Hero from '../components/hero/hero.jsx';
import Popular from '../components/popular/popular.jsx';
import Offers from '../components/offers/offers.jsx';
import NewCollections from '../components/newcollections/newcollections.jsx';
import Newslatters from '../components/newslatters/newslatters.jsx';

const Shop = () => {
  return (
    <div>
      <Hero />
      <Offers />
      <NewCollections />
      <Popular />
      <Newslatters />
    </div>
  );
};

export default Shop;
