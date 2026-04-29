import React from 'react';
import Container from '@/app/component/Container';

const Footer = () => {
  const current_year: number = new Date().getFullYear();
  return (
    <footer>
      <Container className="flex p-3 text-sm text-beenition-black">
        <p>
          ©{current_year} Beenition Ltd. All rights reserved. Beenition Ltd is
          registered in England and Wales. Company number 12345678.
        </p>
        <div className="flex-1" />
        <p>
          Site map | Help | Contact us | Privacy Policy | Terms & Conditions
        </p>
      </Container>
    </footer>
  );
};

export default Footer;
