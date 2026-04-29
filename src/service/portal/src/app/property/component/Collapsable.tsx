import { useEffect, useState } from 'react';
import { ArrowDropDown, ArrowRight } from '@mui/icons-material';
import { motion } from 'framer-motion';

interface CollapsableProps {
  children: React.ReactNode;
  title: string;
  tldrInfo?: React.ReactNode;
  isCollapsed?: boolean | undefined;
  setIsCollapsed?: (isCollapsed: boolean) => void;
  className?: string;
}

const Collapsable = (collapseProps: CollapsableProps) => {
  const [isCollapsed, setIsCollapsed] = useState<boolean>(
    collapseProps.isCollapsed ?? true,
  );

  useEffect(() => {
    if (collapseProps.setIsCollapsed) {
      collapseProps.setIsCollapsed(isCollapsed);
    }
  }, [isCollapsed, collapseProps.setIsCollapsed]);

  return (
    <div
      className={`flex w-full flex-col gap-2 rounded bg-beenition-light_gray p-3 text-beenition-dark_blue shadow-md ${collapseProps.className}`}
    >
      {/* Header Section */}
      <div className="flex flex-row items-center justify-between gap-2">
        <button
          className="whitespace-nowrap"
          onClick={() => setIsCollapsed(!isCollapsed)}
        >
          {isCollapsed ? (
            <>
              <ArrowRight fontSize={'large'} />
            </>
          ) : (
            <>
              <ArrowDropDown fontSize={'large'} />
            </>
          )}
        </button>
        <p className="w-full flex-1 text-sm font-semibold uppercase">
          {collapseProps.title}
        </p>
        <div className={'w-full flex-[4]'}>
          {isCollapsed ? collapseProps.tldrInfo : <></>}
        </div>
      </div>

      {/* Animated Content */}
      <motion.div
        initial={false}
        animate={{
          height: isCollapsed ? 0 : 'auto',
          opacity: isCollapsed ? 0 : 1,
        }}
        transition={{
          height: { duration: 0.4, ease: 'easeInOut' },
          opacity: { duration: 0.3, ease: 'easeInOut' },
        }}
        style={{
          overflow: 'hidden', // Prevent overflow during closing animation
        }}
      >
        <div style={{ padding: '8px' }}>{collapseProps.children}</div>
      </motion.div>
    </div>
  );
};

export default Collapsable;
