import React from 'react';
import { Box, Typography } from '@mui/material';
import {
  Timeline,
  TimelineItem,
  TimelineSeparator,
  TimelineConnector,
  TimelineContent,
  TimelineDot,
} from '@mui/lab';
import { LineChart, lineElementClasses } from '@mui/x-charts/LineChart';

// Timeline Data (Reversed to plot in chronological order)
const saleHistory = [
  {
    date: 'October 2006',
    price: 237000,
    increase: null,
    percent: null,
  },
  {
    date: 'May 2007',
    price: 340000,
    increase: '+£103,000',
    percent: '43%',
  },
  {
    date: 'September 2015',
    price: 523000,
    increase: '+£183,000',
    percent: '54%',
  },
];

// Extracting data for the chart
const chartData = saleHistory.map((item) => item.price);
const chartLabels = saleHistory.map((item) => item.date);

const PropertyHistoryTimeline = () => {
  return (
    <div className="flex flex-row">
      {/* Timeline Section */}
      <div className="flex w-full flex-1">
        <Timeline
          sx={{
            padding: 0,
            '& .MuiTimelineItem-root:before': {
              flex: 0, // Removes the default space before each timeline item
            },
          }}
        >
          {saleHistory.map((item, index) => (
            <TimelineItem key={index}>
              <TimelineSeparator>
                <TimelineDot className="rounded-full bg-beenition-dark_blue p-3 text-center align-middle text-3xl text-beenition-white">
                  <Typography variant="body2" className="text-beenition-white">
                    Sold
                  </Typography>
                </TimelineDot>
                {index < saleHistory.length - 1 && <TimelineConnector />}
              </TimelineSeparator>
              <TimelineContent>
                <Box className="flex flex-row gap-3 p-3">
                  {/* Date */}
                  <Typography
                    variant="body1"
                    className="text-beenition-dark_blue"
                  >
                    {item.date}
                  </Typography>

                  {/* Price */}
                  <Typography variant="body1" className="text-beenition-gray">
                    £{item.price.toLocaleString()}
                  </Typography>

                  {/* Increase Details (if available) */}
                  {item.increase && (
                    <Typography
                      variant="body1"
                      className="text-beenition-green"
                    >
                      {`${item.increase} (${item.percent})`}
                    </Typography>
                  )}
                </Box>
              </TimelineContent>
            </TimelineItem>
          ))}
        </Timeline>
      </div>

      {/* Line Chart Section */}
      <div className="flex w-full flex-1">
        <LineChart
          className={'h-full w-full'}
          colors={['#07042E']}
          series={[{ data: chartData, area: true }]}
          xAxis={[{ scaleType: 'point', data: chartLabels }]}
          sx={{
            [`& .${lineElementClasses.root}`]: {
              display: 'none', // Hides line elements if only area is needed
            },
          }}
        />
      </div>
    </div>
  );
};

export default PropertyHistoryTimeline;
