import Search from '@/app/component/Search';
import { Skeleton } from '@mui/material';

const Loading = () => {
  // Show a loading spinner
  return (
    <div className="flex flex-1 flex-col bg-beenition-white">
      <div className="flex flex-1 flex-row gap-3 px-40">
        <Skeleton
          variant="rectangular"
          style={{ height: 'auto' }}
          className="flex-1"
        />
        <Skeleton
          variant="rectangular"
          style={{ height: 'auto' }}
          className="h-max w-full flex-[2]"
        />
      </div>
    </div>
  );
};

export default Loading;
