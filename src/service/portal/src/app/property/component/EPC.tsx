interface EPCColourRating {
  colour: string;
  rating: string;
}

const epc_ratings: EPCColourRating[] = [
  { colour: '#007F3E', rating: 'A' },
  { colour: '#35AA4E', rating: 'B' },
  { colour: '#A2C95F', rating: 'C' },
  { colour: '#F4E400', rating: 'D' },
  { colour: '#FFB600', rating: 'E' },
  { colour: '#FF7E00', rating: 'F' },
  { colour: '#E31C3D', rating: 'G' },
];

interface EPCRatingProps {
  rating: string;
  number?: number;
}

const EPCRating = ({ rating, number }: EPCRatingProps) => {
  const epc = epc_ratings.find((epc) => epc.rating === rating);
  return (
    // Show a bar with the number filled in
    <div
      className="flex h-10 w-full flex-row rounded-2xl text-beenition-white"
      style={{ backgroundColor: epc?.colour }}
    >
      <div className="flex w-full flex-row items-center justify-between p-3">
        <p className="flex-1 text-2xl">{rating}</p>
        <p className="flex-1 text-sm">{number}</p>
      </div>
    </div>
  );
};

export { EPCRating, epc_ratings };
