import { List, Badge, Typography, Empty } from 'antd';
import type { AlertRecord } from '../types';

interface Props {
  alerts: AlertRecord[];
}

export default function AlertsPanel({ alerts }: Props) {
  if (alerts.length === 0) {
    return <Empty description="Нет сообщений" image={Empty.PRESENTED_IMAGE_SIMPLE} />;
  }

  return (
    <List
      size="small"
      dataSource={alerts}
      renderItem={(alert) => (
        <List.Item key={alert.id} style={{ padding: '6px 0' }}>
          <Badge status="error" />
          <div style={{ marginLeft: 8, flex: 1 }}>
            <Typography.Text strong>{alert.robot_id}</Typography.Text>
            <Typography.Text type="danger" style={{ marginLeft: 8 }}>
              {alert.battery_level.toFixed(1)}%
            </Typography.Text>
            <br />
            <Typography.Text type="secondary" style={{ fontSize: 11 }}>
              {new Date(alert.created_at).toLocaleTimeString()}
            </Typography.Text>
          </div>
        </List.Item>
      )}
    />
  );
};
