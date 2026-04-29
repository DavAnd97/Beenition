// import localFont from 'next/font/local';
import './globals.css';
import Footer from '@/app/component/Footer';
import Hotjar from '@/app/component/Hotjar';
import React from 'react';
import { StyledEngineProvider } from '@mui/material/styles';

import { Metadata } from 'next';

export const metadata: Metadata = {
  title: 'Beenition',
  description: 'The next generation of Real Estate',
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <StyledEngineProvider injectFirst>
      <html lang="en">
        <head>
          <script
            src="https://maps.googleapis.com/maps/api/js?key=AIzaSyDaSazZZPbidUh7MGidpUNrjjj-zGBKShU&libraries=places"
            async
          />
        </head>
        {/*  ${geistSans.variable} ${geistMono.variable}*/}
        <body
          className={`flex min-h-screen flex-col gap-0 font-sans antialiased`}
        >
          <div className="flex h-full flex-1 flex-col items-center">
            <main className="flex w-full flex-1 flex-col bg-beenition-light_gray">
              <React.Suspense>{children}</React.Suspense>
            </main>
          </div>
          <div className="bg-beenition-white">
            <Footer />
          </div>
        </body>
        <Hotjar />
      </html>
    </StyledEngineProvider>
  );
}
