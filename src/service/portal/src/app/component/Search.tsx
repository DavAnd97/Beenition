'use client';
import React, { useEffect, useRef, useState } from 'react';
import { useRouter, useSearchParams } from 'next/navigation';
import { HouseOutlined } from '@mui/icons-material';
import RedoAnimText from '@/app/component/AnimText';
import { APIProvider, useMapsLibrary } from '@vis.gl/react-google-maps';
import { SearchSchema, TransactionType } from '@/app/api';
import useCreateSearchParamURL from '@/app/hook/useCreateSearchParamURL';

interface SearchProps {
  enableAnimation?: boolean;
}

const Search = ({ enableAnimation = false }: SearchProps) => {
  const router = useRouter();
  const searchInput = useRef<HTMLInputElement | HTMLTextAreaElement>(null);
  const [aiSearch, setAiSearch] = useState(false);

  const places = useMapsLibrary('places');

  useEffect(() => {
    if (!places || !searchInput.current) return;

    const options = {
      fields: ['geometry', 'name', 'formatted_address'],
      componentRestrictions: { country: 'gb' },
    };

    new places.Autocomplete(searchInput?.current as HTMLInputElement, options);
  }, [places, searchInput]);

  const urlMaker = useCreateSearchParamURL();

  const navigateToHome = () => router.push('/');
  const search = (transaction_type: TransactionType) => {
    const url = urlMaker({
      query: searchInput.current?.value || '',
      sort_by: 'most_relevant',
      epc_rating: [],
      transaction_type: transaction_type,
    });
    router.push(url);
    return;
  };

  const onEnter = (e: React.KeyboardEventHandler<HTMLTextAreaElement>) =>
    e.key === 'Enter' && search('sale');

  return (
    <div className="relative bg-beenition-light_gray px-4 py-5 text-beenition-dark_blue md:px-32 2xl:px-48">
      {/* Header Section */}
      <div className="flex items-center justify-between">
        <div className={'flex flex-row gap-1'}>
          <HouseOutlined />
          {/* eslint-disable-next-line jsx-a11y/click-events-have-key-events,jsx-a11y/no-noninteractive-element-interactions */}
          <p
            className="cursor-pointer text-xl font-semibold"
            onClick={navigateToHome}
          >
            Beenition
          </p>
        </div>

        {/* Desktop Navigation */}
        <div className="hidden gap-10 align-middle md:flex">
          <p className="cursor-pointer text-xl hover:underline">
            My Collection
          </p>
          <p className="cursor-pointer text-xl hover:underline">Call Us</p>
          <button className="cursor-pointer rounded-lg bg-beenition-dark_blue px-4 py-2 text-xl text-beenition-white">
            Login
          </button>
        </div>
      </div>

      {/* Mobile Tab Navigation */}
      <div className="fixed bottom-0 left-0 w-full border-t border-beenition-gray bg-beenition-light_gray md:hidden">
        <div className="flex justify-around py-3">
          <div
            className="flex cursor-pointer flex-col items-center text-beenition-dark_blue"
            onClick={navigateToHome}
          >
            <svg
              xmlns="http://www.w3.org/2000/svg"
              className="h-6 w-6"
              fill="none"
              viewBox="0 0 24 24"
              stroke="currentColor"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M3 12l9-9m0 0l9 9m-9-9v18"
              />
            </svg>
            <span className="text-sm">Home</span>
          </div>
          <div className="flex cursor-pointer flex-col items-center text-beenition-dark_blue">
            <svg
              xmlns="http://www.w3.org/2000/svg"
              className="h-6 w-6"
              fill="none"
              viewBox="0 0 24 24"
              stroke="currentColor"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M16 17l-4-4m0 0l-4-4m4 4h12"
              />
            </svg>
            <span className="text-sm">Collection</span>
          </div>
          <div className="flex cursor-pointer flex-col items-center text-beenition-dark_blue">
            <svg
              xmlns="http://www.w3.org/2000/svg"
              className="h-6 w-6"
              fill="none"
              viewBox="0 0 24 24"
              stroke="currentColor"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M15 17h5l-1.405-1.405A2.032 2.032 0 0118 14.4V11a6 6 0 10-12 0v3.4c0 .298-.082.58-.236.833L4 17h5m6 0v1a3 3 0 11-6 0v-1m6 0H9"
              />
            </svg>
            <span className="text-sm">Call Us</span>
          </div>
          <div className="flex cursor-pointer flex-col items-center text-beenition-dark_blue">
            <svg
              xmlns="http://www.w3.org/2000/svg"
              className="h-6 w-6"
              fill="none"
              viewBox="0 0 24 24"
              stroke="currentColor"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M5.121 18.364a8 8 0 1113.757 0M15 11a4 4 0 10-6 0"
              />
            </svg>
            <span className="text-sm">Login</span>
          </div>
        </div>
      </div>
      {enableAnimation && (
        <p className={'my-10 text-3xl text-beenition-dark_blue'}>
          Search <RedoAnimText delay={1} />
        </p>
      )}

      {/* Search Section */}
      <div className={'mt-5 flex flex-col'}>
        <div className={'flex flex-row'}>
          <button
            onClick={() => setAiSearch(false)}
            className={` ${aiSearch ? 'bg-beenition-gray' : 'bg-beenition-dark_blue'} px-10 py-2 text-white`}
          >
            Search
          </button>
          <button
            onClick={() => setAiSearch(true)}
            className={` ${!aiSearch ? 'bg-beenition-gray' : 'bg-beenition-dark_blue'} px-10 py-2 text-white`}
          >
            AI Search (Beta)
          </button>
        </div>

        <div className="flex flex-col flex-wrap justify-between gap-5 bg-beenition-dark_blue px-5 py-5">
          <p className={'text-2xl text-beenition-white'}>
            Search for properties to sale and rent{' '}
          </p>
          <div className={'flex flex-row flex-wrap gap-x-10'}>
            <div className="flex flex-[4] items-center rounded-full border border-beenition-black bg-beenition-white">
              {!aiSearch ? (
                <input
                  ref={searchInput}
                  type="text"
                  placeholder={'e.g. Bath Road, London'}
                  className={`flex-grow px-6 py-2 text-gray-700 outline-none`}
                />
              ) : (
                <textarea
                  ref={searchInput}
                  type="text"
                  placeholder={
                    aiSearch
                      ? 'Tell me what you want and I will do my best to find it'
                      : 'e.g. Bath Road, London'
                  }
                  className={`flex-grow px-6 py-2 text-gray-700 outline-none ${aiSearch ? 'h-32' : 'h-8 rounded-full'}`}
                  onKeyDown={onEnter}
                />
              )}
            </div>
            {!aiSearch ? (
              <>
                <button
                  className="rounded-full bg-green-500 px-10 py-2 text-beenition-dark_blue"
                  onClick={() => search('sale')}
                >
                  Buy
                </button>
                <button
                  className="rounded-full bg-green-500 px-10 py-2 text-beenition-dark_blue"
                  onClick={() => search('rent')}
                >
                  Rent
                </button>
              </>
            ) : (
              <button
                className="bg-green-500 px-10 py-2 text-beenition-dark_blue"
                onClick={() => search('sale')}
              >
                Search
              </button>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

const WrapperSearch = () => {
  return (
    <APIProvider apiKey={'AIzaSyDaSazZZPbidUh7MGidpUNrjjj-zGBKShU'}>
      <Search enableAnimation />
    </APIProvider>
  );
};

export default WrapperSearch;
