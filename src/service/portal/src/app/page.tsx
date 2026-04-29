'use client';

import React, { useEffect } from 'react';

import { useRouter } from 'next/navigation';
import { LogoGallery } from '@/app/home/LogoGallery';
import Property from '@/app/component/Property';
import Search from '@/app/component/Search';
import Container from '@/app/component/Container';
import client from '@/app/client';
import { listDataSearchV1ListGet, SearchResult } from '@/app/api';
import { DateTime } from 'luxon';

export default function Home() {
  const router = useRouter();
  const [data, setData] = React.useState<SearchResult[] | undefined>();

  useEffect(() => {
    const fetchData = async () => {
      const data = await listDataSearchV1ListGet({ client: client });
      setData(data.data);
    };
    fetchData().catch(console.error);
  }, []);

  const properties: React.ReactNode[] = [];
  data?.forEach((house) => {
    const houseCreatedAt = DateTime.fromISO(house.house.created_at)
      .toUTC()
      .toRelative({ base: DateTime.utc() });

    properties.push(
      <Property
        images={house.images}
        price={`£${house.house.price?.toLocaleString()}`}
        priceType={house.house.transaction_type}
        address={`${house.house.address.street} ${house.house.address.town_city ? house.house.address.town_city : ''} ${house.house.address.postcode}`}
        logoUrl={house?.agent_logo || ''}
        bedrooms={house.house.bedrooms || 0}
        bathrooms={house.house.bathrooms || 0}
        addedTime={houseCreatedAt || ''}
        onCall={() => {
          window.open(`tel:${house.agent?.phone_contact}`);
        }}
        onSave={() => {
          // Show popup saying not available yet
        }}
        onView={() => {
          router.push(`/property/${house.house.id.value}`);
        }}
      />,
    );
  });
  return (
    <>
      <header>
        <Search />
      </header>

      <Container className="my-10 bg-beenition-dark_blue">
        <p className="text-center text-base font-bold uppercase text-beenition-white">
          Our data partners
        </p>
        <LogoGallery />
      </Container>
      {/*  Recent Props*/}
      <Container>
        <p className={'my-10 text-3xl text-beenition-dark_blue'}>
          Properties on the market for sale
        </p>
        <div className={'flex flex-row gap-5 overflow-auto'}>{properties}</div>
      </Container>
    </>
  );
}
