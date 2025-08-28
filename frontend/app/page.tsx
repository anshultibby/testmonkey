'use client';

import { useState } from 'react';
import { TestForm } from '@/components/TestForm';
import { TestMonitor } from '@/components/TestMonitor';
import { TestHistory } from '@/components/TestHistory';
import { Header } from '@/components/Header';
import { useTestStatus } from '@/hooks/useTestStatus';

export default function HomePage() {
  const [activeTab, setActiveTab] = useState<'test' | 'history'>('test');
  const { status, logs, startTest, stopTest, isLoading } = useTestStatus();

  return (
    <div className="min-h-screen p-4">
      <div className="max-w-6xl mx-auto">
        <Header />
        
        {/* Navigation Tabs */}
        <div className="flex space-x-1 mb-6">
          <button
            onClick={() => setActiveTab('test')}
            className={`px-6 py-3 rounded-lg font-medium transition-all ${
              activeTab === 'test'
                ? 'bg-white text-primary-600 shadow-md'
                : 'text-white hover:bg-white/10'
            }`}
          >
            🚀 Run Test
          </button>
          <button
            onClick={() => setActiveTab('history')}
            className={`px-6 py-3 rounded-lg font-medium transition-all ${
              activeTab === 'history'
                ? 'bg-white text-primary-600 shadow-md'
                : 'text-white hover:bg-white/10'
            }`}
          >
            📊 History
          </button>
        </div>

        {/* Main Content */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Left Column */}
          <div className="space-y-6">
            {activeTab === 'test' ? (
              <TestForm
                onStartTest={startTest}
                onStopTest={stopTest}
                isRunning={status === 'running'}
                isLoading={isLoading}
              />
            ) : (
              <TestHistory />
            )}
          </div>

          {/* Right Column - Test Monitor */}
          <div className="space-y-6">
            <TestMonitor
              status={status}
              logs={logs}
              onStopTest={stopTest}
            />
          </div>
        </div>
      </div>
    </div>
  );
}
