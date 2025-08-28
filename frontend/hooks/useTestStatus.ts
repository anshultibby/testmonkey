'use client';

import { useState, useEffect, useCallback } from 'react';
import { TestConfig } from '@/components/TestForm';

export interface LogEntry {
  timestamp: string;
  message: string;
  level: string;
}

export interface TestStatus {
  test_id: string | null;
  status: 'idle' | 'running' | 'completed' | 'failed' | 'stopped';
  logs: LogEntry[];
  start_time: string | null;
  end_time: string | null;
}

export function useTestStatus() {
  const [status, setStatus] = useState<TestStatus['status']>('idle');
  const [logs, setLogs] = useState<LogEntry[]>([]);
  const [testId, setTestId] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [websocket, setWebsocket] = useState<WebSocket | null>(null);

  // WebSocket connection
  useEffect(() => {
    const connectWebSocket = () => {
      const ws = new WebSocket('ws://localhost:8000/ws/test-updates');
      
      ws.onopen = () => {
        console.log('WebSocket connected');
        setWebsocket(ws);
      };
      
      ws.onmessage = (event) => {
        const data = JSON.parse(event.data);
        
        if (data.type === 'status_update') {
          const testStatus: TestStatus = data.data;
          setStatus(testStatus.status);
          setLogs(testStatus.logs);
          setTestId(testStatus.test_id);
        } else if (data.type === 'log_entry') {
          const logEntry: LogEntry = data.data;
          setLogs(prev => [...prev, logEntry]);
        }
      };
      
      ws.onclose = () => {
        console.log('WebSocket disconnected');
        setWebsocket(null);
        // Reconnect after 3 seconds
        setTimeout(connectWebSocket, 3000);
      };
      
      ws.onerror = (error) => {
        console.error('WebSocket error:', error);
      };
    };

    connectWebSocket();

    return () => {
      if (websocket) {
        websocket.close();
      }
    };
  }, []);

  const startTest = useCallback(async (config: TestConfig) => {
    setIsLoading(true);
    
    try {
      const response = await fetch('/api/test/start', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(config),
      });

      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Failed to start test');
      }

      const result = await response.json();
      setTestId(result.test_id);
      
    } catch (error) {
      console.error('Failed to start test:', error);
      alert(`Failed to start test: ${error instanceof Error ? error.message : 'Unknown error'}`);
    } finally {
      setIsLoading(false);
    }
  }, []);

  const stopTest = useCallback(async () => {
    try {
      const response = await fetch('/api/test/stop', {
        method: 'POST',
      });

      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Failed to stop test');
      }

    } catch (error) {
      console.error('Failed to stop test:', error);
      alert(`Failed to stop test: ${error instanceof Error ? error.message : 'Unknown error'}`);
    }
  }, []);

  return {
    status,
    logs,
    testId,
    isLoading,
    startTest,
    stopTest,
    isConnected: websocket?.readyState === WebSocket.OPEN,
  };
}
