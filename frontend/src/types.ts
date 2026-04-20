export interface RobotState {
  robot_id: string;
  battery: number;
  status: string;
  timestamp: string;
}

export interface AlertRecord {
  id: number;
  robot_id: string;
  battery_level: number;
  created_at: string;
}

export interface BatteryPoint {
  time: string;
  battery: number;
}

export interface TelemetryState {
  robots: Record<string, RobotState>;
  batteryHistory: Record<string, BatteryPoint[]>;
  alerts: AlertRecord[];
}

export type PingStatus = 'connecting' | 'ok' | 'timeout' | 'disconnected';

export type TelemetryAction =
  | { type: 'UPDATE_ROBOTS'; robots: Record<string, RobotState> }
  | { type: 'ADD_ALERT'; alert: AlertRecord };
