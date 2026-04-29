type Score = {
  name: string;
  value: number | string;
  max?: number | string;
  postfix?: string;
  icon?: React.ReactNode;
};

const ScoreDisplay = ({
  score,
  className = '',
}: {
  score: Score;
  className?: string;
}) => (
  <div key={score.name} className={`flex flex-col items-start ${className}`}>
    <div className="flex flex-row items-end justify-between gap-2 text-beenition-black">
      {score.icon}
      <p className="mt-1 text-xl text-gray-600">{score.value}</p>
      {score.max && (
        <p className="mt-1 whitespace-nowrap text-sm text-gray-600">
          /{score.max}
        </p>
      )}
      {score.postfix && (
        <p className="mt-1 whitespace-nowrap pl-2 text-sm text-gray-600">
          {score.postfix}
        </p>
      )}
    </div>
    <p className="mt-1 whitespace-nowrap text-xs font-bold uppercase text-gray-600">
      {score.name}
    </p>
  </div>
);

// Scores Component
const Scores = ({ scores }: { scores?: Score[] }) => (
  <div className="flex flex-row items-center gap-5">
    {scores?.map((score) => <ScoreDisplay key={score.name} score={score} />)}
  </div>
);

export { Scores, ScoreDisplay };
