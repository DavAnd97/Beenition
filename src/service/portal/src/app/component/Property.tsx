import React from 'react';
import {
  ArrowForward,
  BedOutlined,
  HotTubOutlined,
  Phone,
  StarBorder,
} from '@mui/icons-material';
import MiniPhotoGallery from '@/app/property/component/MiniPhotoGallery';

// Define the prop types
interface PropertyProps {
  images: string[]; // Array of URLs for the property images
  addedTime: string; // Text describing when the property was added
  price: string; // Price of the property
  priceType: string; // Type of pricing (e.g., PCM)
  address: string; // Property address
  logoUrl: string; // URL for the agency or property logo
  bedrooms: number; // Number of bedrooms
  bathrooms: number; // Number of bathrooms
  onCall: () => void; // Handler for "Call" button
  onSave: () => void; // Handler for "Save" button
  onView: () => void; // Handler for "View" button
}

const Property: React.FC<PropertyProps> = ({
  images,
  addedTime,
  price,
  priceType,
  address,
  logoUrl,
  bedrooms,
  bathrooms,
  onCall,
  onSave,
  onView,
}) => {
  return (
    <div className="flex flex-col gap-2 rounded-2xl bg-beenition-white hover:cursor-pointer hover:shadow-2xl sm:w-1/5 xl:w-2/12 2xl:w-2/12">
      {/* Property Image */}
      <div className="w-full flex-1 rounded-2xl">
        <MiniPhotoGallery images={images} showThumbs={false} />
      </div>

      {/* Added Time */}
      <p className="px-3 text-base text-beenition-gray">{addedTime}</p>

      {/* Price and Address */}
      <div className="flex flex-row justify-between">
        <div className="w-max flex-1">
          <div className="flex flex-row items-baseline gap-2 px-3">
            <p className="text-3xl text-beenition-dark_blue">{price}</p>
            <p className="text-base font-bold text-beenition-gray">
              {priceType}
            </p>
          </div>
          <p className="px-3 text-base text-beenition-gray">{address}</p>
        </div>
        <div className="w-max flex-1">
          <img
            src={logoUrl}
            alt="Agency Logo"
            className="w-full rounded-lg object-contain"
          />
        </div>
      </div>

      <hr />

      {/* Bedrooms and Bathrooms */}
      <div className="flex flex-row flex-wrap justify-between gap-2 px-3">
        <div className="flex flex-row gap-1">
          <BedOutlined className="text-beenition-gray" fontSize="small" />
          <p className="text-base font-bold text-beenition-dark_blue">
            {bedrooms}
          </p>
          <p className="text-base text-beenition-gray">Bedrooms</p>
        </div>
        <div className="flex flex-row gap-1">
          <HotTubOutlined className="text-beenition-gray" fontSize="small" />
          <p className="text-base font-bold text-beenition-dark_blue">
            {bathrooms}
          </p>
          <p className="text-base text-beenition-gray">Bathrooms</p>
        </div>
      </div>

      {/* Action Buttons */}
      <div className="flex w-full flex-row gap-0.5">
        <button
          onClick={onCall}
          className="flex-1 rounded-bl-2xl bg-beenition-dark_blue px-4 py-2 text-center text-base uppercase text-beenition-white"
        >
          <Phone />
          Call
        </button>
        <button
          onClick={onSave}
          className="flex-1 bg-beenition-dark_blue px-4 py-2 text-base uppercase text-beenition-white"
        >
          <StarBorder />
          Save
        </button>
        <button
          onClick={onView}
          className="flex-1 rounded-br-2xl bg-beenition-dark_blue px-4 py-2 text-base uppercase text-beenition-white"
        >
          <ArrowForward />
          View
        </button>
      </div>
    </div>
  );
};

export default Property;
