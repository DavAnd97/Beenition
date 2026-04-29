interface ContainerProps
  extends React.DetailedHTMLProps<
    React.HTMLAttributes<HTMLDivElement>,
    HTMLDivElement
  > {
  children?: React.ReactNode;
  className?: string;
}

const Container = (props: ContainerProps) => {
  return (
    <div
      {...props}
      className={`py-3 sm:px-5 md:px-32 2xl:px-48 ${props.className}`}
    />
  );
};

export default Container;
