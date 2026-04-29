'use client';
import { createClient } from '@hey-api/client-fetch';

{
  /* eslint-disable jsx-a11y/click-events-have-key-events */
}
{
  /* eslint-disable jsx-a11y/no-noninteractive-element-interactions */
}

import React, { useEffect } from 'react';
import { notFound, useRouter } from 'next/navigation';
import Loading from '@/app/component/Loading';
import ArrowBackIcon from '@mui/icons-material/ArrowBack';
import Image from 'next/image';
import client from '@/app/client';
import { getSearchV1GetGet, GetSearchV1GetGetResponse } from '@/app/api';

interface PropertyPageProps {
  params: Promise<{
    id: string;
  }>;
}

const GalleryPage = ({ params }: PropertyPageProps) => {
  const [property, setProperty] = React.useState<
    GetSearchV1GetGetResponse | undefined
  >();
  const [loading, setLoading] = React.useState(true);
  const router = useRouter();

  useEffect(() => {
    const fetchProperty = async () => {
      const property = await params;

      const data = await getSearchV1GetGet({
        client: client,
        query: { id: decodeURIComponent(property.id) },
      });
      setProperty(data?.data);
      setLoading(false);
    };
    fetchProperty().catch(console.error);
  }, [params]);

  if (loading) {
    return <Loading />;
  } else if (!property) {
    return notFound();
  }

  return (
    <div>
      {/* Back Arrow */}
      {/* eslint-disable-next-line jsx-a11y/click-events-have-key-events */}
      <div
        className="flex cursor-pointer items-center"
        onClick={() => router.back()}
      >
        <ArrowBackIcon className="mr-2 text-beenition-green" />
      </div>

      <div className="grid w-full grid-cols-2 gap-5">
        {property.images.map((image, index) => (
          <Image
            src={image}
            key={index}
            alt="Property Main"
            width={600}
            height={400}
            className="h-full w-full rounded-lg object-cover"
          />
        ))}
      </div>
    </div>
  );
};

export default GalleryPage;
