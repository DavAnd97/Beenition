// components/PhotoGallery.tsx
'use client';
import React from 'react';
import StockPhoto from '@public/next.svg';
import Image from 'next/image';
import { Swiper, SwiperSlide } from 'swiper/react';
import { Navigation, Thumbs, Pagination, FreeMode } from 'swiper/modules';

import 'swiper/css';
import 'swiper/css/pagination';
import 'swiper/css/free-mode';
import 'swiper/css/navigation';
import 'swiper/css/thumbs';
interface MiniPhotoGalleryProps {
  images: string[];
  showThumbs?: boolean;
}

const MiniPhotoGallery: React.FC<MiniPhotoGalleryProps> = ({
  images,
  showThumbs = true,
}) => {
  const [thumbsSwiper, setThumbsSwiper] = React.useState(null);

  return (
    <div className={'flex flex-col'}>
      <div>
        <Swiper
          modules={[Navigation, Thumbs, Pagination]}
          navigation
          pagination
          loop
          thumbs={{ swiper: thumbsSwiper }}
          slidesPerView={1}
          spaceBetween={10}
        >
          {images.map((image, index) => (
            <SwiperSlide key={index}>
              <img
                src={image}
                alt={`Slide ${index + 1}`}
                className={'h-96 w-full object-contain'}
              />
            </SwiperSlide>
          ))}
        </Swiper>
      </div>
      {showThumbs && (
        <div>
          <Swiper
            modules={[FreeMode, Navigation, Thumbs]}
            loop
            watchSlidesProgress
            slidesPerView={30}
            onSwiper={setThumbsSwiper}
          >
            {images.map((image, index) => (
              <SwiperSlide key={index}>
                <img
                  src={image}
                  alt={`Thumbnail ${index + 1}`}
                  className={'h-12 w-full object-scale-down'}
                />
              </SwiperSlide>
            ))}
          </Swiper>
        </div>
      )}

      {/* Thumbnail Carousel */}
    </div>
  );
};

export default MiniPhotoGallery;
