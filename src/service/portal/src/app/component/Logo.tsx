'use client';
import { HouseOutlined } from '@mui/icons-material';
import React from 'react';
import { useRouter } from 'next/navigation';

const Logo = () => {
  const router = useRouter();
  const navigateToHome = () => router.push('/');
  return (
    <div className={'flex flex-row gap-1'}>
      <HouseOutlined />
      <p
        className="cursor-pointer text-xl font-semibold"
        onClick={navigateToHome}
      >
        Beenition
      </p>
    </div>
  );
};

export default Logo;
