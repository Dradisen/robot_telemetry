import { useEffect, useRef, useState } from 'react';
import { PingStatus } from '../types';


const WS_URL = '/ws/ping/';
const PING_INTERVAL_MS = 5000;
const MAX_BACKOFF_MS = 30000;


export function usePingPong() {

  const [status, setStatus] = useState<PingStatus>('connecting');
  const [latencyMs, setLatencyMs] = useState<number | null>(null);
  
  const wsRef = useRef<WebSocket | null>(null);
  const backoffRef = useRef(1000);
  const pingTimerRef = useRef<ReturnType<typeof setInterval> | null>(null);
  const timeoutRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const pendingTsRef = useRef<number | null>(null);

  useEffect(() => {

    function clearTimers() {
      if (pingTimerRef.current) clearInterval(pingTimerRef.current);
      if (timeoutRef.current) clearTimeout(timeoutRef.current);
    }

    function sendPing(ws: WebSocket) {
      if (ws.readyState !== WebSocket.OPEN) return;
      const ts = Date.now();
      pendingTsRef.current = ts;
      ws.send(JSON.stringify({ type: 'ping', ts }));
      timeoutRef.current = setTimeout(() => {
        if (pendingTsRef.current === ts) {
          setStatus('timeout');
          setLatencyMs(null);
        }
      }, 3000);
    }

    function connect() {
      setStatus('connecting');
      // написано нагло. Для прода или разработки нужно написать функцию по обработке адресов
      const ws = new WebSocket(
        `${window.location.protocol === 'https:' ? 'wss' : 'ws'}://localhost:8000${WS_URL}`
      );
      wsRef.current = ws;

      ws.onopen = () => {
        backoffRef.current = 1000;
        sendPing(ws);
        pingTimerRef.current = setInterval(() => sendPing(ws), PING_INTERVAL_MS);
      };

      ws.onmessage = (event) => {
        try {
          const msg = JSON.parse(event.data as string);
          if (msg.type === 'pong' && msg.ts === pendingTsRef.current) {
            if (timeoutRef.current) clearTimeout(timeoutRef.current);
            pendingTsRef.current = null;
            setLatencyMs(Date.now() - msg.ts);
            setStatus('ok');
          }
        } catch {}
      };

      ws.onclose = () => {
        clearTimers();
        setStatus('disconnected');
        const delay = backoffRef.current;
        backoffRef.current = Math.min(backoffRef.current * 2, MAX_BACKOFF_MS);
        setTimeout(connect, delay);
      };

      ws.onerror = () => ws.close();
    }

    connect();

    return () => {
      clearTimers();
      wsRef.current?.close();
    };
  }, []);

  return { status, latencyMs };
}
