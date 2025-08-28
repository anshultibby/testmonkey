'use client';

import { useEffect, useRef } from 'react';
import { Square, CheckCircle, XCircle, Clock, Wifi, WifiOff } from 'lucide-react';
import { LogEntry } from '@/hooks/useTestStatus';

interface TestMonitorProps {
  status: 'idle' | 'running' | 'completed' | 'failed' | 'stopped';
  logs: LogEntry[];
  onStopTest: () => void;
}

export function TestMonitor({ status, logs, onStopTest }: TestMonitorProps) {
  const logsEndRef = useRef<HTMLDivElement>(null);

  // Auto-scroll to bottom when new logs arrive
  useEffect(() => {
    logsEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [logs]);

  const getStatusIcon = () => {
    switch (status) {
      case 'running':
        return <Clock className="w-5 h-5 text-blue-500 animate-pulse" />;
      case 'completed':
        return <CheckCircle className="w-5 h-5 text-green-500" />;
      case 'failed':
        return <XCircle className="w-5 h-5 text-red-500" />;
      case 'stopped':
        return <Square className="w-5 h-5 text-gray-500" />;
      default:
        return <Clock className="w-5 h-5 text-gray-400" />;
    }
  };

  const getStatusText = () => {
    switch (status) {
      case 'running':
        return 'Test Running...';
      case 'completed':
        return 'Test Completed';
      case 'failed':
        return 'Test Failed';
      case 'stopped':
        return 'Test Stopped';
      default:
        return 'Ready to Test';
    }
  };

  const getStatusColor = () => {
    switch (status) {
      case 'running':
        return 'text-blue-600 bg-blue-50';
      case 'completed':
        return 'text-green-600 bg-green-50';
      case 'failed':
        return 'text-red-600 bg-red-50';
      case 'stopped':
        return 'text-gray-600 bg-gray-50';
      default:
        return 'text-gray-600 bg-gray-50';
    }
  };

  const formatTimestamp = (timestamp: string) => {
    return new Date(timestamp).toLocaleTimeString();
  };

  return (
    <div className="card p-6">
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-2xl font-bold text-gray-800">Test Monitor</h2>
        <div className="flex items-center space-x-2">
          <Wifi className="w-4 h-4 text-green-500" />
          <span className="text-sm text-gray-500">Connected</span>
        </div>
      </div>

      {/* Status */}
      <div className={`flex items-center space-x-3 p-4 rounded-lg mb-6 ${getStatusColor()}`}>
        {getStatusIcon()}
        <div>
          <div className="font-medium">{getStatusText()}</div>
          {status === 'running' && (
            <div className="text-sm opacity-75">
              Test is executing... You can stop it anytime.
            </div>
          )}
        </div>
        {status === 'running' && (
          <button
            onClick={onStopTest}
            className="ml-auto btn btn-secondary flex items-center space-x-2"
          >
            <Square className="w-4 h-4" />
            <span>Stop</span>
          </button>
        )}
      </div>

      {/* Logs */}
      <div className="space-y-4">
        <h3 className="text-lg font-semibold text-gray-800">Live Logs</h3>
        
        <div className="bg-gray-900 text-green-400 p-4 rounded-lg h-96 overflow-y-auto font-mono text-sm">
          {logs.length === 0 ? (
            <div className="text-gray-500 text-center py-8">
              No logs yet. Start a test to see real-time updates.
            </div>
          ) : (
            <div className="space-y-1">
              {logs.map((log, index) => (
                <div key={index} className="flex space-x-2">
                  <span className="text-gray-500 flex-shrink-0">
                    [{formatTimestamp(log.timestamp)}]
                  </span>
                  <span className="break-all">{log.message}</span>
                </div>
              ))}
              <div ref={logsEndRef} />
            </div>
          )}
        </div>
      </div>

      {/* Stats */}
      {logs.length > 0 && (
        <div className="mt-4 grid grid-cols-2 gap-4 text-sm">
          <div className="bg-gray-50 p-3 rounded-lg">
            <div className="font-medium text-gray-700">Total Logs</div>
            <div className="text-2xl font-bold text-primary-600">{logs.length}</div>
          </div>
          <div className="bg-gray-50 p-3 rounded-lg">
            <div className="font-medium text-gray-700">Status</div>
            <div className="text-2xl font-bold text-primary-600 capitalize">{status}</div>
          </div>
        </div>
      )}
    </div>
  );
}
