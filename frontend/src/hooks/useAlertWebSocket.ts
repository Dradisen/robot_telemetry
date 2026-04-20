import { useEffect, useRef } from 'react';
import { useTelemetry } from '../context/TelemetryContext';
import type { AlertRecord } from '../types';

const WS_URL = '/ws/alerts/';
const MAX_BACKOFF_MS = 30000;

export function useAlertWebSocket() {
  const { dispatch } = useTelemetry();
  const wsRef = useRef<WebSocket | null>(null);
  const backoffRef = useRef(1000);

  useEffect(() => {
    function connect() {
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
          if (msg.type === 'alert' && msg.alert) {
            dispatch({ type: 'ADD_ALERT', alert: msg.alert as AlertRecord });
          }
        } catch {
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
      wsRef.current?.close();
    };
  }, [dispatch]);
}
