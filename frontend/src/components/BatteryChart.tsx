import { Line } from '@ant-design/charts';
import type { BatteryPoint } from '../types';

interface Props {
  robotId: string;
  data: BatteryPoint[];
}

export default function BatteryChart({ robotId, data }: Props) {
  const config = {
    data,
    xField: 'time',
    yField: 'battery',
    smooth: true,
    height: 220,
    yAxis: {
      min: 0,
      max: 100,
      title: { text: 'Батарея %' },
    },
    xAxis: {
      label: {
        autoRotate: true,
        autoHide: true,
      },
    },
    color: '#1677ff',
    annotations: [
      {
        type: 'line' as const,
        start: ['min', 10] as [string, number],
        end: ['max', 10] as [string, number],
        style: { stroke: '#ff4d4f', lineWidth: 1.5, lineDash: [4, 4] },
        text: {
          content: '10% критический уровень',
          position: 'right' as const,
          style: { fill: '#ff4d4f', fontSize: 11 },
          offsetY: -6,
        },
      },
    ],
    tooltip: {
      formatter: (d: Record<string, unknown>) => ({ 
        name: 'Battery', 
        value: `${(d.battery as number).toFixed(1)}%` 
      }),
    },
  };

  return (
    <div>
      <div style={{ marginBottom: 8, fontWeight: 500 }}>{robotId}</div>
      <Line {...config} />
    </div>
  );
};
