import React from 'react';
import SearchWithFilter from '@/app/component/SearchWithFilter';

interface LayoutProps {
  children: React.ReactNode;
}

const Layout = ({ children }: LayoutProps) => {
  return (
    <div className={'bg-beenition-white'}>
      <SearchWithFilter />
      {children}
    </div>
  );
};

export default Layout;
