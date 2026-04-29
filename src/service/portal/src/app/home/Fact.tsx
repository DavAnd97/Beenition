import * as d3 from 'd3';
import React, { useEffect, useState, useRef } from 'react';

interface FactCardProps {
  animation: boolean;
  animationDuration?: number;
  count: number;
  info?: string;
  title?: string;
}

export const Fact = ({
  animation,
  animationDuration = 1000,
  count,
  info,
  title,
}: FactCardProps) => {
  const [currentCount, setCurrentCount] = useState(0);
  const timerRef = useRef<d3.Timer | undefined>(undefined);

  useEffect(() => {
    if (animation && timerRef.current === undefined) {
      timerRef.current = d3.timer((elapsed) => {
        const progress = Math.min(elapsed / animationDuration, 1); // Ensure progress doesn't exceed 1
        const currentCount = Math.round(progress * count);
        setCurrentCount(currentCount);

        if (progress === 1 && timerRef.current) {
          timerRef.current.stop(); // Stop the timer when finished
        }
      });
    } else {
      setCurrentCount(count);
    }
    return () => {
      if (timerRef.current) {
        timerRef.current.stop();
      }
    };
  }, [animation, animationDuration, count]);

  return (
    <div className="p-6 text-beenition-black">
      <h3 className="text-left text-3xl font-bold">
        {currentCount.toLocaleString()}
      </h3>
      <p className="text-left text-base text-beenition-gray">{title}</p>
      <p className="text-left text-beenition-black">{info}</p>
    </div>
  );
};
