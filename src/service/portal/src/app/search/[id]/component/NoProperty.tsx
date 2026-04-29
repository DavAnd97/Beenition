interface NoPropertyProps {
  message?: string;
}

const NoProperty = ({
  message = 'There are no properties matching your search, so we are showing you some historic transactions that happened in that area.',
}: NoPropertyProps) => {
  return (
    <div className="flex w-full flex-row gap-4 rounded-lg bg-white p-5 align-middle shadow-md">
      <p className="text-center text-2xl text-beenition-black">{message}</p>
    </div>
  );
};

export default NoProperty;
