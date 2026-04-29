import * as d3 from 'd3';
import React, { useEffect, useRef } from 'react';

interface PieChartProps {
  data: { label: string; value: number }[];
  width: number;
  height: number;
  animationDuration?: number;
  title?: string;
  description?: string;
}

export const PieChart = ({
  data,
  width,
  height,
  animationDuration = 1000,
  title = 'Donut Chart',
  description = 'This is a donut chart displaying data values.',
}: PieChartProps) => {
  const svgRef = useRef<SVGSVGElement | null>(null);

  useEffect(() => {
    const radius = Math.min(width - 30, height) / 2;
    const initialInnerRadius = 0;
    const targetInnerRadius = radius * 0.5;

    const svg = d3
      .select(svgRef.current)
      .attr('width', width)
      .attr('height', height)
      .attr('role', 'img')
      .attr('aria-labelledby', 'chartTitle chartDesc')
      .selectAll('g')
      .data([null])
      .join('g')
      .attr('transform', `translate(${width / 2}, ${height / 2})`);

    // Pie and arc generators
    const pie = d3
      .pie<{ label: string; value: number }>()
      .value((d) => d.value);
    const arc = d3
      .arc<d3.PieArcDatum<{ label: string; value: number }>>()
      .innerRadius(initialInnerRadius)
      .outerRadius(radius);

    // Color scale
    const color = d3.scaleOrdinal(d3.schemeCategory10);

    // Tooltip setup
    const tooltip = d3
      .select('body')
      .append('div')
      .attr('class', 'tooltip')
      .style('position', 'absolute')
      .style('background', '#fff')
      .style('padding', '8px')
      .style('border', '1px solid #ccc')
      .style('border-radius', '4px')
      .style('pointer-events', 'none')
      .style('color', '#000')
      .style('opacity', 0);

    // Draw the arcs
    const arcs = svg
      .selectAll('path')
      .data(pie(data))
      .join('path')
      .attr('fill', (d, i) => color(i.toString()))
      .attr('d', arc)
      .each(function (d) {
        this._current = d;
      })
      .on(
        'mouseover',
        function (
          event: MouseEvent,
          d: d3.PieArcDatum<{ label: string; value: number }>,
        ) {
          tooltip
            .style('opacity', 1)
            .html(`<strong>${d.data.label}:</strong> ${d.data.value}`)
            .style('left', `${event.pageX + 10}px`)
            .style('top', `${event.pageY}px`);
          d3.select(this).attr('stroke', '#000').attr('stroke-width', 1.5);
        },
      )
      .on('mouseout', function () {
        tooltip.style('opacity', 0);
        d3.select(this).attr('stroke', null);
      });

    // Animate donut segments
    arcs
      .transition()
      .duration(animationDuration)
      .attrTween('d', function (d) {
        const interpolate = d3.interpolate(this._current, d);
        this._current = interpolate(0);
        return (t) =>
          arc.innerRadius(
            initialInnerRadius + t * (targetInnerRadius - initialInnerRadius),
          )(interpolate(t))!;
      });

    // Draw color-coded legend
    const legend = svg
      .append('g')
      .attr('transform', `translate(${radius + 5}, ${-radius})`)
      .selectAll('.legend-item')
      .data(data)
      .enter()
      .append('g')
      .attr('class', 'legend-item')
      .attr('transform', (d, i) => `translate(0, ${i * 20})`);

    legend
      .append('rect')
      .attr('width', 12)
      .attr('height', 12)
      .attr('fill', (d, i) => color(i.toString()));

    legend
      .append('text')
      .attr('x', 20)
      .attr('y', 10)
      .text((d) => d.label)
      .style('font-size', '12px')
      .attr('alignment-baseline', 'middle');

    // Cleanup on unmount
    return () => {
      svg.selectAll('*').remove();
      tooltip.remove();
    };
  }, [data, width, height, animationDuration, title, description]);

  return (
    <div className="h-full w-full">
      <svg ref={svgRef} />
      <p id="chartTitle" className="text-left text-base text-gray-700">
        {title}
      </p>
      <p id="chartDesc" className="text-left text-gray-500">
        {description}
      </p>
    </div>
  );
};
