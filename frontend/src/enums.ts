export const STATUS_COLORS: Record<string, string> = {
  active: 'green',
  low_battery: 'orange',
  critical: 'red',
  unknown: 'default',
};

export const VERBOSE_TEXT_STATUS: Record<string, string> = {
  active: 'Активен',
  low_battery: 'Низкий уровень батареи',
  critical: 'Критический уровень батареи',
  unknown: 'Неизвестен',
};

export const PING_STATUS_COLOR: Record<string, string> = {
    ok: '#52c41a',
    connecting: '#faad14',
    timeout: '#ff4d4f',
    disconnected: '#8c8c8c',
  };