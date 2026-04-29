'use client';
import { motion, useMotionValue, useTransform, animate } from 'framer-motion';
import { useEffect } from 'react';
import CursorBlinker from '@/app/component/CursorBlinker';

export interface IRedoAnimTextProps {
  delay: number;
}

export default function RedoAnimText({ delay }: IRedoAnimTextProps) {
  const textIndex = useMotionValue(0);
  const texts = [
    'for any location 🌍',
    'for any budget 💰',
    'for your next project 🚧',
    'near the the beach 🏖️',
    'in the city 🏙️',
    'near the best schools 🎒',
    'with a pool 👙',
    'with a garden 🐌',
    'perfect for a family 🧒🏻',
    'with a view ⛰️',
    'near the best coffee shops ☕',
    'with a roof terrace ☀️ ',
  ];

  const baseText = useTransform(textIndex, (latest) => texts[latest] || '');
  const count = useMotionValue(0);
  const rounded = useTransform(count, (latest) => Math.round(latest));
  const displayText = useTransform(rounded, (latest) =>
    baseText.get().slice(0, latest),
  );
  const updatedThisRound = useMotionValue(true);

  useEffect(() => {
    animate(count, 60, {
      type: 'tween',
      delay: delay,
      duration: 1,
      ease: 'easeIn',
      repeat: Infinity,
      repeatType: 'reverse',
      repeatDelay: 1,
      onUpdate(latest) {
        if (updatedThisRound.get() === true && latest > 0) {
          updatedThisRound.set(false);
        } else if (updatedThisRound.get() === false && latest === 0) {
          if (textIndex.get() === texts.length - 1) {
            textIndex.set(0);
          } else {
            textIndex.set(textIndex.get() + 1);
          }
          updatedThisRound.set(true);
          updatedThisRound.set(true);
        }
      },
    });
    return () => {
      count.stop();
      textIndex.stop();
      updatedThisRound.stop();
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return (
    <>
      <motion.span className="inline">{displayText}</motion.span>
    </>
  );
}
