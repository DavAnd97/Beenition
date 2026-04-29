import React, { useRef, useEffect, useState, useMemo } from 'react';
import * as d3 from 'd3';
import { Input, InputAdornment } from '@mui/material';

interface SliderWithBarChartProps {
  data: number[];
  initialPrice?: number;
  showBarChart?: boolean;
  width?: number;
  height?: number;
  numBins?: number;
  unit?: string;
}

const SliderWithBarChart: React.FC<SliderWithBarChartProps> = ({
  data = [],
  initialPrice = 0,
  showBarChart = false,
  width = 250,
  height = 25,
  numBins = 4,
  unit = '',
}) => {
  const svgRef = useRef<SVGSVGElement | null>(null);

  const sortedData = useMemo(() => data.sort((a, b) => a - b), [data]);
  const minPrice = sortedData[0] || 0;
  const maxPrice = sortedData[sortedData.length - 1] || 0;
  const [min, setMin] = useState(Math.max(minPrice, initialPrice));
  const [max, setMax] = useState(maxPrice);

  useEffect(() => {
    if (!showBarChart || !svgRef.current) {
      return;
    }

    const svg = d3.select(svgRef.current);
    const width = parseInt(svg.attr('width') || '250');
    const height = parseInt(svg.attr('height') || '25');

    // Bucket the data into bins
    const histogram = d3
      .bin<number, number>()
      .domain([minPrice, maxPrice])
      .thresholds(numBins);

    const bins = histogram(data);

    const x = d3.scaleLinear().domain([minPrice, maxPrice]).range([0, width]);

    const y = d3
      .scaleLinear()
      .domain([0, d3.max(bins, (d) => d.length) || 1])
      .range([height, 0]);

    const barWidth = width / bins.length;

    const highlighted_bins = bins.filter(
      (bin) =>
        bin.x0 !== undefined &&
        bin.x1 !== undefined &&
        bin.x0 >= min &&
        bin.x1 <= max,
    );

    svg
      .selectAll('rect')
      .data(bins)
      .join('rect')
      .attr('x', (d) => x(d.x0 || 0) + 1)
      .attr('width', barWidth - 1)
      .attr('y', (d) => y(d.length))
      .attr('height', (d) => y(0) - y(d.length))
      .attr('fill', 'rgba(0, 0, 0, 0.1)');

    svg
      .selectAll('rect.highlight')
      .data(highlighted_bins)
      .join('rect')
      .attr('x', (d) => x(d.x0 || 0) + 1)
      .attr('width', barWidth - 1)
      .attr('y', (d) => y(d.length))
      .attr('height', (d) => y(0) - y(d.length))
      .attr('fill', 'rgba(0, 0, 0, 0.2)')
      .attr('class', 'highlight');

    return () => {
      svg.selectAll('*').remove();
    };
  }, [data, minPrice, maxPrice, min, max, numBins, showBarChart]);

  const smallestMin = (value: string) =>
    Math.min(Math.max(minPrice, Number(value)), maxPrice - 1);
  const largestMax = (value: string) =>
    Math.max(min + 1, Math.min(maxPrice, Number(value)));

  return (
    <div style={{ width }}>
      <p className="text-lg text-beenition-black">Number of students</p>
      {showBarChart ? (
        <svg ref={svgRef} width={width} height={height}></svg>
      ) : null}
      <div className="flex flex-row gap-2">
        <Input
          className="flex-1"
          endAdornment={<InputAdornment position="end">{unit}</InputAdornment>}
          type="number"
          placeholder="Min Value"
          value={min.toLocaleString()}
          onChange={(e) => setMin(smallestMin(e.target.value))}
        />

        <Input
          className="flex-1"
          type="number"
          placeholder="Max Value"
          endAdornment={<InputAdornment position="end">{unit}</InputAdornment>}
          value={max}
          onChange={(e) => setMax(largestMax(e.target.value))}
        />
      </div>
    </div>
  );
};

export default SliderWithBarChart;
