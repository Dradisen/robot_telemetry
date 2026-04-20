import React, { createContext, useContext, useReducer } from 'react';
import type { TelemetryState, TelemetryAction, BatteryPoint } from '../types';

const MAX_HISTORY = 60;

const initialState: TelemetryState = {
  robots: {},
  batteryHistory: {},
  alerts: [],
};

function reducer(state: TelemetryState, action: TelemetryAction): TelemetryState {
  switch (action.type) {
    case 'UPDATE_ROBOTS': {
      const nextHistory = { ...state.batteryHistory };
      for (const [robotId, robot] of Object.entries(action.robots)) {
        const point: BatteryPoint = {
          time: new Date(robot.timestamp).toLocaleTimeString(),
          battery: robot.battery,
        };
        const prev = nextHistory[robotId] ?? [];
        nextHistory[robotId] = [...prev.slice(-(MAX_HISTORY - 1)), point];
      }
      return {
        ...state,
        robots: { ...state.robots, ...action.robots },
        batteryHistory: nextHistory,
      };
    }
    case 'ADD_ALERT':
      return {
        ...state,
        alerts: [action.alert, ...state.alerts].slice(0, 100),
      };
    default:
      return state;
  }
}

interface TelemetryContextValue {
  state: TelemetryState;
  dispatch: React.Dispatch<TelemetryAction>;
}

const TelemetryContext = createContext<TelemetryContextValue | null>(null);

export function TelemetryProvider({ children }: { children: React.ReactNode }) {
  const [state, dispatch] = useReducer(reducer, initialState);
  return (
    <TelemetryContext.Provider value={{ state, dispatch }}>
      {children}
    </TelemetryContext.Provider>
  );
}

export function useTelemetry() {
  const ctx = useContext(TelemetryContext);
  if (!ctx) throw new Error('useTelemetry должен быть внутри TelemetryProvider');
  return ctx;
}
