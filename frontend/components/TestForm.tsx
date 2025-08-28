'use client';

import { useState } from 'react';
import { Play, Square, Monitor, Image } from 'lucide-react';

interface TestFormProps {
  onStartTest: (config: TestConfig) => void;
  onStopTest: () => void;
  isRunning: boolean;
  isLoading: boolean;
}

export interface TestConfig {
  test_description: string;
  display_mode: 'real' | 'virtual';
  display_width: number;
  display_height: number;
  timeout: number;
}

export function TestForm({ onStartTest, onStopTest, isRunning, isLoading }: TestFormProps) {
  const [testDescription, setTestDescription] = useState(
    "Go to google.com and search for 'TestMonkey'"
  );
  const [displayMode, setDisplayMode] = useState<'real' | 'virtual'>('real');
  const [displayWidth, setDisplayWidth] = useState(1920);
  const [displayHeight, setDisplayHeight] = useState(1080);
  const [timeout, setTimeout] = useState(300);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!testDescription.trim()) return;

    onStartTest({
      test_description: testDescription,
      display_mode: displayMode,
      display_width: displayWidth,
      display_height: displayHeight,
      timeout,
    });
  };

  return (
    <div className="card p-6">
      <h2 className="text-2xl font-bold text-gray-800 mb-6">Configure Test</h2>
      
      <form onSubmit={handleSubmit} className="space-y-6">
        {/* Test Description */}
        <div>
          <label htmlFor="testDescription" className="block text-sm font-medium text-gray-700 mb-2">
            Describe your test in plain English:
          </label>
          <textarea
            id="testDescription"
            value={testDescription}
            onChange={(e) => setTestDescription(e.target.value)}
            className="input min-h-[120px] resize-y"
            placeholder="Go to google.com and search for 'TestMonkey'"
            disabled={isRunning}
          />
        </div>

        {/* Display Mode */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-3">
            Display Mode:
          </label>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {/* Real Display */}
            <div
              className={`radio-card ${displayMode === 'real' ? 'selected' : ''}`}
              onClick={() => !isRunning && setDisplayMode('real')}
            >
              <input
                type="radio"
                name="displayMode"
                value="real"
                checked={displayMode === 'real'}
                onChange={() => setDisplayMode('real')}
                className="sr-only"
                disabled={isRunning}
              />
              <Monitor className="w-6 h-6 text-primary-500 mr-3 flex-shrink-0" />
              <div>
                <div className="font-medium text-gray-800">Real Display</div>
                <div className="text-sm text-gray-500">
                  Uses your actual screen (you can't use your computer during test)
                </div>
              </div>
            </div>

            {/* Virtual Display */}
            <div
              className={`radio-card ${displayMode === 'virtual' ? 'selected' : ''}`}
              onClick={() => !isRunning && setDisplayMode('virtual')}
            >
              <input
                type="radio"
                name="displayMode"
                value="virtual"
                checked={displayMode === 'virtual'}
                onChange={() => setDisplayMode('virtual')}
                className="sr-only"
                disabled={isRunning}
              />
              <Image className="w-6 h-6 text-primary-500 mr-3 flex-shrink-0" />
              <div>
                <div className="font-medium text-gray-800">Virtual Display</div>
                <div className="text-sm text-gray-500">
                  Runs in background (you can use your computer normally)
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Virtual Display Options */}
        {displayMode === 'virtual' && (
          <div className="bg-gray-50 p-4 rounded-lg space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label htmlFor="displayWidth" className="block text-sm font-medium text-gray-700 mb-1">
                  Width:
                </label>
                <input
                  type="number"
                  id="displayWidth"
                  value={displayWidth}
                  onChange={(e) => setDisplayWidth(Number(e.target.value))}
                  min="800"
                  max="3840"
                  className="input"
                  disabled={isRunning}
                />
              </div>
              <div>
                <label htmlFor="displayHeight" className="block text-sm font-medium text-gray-700 mb-1">
                  Height:
                </label>
                <input
                  type="number"
                  id="displayHeight"
                  value={displayHeight}
                  onChange={(e) => setDisplayHeight(Number(e.target.value))}
                  min="600"
                  max="2160"
                  className="input"
                  disabled={isRunning}
                />
              </div>
            </div>
            
            <div className="text-sm text-gray-600 space-y-1">
              <p>💡 <strong>macOS users:</strong> Install XQuartz first: <code className="bg-gray-200 px-1 rounded">brew install --cask xquartz</code></p>
              <p>🐧 <strong>Linux users:</strong> Install: <code className="bg-gray-200 px-1 rounded">sudo apt-get install xvfb xdotool imagemagick</code></p>
            </div>
          </div>
        )}

        {/* Timeout */}
        <div>
          <label htmlFor="timeout" className="block text-sm font-medium text-gray-700 mb-2">
            Timeout (seconds):
          </label>
          <input
            type="number"
            id="timeout"
            value={timeout}
            onChange={(e) => setTimeout(Number(e.target.value))}
            min="30"
            max="1800"
            className="input w-32"
            disabled={isRunning}
          />
        </div>

        {/* Action Buttons */}
        <div className="flex space-x-4">
          {!isRunning ? (
            <button
              type="submit"
              disabled={isLoading || !testDescription.trim()}
              className="btn btn-primary flex items-center space-x-2"
            >
              <Play className="w-4 h-4" />
              <span>{isLoading ? 'Starting...' : 'Run Test'}</span>
            </button>
          ) : (
            <button
              type="button"
              onClick={onStopTest}
              className="btn btn-secondary flex items-center space-x-2"
            >
              <Square className="w-4 h-4" />
              <span>Stop Test</span>
            </button>
          )}
        </div>
      </form>
    </div>
  );
}
