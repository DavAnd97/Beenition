import React from 'react';
import { SearchSchema } from '@/app/api';
import { useSearchParams } from 'next/navigation';
import { SEARCH_PARAM_KEY } from '@/app/const';

const useCreateSearchParamURL = (): ((schema: SearchSchema) => string) => {
  const searchParams = useSearchParams();

  return React.useCallback(
    (schema: SearchSchema) => {
      const params = new URLSearchParams(searchParams.toString());
      params.set(SEARCH_PARAM_KEY, JSON.stringify(schema));

      return `/search?${params.toString()}`;
    },
    [searchParams],
  );
};

export default useCreateSearchParamURL;
