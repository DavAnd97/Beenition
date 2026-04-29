import { SearchSchema } from '@/app/api';
import { useEffect, useState } from 'react';
import { useSearchParams } from 'next/navigation';
import { SEARCH_PARAM_KEY } from '@/app/const';

const useGetSearchParam = (): SearchSchema | null => {
  const [searchParam, setSearchParam] = useState<SearchSchema | null>(null);
  const searchParams = useSearchParams();
  const params = searchParams.get(SEARCH_PARAM_KEY);

  useEffect(() => {
    if (params) {
      // Verify that the params are valid JSON
      try {
        setSearchParam(JSON.parse(params)); // eslint-disable-line
      } catch (e) {
        console.error(e);
      }
      // TODO: verify valid SearchSchema
    }
  }, [params]);

  return searchParam;
};

export default useGetSearchParam;
