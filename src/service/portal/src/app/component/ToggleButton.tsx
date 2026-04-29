import { Button } from '@mui/material';
import React from 'react';
import { ExtendButtonBase } from '@mui/material/ButtonBase';
import { ButtonTypeMap } from '@mui/material/Button/Button';

interface ToggleButtonProps extends ExtendButtonBase<ButtonTypeMap> {
  children: React.ReactNode | string;
}

const ToggleButton = (props: ToggleButtonProps) => {
  const [toggled, setToggled] = React.useState(true);
  return (
    <Button
      {...props}
      variant={toggled ? 'contained' : 'outlined'}
      onClick={() => setToggled(!toggled)}
    >
      {props.children}
    </Button>
  );
};

export default ToggleButton;
