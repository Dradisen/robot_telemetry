import { useState, useMemo } from 'react';
import {
  Layout,
  Table,
  Tag,
  Progress,
  Typography,
  Card,
  Drawer,
} from 'antd';
import type { ColumnsType } from 'antd/es/table';
import { WarningOutlined } from '@ant-design/icons';
import { useTelemetry } from '../context/TelemetryContext';
import { useTelemetryWebSocket } from '../hooks/useWebSocket';
import { useAlertWebSocket } from '../hooks/useAlertWebSocket';
import { usePingPong } from '../hooks/usePingPong';
import BatteryChart from './BatteryChart';
import AlertsPanel from './AlertsPanel';
import type { RobotState } from '../types';
import { PING_STATUS_COLOR, STATUS_COLORS, VERBOSE_TEXT_STATUS } from '../enums';

const { Header, Sider, Content } = Layout;
const { Title, Text } = Typography;


const columns: ColumnsType<RobotState> = [
  {
    title: 'ID Робота',
    dataIndex: 'robot_id',
    key: 'robot_id',
    sorter: (a: RobotState, b: RobotState) => a.robot_id.localeCompare(b.robot_id),
    render: (id: string) => <Text strong>{id}</Text>,
  },
  {
    title: 'Статус',
    dataIndex: 'status',
    key: 'status',
    render: (status: string) => (
      <Tag color={STATUS_COLORS[status] ?? 'default'}>{VERBOSE_TEXT_STATUS[status ?? 'unknown']}</Tag>
    ),
  },
  {
    title: 'Уровень батареи',
    dataIndex: 'battery',
    key: 'battery',
    sorter: (a: RobotState, b: RobotState) => a.battery - b.battery,
    render: (battery: number) => (
      <Progress
        percent={Math.round(battery)}
        size="small"
        status={battery < 10 ? 'exception' : battery < 20 ? 'active' : 'normal'}
        style={{ minWidth: 120 }}
      />
    ),
  },
  {
    title: 'Последнее обновление',
    dataIndex: 'timestamp',
    key: 'timestamp',
    render: (ts: string) => (
      <Text type="secondary" style={{ fontSize: 12 }}>
        {new Date(ts).toLocaleTimeString()}
      </Text>
    ),
  },
];

export default function Dashboard() {

  useTelemetryWebSocket();
  useAlertWebSocket();

  const { status: pingStatus, latencyMs } = usePingPong();

  const { state } = useTelemetry();
  const [selectedRobotId, setSelectedRobotId] = useState<string | null>(null);

  const robotList = useMemo(
    () => Object.values(state.robots).sort((a, b) => a.robot_id.localeCompare(b.robot_id)),
    [state.robots]
  );

  const activeAlerts = state.alerts.filter((a) => !('resolved' in a && (a as { resolved?: boolean }).resolved));

  const selectedHistory = selectedRobotId ? (state.batteryHistory[selectedRobotId] ?? []) : [];

  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Header style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
        <Title level={4} style={{color: '#fff', margin: 0}}>
          Сбор телеметрии роботов через MQTT
        </Title>
        <Text style={{ color: '#8c8c8c', marginLeft: 'auto' }}>
          {robotList.length} робот(-ов) в онлайне
        </Text>
        <Text style={{ color: PING_STATUS_COLOR[pingStatus], fontSize: 12 }}>
          {pingStatus}{latencyMs !== null ? ` ${latencyMs}ms` : ''}
        </Text>
      </Header>

      <Layout>
        <Sider
          width={280}
          style={{ background: '#fff', borderRight: '1px solid #f0f0f0', padding: '16px 12px' }}
        >
          <Title level={5} style={{ marginTop: 0 }}>
            <WarningOutlined style={{ color: '#ff4d4f', marginRight: 6 }} />
            Тревога
          </Title>
          <AlertsPanel alerts={activeAlerts} />
        </Sider>

        <Content style={{ padding: 16 }}>
          <Card size='small'>
            <Table<RobotState>
              rowKey="robot_id"
              columns={columns}
              dataSource={robotList}
              virtual={robotList.length > 50}
              scroll={{ y: 'calc(100vh - 220px)' }}
              pagination={false}
              size="middle"
              onRow={(record) => ({
                onClick: () => setSelectedRobotId(record.robot_id),
                style: { cursor: 'pointer' },
              })}
              rowClassName={(record) =>
                record.battery < 10 ? 'row-critical' : ''
              }
            />
          </Card>
        </Content>
      </Layout>

      <Drawer
        title={`Метрики робота: ${selectedRobotId}`}
        open={!!selectedRobotId}
        onClose={() => setSelectedRobotId(null)}
        width={'40%'}
        destroyOnClose
      >
        {selectedRobotId && (
          <BatteryChart robotId={selectedRobotId} data={selectedHistory} />
        )}
      </Drawer>
    </Layout>
  );
};
