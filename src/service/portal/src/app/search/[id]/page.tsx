'use client';
import React, { useState, useEffect } from 'react';
import { notFound, useRouter } from 'next/navigation';
import { DateTime } from 'luxon';
import Loading from '@/app/component/Loading';
import Property from '@/app/component/Property';
import Container from '@/app/component/Container';
import ArrowBackIcon from '@mui/icons-material/ArrowBack';
import client from '@/app/client';
import { SearchResult, searchSearchV1SearchPost } from '@/app/api';
interface SearchPageProps {
  params: Promise<{
    id: string;
  }>;
}

const SearchPage = ({ params }: SearchPageProps) => {
  const [search, setSearch] = useState(true);
  const [property, setProperty] = useState<string | undefined>();
  const [data, setData] = useState<SearchResult[]>();
  const router = useRouter();
  useEffect(() => {
    const fetchProperty = async () => {
      const property = await params;
      setProperty(decodeURIComponent(property.id));
    };
    fetchProperty().catch(console.error);
  }, [params]);

  useEffect(() => {
    const fetchData = async () => {
      if (!property) {
        return;
      }
      const data = await searchSearchV1SearchPost({
        client: client,
        body: {
          query: property,
          sort_by: 'most_relevant',
          epc_rating: [],
          transaction_type: 'sale',
        },
      });
      setData(data.data);
    };
    setSearch(false);
    if (property) {
      fetchData().catch(console.error);
    }
  }, [property]);

  if (search || !data) {
    return <Loading />;
  } else if (!property) {
    // Return a 404 page
    return notFound();
  }

  const properties = [];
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
        logoUrl={house.agent_logo}
        bedrooms={house.house.bedrooms || 0}
        bathrooms={house.house.bathrooms || 0}
        addedTime={houseCreatedAt || ''}
        onCall={() => {
          window.open(`tel:${house.agent.phone_contact}`);
        }}
        onSave={() => {
          // SHow popup saying not available yet
        }}
        onView={() => {
          router.push(`/property/${house.house.id.value}`);
        }}
      />,
    );
  });

  return (
    <Container className="flex flex-1 flex-col bg-beenition-white">
      <div className="flex flex-1 flex-row py-3 sm:px-5 md:px-8 2xl:px-12">
        <div className="bg-primary flex w-full flex-1 flex-col gap-5">
          <p className="my-5 flex flex-row text-sm uppercase text-beenition-gray">
            <div
              className="flex cursor-pointer items-center"
              onClick={() => router.back()}
            >
              <ArrowBackIcon className="mr-2 text-beenition-green" />
            </div>
            120 Results
          </p>

          <div className={'flex flex-row flex-wrap items-center gap-5'}>
            {properties}
          </div>
        </div>
      </div>
    </Container>
  );
};

export default SearchPage;
