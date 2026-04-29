import Image from 'next/image';
import React from 'react';

interface LogoProps {
  src: string;
  width: number;
  height: number;
  alt: string;
}

export const Logo = ({ src, width, height, alt }: LogoProps) => (
  <div className="w-100 text-center">
    <Image
      src={src}
      layout="responsive"
      width={width}
      height={height}
      className="h-auto w-full"
      alt={alt}
    />
  </div>
);

interface LogoGalleryProps {
  logos?: LogoProps[];
}

const defaultLogos: LogoProps[] = [
  {
    src: '/data-police-uk.svg',
    width: 100,
    height: 100,
    alt: 'Data Police UK',
  },
  {
    src: '/environment-agency.svg',
    width: 100,
    height: 100,
    alt: 'Environment Agency',
  },
  {
    src: '/food-standards-agency.svg',
    width: 100,
    height: 100,
    alt: 'Food Standards Agency',
  },
  { src: '/gov-uk.svg', width: 100, height: 100, alt: 'Gov UK' },
  {
    src: '/london-datastore.svg',
    width: 100,
    height: 100,
    alt: 'London Datastore',
  },
  {
    src: '/office-for-national-statistics.svg',
    width: 100,
    height: 100,
    alt: 'Office for National Statistics',
  },
  { src: '/ofsted.svg', width: 100, height: 100, alt: 'Ofsted' },
  { src: '/royal-mail.svg', width: 100, height: 100, alt: 'Royal Mail' },
  {
    src: '/transport-for-london.svg',
    width: 200,
    height: 100,
    alt: 'Transport for London',
  },
];

export const LogoGallery = ({ logos = defaultLogos }: LogoGalleryProps) => {
  return (
    <div className="flex flex-1 flex-row flex-wrap items-center gap-10 py-5 sm:justify-center 2xl:justify-between">
      {logos.map((logo, index) => (
        <Logo key={index} {...logo} />
      ))}
    </div>
  );
};
