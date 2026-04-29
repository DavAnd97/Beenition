'use client';

import { NativeSelect, Popover } from '@mui/material';
import React, { useEffect, useRef } from 'react';
import Logo from '@/app/component/Logo';
import { ArrowDropDownOutlined, FilterAlt, Sort } from '@mui/icons-material';
import ToggleButton from '@/app/component/ToggleButton';
import { useRouter } from 'next/navigation';
import { SearchSchema, TransactionType } from '@/app/api';
import useCreateSearchParamURL from '@/app/hook/useCreateSearchParamURL';
import useGetSearchParam from '@/app/hook/useGetSearchParam';

const EnergyChart = () => {
  const labels = [
    { id: 'A', color: 'bg-green-600', text: '92+' },
    { id: 'B', color: 'bg-green-500', text: '81-91' },
    { id: 'C', color: 'bg-green-300', text: '69-80' },
    { id: 'D', color: 'bg-yellow-300', text: '55-68' },
    { id: 'E', color: 'bg-yellow-500', text: '39-54' },
    { id: 'F', color: 'bg-orange-500', text: '21-38' },
    { id: 'G', color: 'bg-red-500', text: '1-20' },
  ];

  return (
    <div className="flex flex-col gap-1">
      {labels.map((label, index) => (
        <div
          key={label.id}
          className="flex items-center justify-between space-x-3"
        >
          <div className={'flex flex-row gap-1'}>
            <input
              type="checkbox"
              defaultChecked
              id={label.id}
              className="h-5 w-5 rounded border-gray-300"
            />
            <label htmlFor={label.id} className="text-gray-700">
              {label.id}
            </label>

            <div
              style={{ width: (index + 1) * 15 }}
              className={`h-6 ${label.color} [clip-path:polygon(0%_0%,75%_0%,100%_50%,75%_100%,0%_100%)]`}
            ></div>
          </div>
          <label htmlFor={label.id} className="text-gray-700">
            {label.text}
          </label>
        </div>
      ))}
    </div>
  );
};

interface SearchWithFilterProps {
  onChange?: (searchFilter: SearchSchema) => void;
}

