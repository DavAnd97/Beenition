import React, { useState } from 'react';

interface FilterSectionProps {
  children: React.ReactNode;
  title: string;
  include: boolean;
}

const FilterSection = ({ children, title, include }: FilterSectionProps) => {
  const [isInclude, setIsInclude] = useState(include);

  const disabled_class =
    'border-beenition-black border-2 bg-beenition-white h-10 p-2 text-beenition-black text-sm';
  const enabled_class =
    'bg-beenition-green border-2 h-10  border-beenition-black p-2 text-white text-sm';

  const flipInclude = () => {
    setIsInclude((isInclude) => !isInclude);
  };

  return (
    <>
      <div className="flex flex-row items-center justify-between">
        <p className="text-md text-beenition-black">{title}</p>
        {/* Show Include exclude button */}
        <div className="flex flex-row">
          <button
            className={isInclude ? enabled_class : disabled_class}
            onClick={flipInclude}
            disabled={isInclude}
          >
            Include
          </button>
          <button
            className={!isInclude ? enabled_class : disabled_class}
            onClick={flipInclude}
            disabled={!isInclude}
          >
            Exclude
          </button>
        </div>
      </div>
      {isInclude ? children : <></>}
    </>
  );
};

export default FilterSection;
