'use client';

import { useQuery } from '@tanstack/react-query';
import { CheckCircle, XCircle, Clock, Calendar } from 'lucide-react';

interface TestHistoryItem {
  id: string;
  description: string;
  status: string;
  start_time: string;
  end_time: string | null;
  duration_seconds: number | null;
}

export function TestHistory() {
  const { data: historyData, isLoading, error } = useQuery({
    queryKey: ['test-history'],
    queryFn: async () => {
      const response = await fetch('/api/test/history');
      if (!response.ok) {
        throw new Error('Failed to fetch test history');
      }
      return response.json();
    },
    refetchInterval: 30000, // Refetch every 30 seconds
  });

  const { data: statsData } = useQuery({
    queryKey: ['test-stats'],
    queryFn: async () => {
      const response = await fetch('/api/test/stats');
      if (!response.ok) {
        throw new Error('Failed to fetch test stats');
      }
      return response.json();
    },
    refetchInterval: 30000,
  });

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'completed':
        return <CheckCircle className="w-5 h-5 text-green-500" />;
      case 'failed':
        return <XCircle className="w-5 h-5 text-red-500" />;
      case 'running':
        return <Clock className="w-5 h-5 text-blue-500 animate-pulse" />;
      default:
        return <Clock className="w-5 h-5 text-gray-400" />;
    }
  };

  const formatDuration = (seconds: number | null) => {
    if (!seconds) return 'N/A';
    const mins = Math.floor(seconds / 60);
    const secs = Math.floor(seconds % 60);
    return `${mins}m ${secs}s`;
  };

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleString();
  };

  if (isLoading) {
    return (
      <div className="card p-6">
        <div className="animate-pulse space-y-4">
          <div className="h-6 bg-gray-200 rounded w-1/3"></div>
          <div className="space-y-3">
            {[...Array(5)].map((_, i) => (
              <div key={i} className="h-16 bg-gray-200 rounded"></div>
            ))}
          </div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="card p-6">
        <div className="text-center text-red-600">
          <XCircle className="w-12 h-12 mx-auto mb-4" />
          <p>Failed to load test history</p>
        </div>
      </div>
    );
  }

  const tests = historyData?.tests || [];

  return (
    <div className="space-y-6">
      {/* Stats */}
      {statsData && (
        <div className="card p-6">
          <h2 className="text-2xl font-bold text-gray-800 mb-4">Test Statistics</h2>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div className="text-center">
              <div className="text-3xl font-bold text-primary-600">
                {statsData.total_tests}
              </div>
              <div className="text-sm text-gray-600">Total Tests</div>
            </div>
            <div className="text-center">
              <div className="text-3xl font-bold text-green-600">
                {statsData.status_counts?.completed || 0}
              </div>
              <div className="text-sm text-gray-600">Completed</div>
            </div>
            <div className="text-center">
              <div className="text-3xl font-bold text-red-600">
                {statsData.status_counts?.failed || 0}
              </div>
              <div className="text-sm text-gray-600">Failed</div>
            </div>
            <div className="text-center">
              <div className="text-3xl font-bold text-blue-600">
                {statsData.avg_duration_seconds ? `${Math.round(statsData.avg_duration_seconds)}s` : 'N/A'}
              </div>
              <div className="text-sm text-gray-600">Avg Duration</div>
            </div>
          </div>
        </div>
      )}

      {/* History List */}
      <div className="card p-6">
        <h2 className="text-2xl font-bold text-gray-800 mb-6">Recent Tests</h2>
        
        {tests.length === 0 ? (
          <div className="text-center text-gray-500 py-8">
            <Calendar className="w-12 h-12 mx-auto mb-4 opacity-50" />
            <p>No tests run yet. Start your first test!</p>
          </div>
        ) : (
          <div className="space-y-4">
            {tests.map((test: TestHistoryItem) => (
              <div
                key={test.id}
                className="flex items-center space-x-4 p-4 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors"
              >
                {getStatusIcon(test.status)}
                
                <div className="flex-1 min-w-0">
                  <div className="font-medium text-gray-800 truncate">
                    {test.description}
                  </div>
                  <div className="text-sm text-gray-500">
                    {formatDate(test.start_time)}
                  </div>
                </div>
                
                <div className="text-right text-sm text-gray-500">
                  <div className="font-medium capitalize">{test.status}</div>
                  <div>{formatDuration(test.duration_seconds)}</div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
