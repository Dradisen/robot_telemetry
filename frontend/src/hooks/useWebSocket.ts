import { useEffect, useRef } from 'react';
import type { RobotState } from '../types';
import { useTelemetry } from '../context/TelemetryContext';

const WS_URL = '/ws/telemetry/';
const THROTTLE_MS = 1000;
const MAX_BACKOFF_MS = 30000;

export function useTelemetryWebSocket() {
  const { dispatch } = useTelemetry();
  const bufferRef = useRef<Record<string, RobotState>>({});
  const wsRef = useRef<WebSocket | null>(null);
  const timerRef = useRef<ReturnType<typeof setInterval> | null>(null);
  const backoffRef = useRef(1000);

  useEffect(() => {
    timerRef.current = setInterval(() => {
      const buffer = bufferRef.current;
      if (Object.keys(buffer).length > 0) {
        dispatch({ type: 'UPDATE_ROBOTS', robots: buffer });
        bufferRef.current = {};
      }
    }, THROTTLE_MS);

    function connect() {
      // написано нагло. Для прода или разработки нужно написать функцию по обработке адресов
      const ws = new WebSocket(
        `${window.location.protocol === 'https:' ? 'wss' : 'ws'}://localhost:8000${WS_URL}`
      );
      wsRef.current = ws;

      ws.onopen = () => {
        backoffRef.current = 1000;
      };

      ws.onmessage = (event) => {
        try {
          const msg = JSON.parse(event.data as string);
          if (msg.type === 'telemetry' && msg.robots) {
            Object.assign(bufferRef.current, msg.robots as Record<string, RobotState>);
          }
        } catch {
          // ignore malformed messages
        }
      };

      ws.onclose = () => {
        const delay = backoffRef.current;
        backoffRef.current = Math.min(backoffRef.current * 2, MAX_BACKOFF_MS);
        setTimeout(connect, delay);
      };

      ws.onerror = () => {
        ws.close();
      };
    }

    connect();

    return () => {
      if (timerRef.current) clearInterval(timerRef.current);
      wsRef.current?.close();
    };
  }, [dispatch]);
}