const SearchWithFilter = (props: SearchWithFilterProps) => {
  const headerRef = useRef<HTMLDivElement | null>(null);
  const anchorEl = useRef<HTMLDivElement | null>(null);
  const [popOver, setPopOver] = React.useState(false);
  const router = useRouter();

  useEffect(() => {
    const header = headerRef.current;
    if (header) {
      const sticky = header.offsetTop;
      const scrollCallBack = () => {
        console.log(window.scrollY > sticky);
        if (window.scrollY > sticky) {
          header.className =
            'flex sm:px-5 md:px-32 2xl:px-48 justify-between  flex-row z-10 p-3 fixed w-full top-0 bg-beenition-dark_blue';
        } else {
          header.style.removeProperty('position');
          header.style.removeProperty('top');
          header.style.removeProperty('z-index');
          header.style.removeProperty('width');
          header.className =
            'flex flex-row w-full sm:px-5 justify-between md:px-32 2xl:px-48 ';
        }
      };
      window.addEventListener('scroll', scrollCallBack);
      return () => {
        window.removeEventListener('scroll', scrollCallBack);
      };
    }
  }, []);

  // Sale price options
  const salePriceOptions = [
    50000, 60000, 70000, 80000, 90000, 100000, 110000, 120000, 125000, 130000,
    140000, 150000, 160000, 170000, 175000, 180000, 190000, 200000, 210000,
    220000, 230000, 240000, 250000, 260000, 270000, 280000, 290000, 300000,
    325000, 350000, 375000, 400000, 425000, 450000, 475000, 500000, 550000,
    600000, 650000, 700000, 800000, 900000, 1000000, 1250000, 1500000, 1750000,
    2000000, 2500000, 3000000, 4000000, 5000000, 7500000, 10000000, 15000000,
    20000000,
  ];

  // Rent price options
  const rentPriceOptions = [
    100, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1300, 1400,
    1500, 1600, 1700, 1800, 1900, 2000, 2100, 2200, 2300, 2400, 2500, 2600,
    2700, 2800, 2900, 3000, 3250, 3500, 3750, 4000, 4250, 4500, 4750, 5000,
    5500, 6000, 6500, 7000, 8000, 9000, 10000, 12500, 15000, 17500, 20000,
  ];

  const mileOptions = [
    '+ 0 miles',
    '+ 1/4 miles',
    '+ 1/2 miles',
    '+ 1 miles',
    '+ 2 miles',
    '+ 5 miles',
    '+ 10 miles',
    '+ 20 miles',
    '+ 30 miles',
    '+ 40 miles',
    '+ 50 miles',
  ];

  const bedOptions = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10];

  const urlMaker = useCreateSearchParamURL();
  const params = useGetSearchParam() as SearchSchema;

  const updateFilter = (key: any, value: any) => {
    const newParams = { ...params, [key]: value };
    const url = urlMaker(newParams as SearchSchema);
    router.push(url);
  };

  const search = (event: React.KeyboardEvent<HTMLInputElement>) => {
    if (event.key === 'Enter') {
      updateFilter('query', event.currentTarget.value);
    }
  };

  const priceOptions =
    params?.transaction_type === 'sale' ? salePriceOptions : rentPriceOptions;
  return (
    <div className={'w-full bg-beenition-dark_blue py-3'}>
      <div className={'flex flex-col gap-9'}>
        <div className={'sm:px-5 md:px-32 2xl:px-48'}>
          <Logo />
        </div>
        <div
          ref={headerRef}
          className={
            'flex w-full flex-row justify-between sm:px-5 md:px-32 2xl:px-48'
          }
        >
          <div className={'flex flex-row gap-0'}>
            <input
              className={'h-9 rounded-l p-2 text-beenition-black'}
              defaultValue={params?.query}
              onKeyDown={search}
            />
            {/*Light gray seperator*/}
            <div className={'h-9 w-0.5 bg-beenition-gray'} />
            <NativeSelect
              className={
                'h-9 rounded-r bg-beenition-white pl-3 text-beenition-dark_blue'
              }
              defaultValue={'+ 0 miles'}
              // onChange={(e) => updateFilter('ra', e.target.value)}
            >
              {mileOptions.map((mile) => (
                <option key={mile} value={mile}>
                  {mile}
                </option>
              ))}
            </NativeSelect>
          </div>
          <div className={'h-9 w-px bg-beenition-white bg-opacity-30'} />
          {/* Min Price to Max Price */}
          <div className={'flex flex-row items-center gap-3'}>
            <select
              defaultValue={'Min Price'}
              className={'h-9 bg-beenition-dark_blue text-beenition-white'}
              value={params?.min_price ? params.min_price : 'Min Price'}
              onChange={(e) => updateFilter('min_price', e.target.value)}
            >
              <option value="">Min Price</option>
              {priceOptions.map((price) => (
                <option key={price} value={price}>
                  £{price.toLocaleString()}
                </option>
              ))}
            </select>
            <div className={'text-beenition-gray'}>to</div>
            <select
              defaultValue={'Max Price'}
              className={'h-9 bg-beenition-dark_blue text-beenition-white'}
              value={params?.max_price ? params.max_price : 'Max Price'}
              onChange={(e) => updateFilter('max_price', e.target.value)}
            >
              <option value="">Max Price</option>
              {priceOptions.map((price) => (
                <option key={price} value={price}>
                  £{price.toLocaleString()}
                </option>
              ))}
            </select>
          </div>
          <div className={'h-9 w-px bg-beenition-white bg-opacity-30'} />
          {/*  Beds*/}
          <div className={'flex flex-row items-center gap-3'}>
            <select
              defaultValue={'Min beds'}
              className={'h-9 bg-beenition-dark_blue text-beenition-white'}
              value={params?.min_bedrooms ? params.min_bedrooms : 'Min beds'}
              onChange={(e) => updateFilter('min_bedrooms', e.target.value)}
            >
              <option value={0}>Min Beds</option>
              <option value={1}>Studio</option>
              {bedOptions.map((bed) => (
                <option key={bed} value={bed}>
                  {bed} Bedroom
                </option>
              ))}
              <option value={100}>10+ Bedroom</option>
            </select>
            <div className={'text-beenition-gray'}>to</div>
            <select
              defaultValue={'Max beds'}
              className={'h-9 bg-beenition-dark_blue text-beenition-white'}
              value={params?.max_bedrooms ? params.max_bedrooms : 'Max beds'}
              onChange={(e) => updateFilter('max_bedrooms', e.target.value)}
            >
              <option value={100}>Max Beds</option>
              <option value={1}>Studio</option>
              {bedOptions.map((bed) => (
                <option key={bed} value={bed}>
                  {bed} Bedroom
                </option>
              ))}
              <option value={100}>Max Beds</option>
            </select>
          </div>
          <div className={'h-9 w-px bg-beenition-white bg-opacity-30'} />

          {/*  Select   */}
          <div className={'flex flex-row items-center gap-1 align-middle'}>
            <Sort />

            <select
              className={'h-9 bg-beenition-dark_blue text-beenition-white'}
              defaultValue={'Most Relevant'}
              value={params?.sort_by ? params.sort_by : 'Most Relevant'}
              onChange={(e) => updateFilter('sort_by', e.target.value)}
            >
              <option value="most_relevant">Most Relevant</option>
              <option value="newest">Newest</option>
              <option value="oldest">Oldest</option>
              <option value="price_asc">Price Asc</option>
              <option value="price_desc">Price Desc</option>
            </select>
          </div>

          <div className={'h-9 w-px bg-beenition-white bg-opacity-30'} />

          {/*  Select   */}
          <div
            onMouseOver={() => setPopOver(true)}
            ref={anchorEl}
            className={'flex flex-row items-center gap-3'}
          >
            <p className={'text-beenition-white'}>
              <FilterAlt /> Filters <ArrowDropDownOutlined />
            </p>
          </div>
          <div className={'h-9 w-px bg-beenition-white bg-opacity-30'} />

          <Popover
            open={popOver}
            anchorEl={anchorEl.current}
            onClose={() => setPopOver(false)}
            anchorOrigin={{
              vertical: 'bottom',
              horizontal: 'center',
            }}
            transformOrigin={{
              vertical: 'top',
              horizontal: 'center',
            }}
          >
            <div className={'h-[50vh] w-[25vw] bg-beenition-white p-5'}>
              <div>
                <div className={'flex flex-col gap-5 p-3'}>
                  <p className={'text-2xl text-beenition-dark_blue'}>Tenure</p>
                  <div
                    className={'flex flex-row flex-wrap justify-around gap-3'}
                  >
                    <ToggleButton>Freehold</ToggleButton>
                    <ToggleButton>Share of Freehold</ToggleButton>
                    <ToggleButton>Leasehold</ToggleButton>
                  </div>
                </div>

                <p className={'text-2xl text-beenition-dark_blue'}>Features</p>
                <div
                  className={'flex flex-row flex-wrap justify-around gap-3 p-3'}
                >
                  <ToggleButton>Garden</ToggleButton>
                  <ToggleButton>Parking</ToggleButton>
                  <ToggleButton>Garage</ToggleButton>
                  <ToggleButton>Balcony</ToggleButton>
                  <ToggleButton>Fireplace</ToggleButton>
                  <ToggleButton>Wood Floors</ToggleButton>
                  <ToggleButton>Swimming Pool</ToggleButton>
                  <ToggleButton>Modern Kitchen</ToggleButton>
                  <ToggleButton>Modern Bathroom</ToggleButton>
                  <ToggleButton>En Suite</ToggleButton>
                </div>
                <p className={'text-2xl text-beenition-dark_blue'}>EPC</p>
                <EnergyChart />
                {/* Fixed bottom sticky   */}
              </div>

              <div
                className={
                  'sticky bottom-0 flex flex-row items-center justify-between border-t-2 bg-beenition-white p-3 align-middle'
                }
              >
                <p className={'text-beenition-black'}>Results: 120</p>
                <button
                  className={
                    'h-9 justify-center rounded-full bg-beenition-dark_blue px-3 text-center align-baseline text-beenition-white'
                  }
                >
                  Apply Filters
                </button>
              </div>
            </div>
          </Popover>
        </div>
      </div>
    </div>
  );
};

export default SearchWithFilter;
