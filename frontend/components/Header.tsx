import { Monitor, Zap } from 'lucide-react';

export function Header() {
  return (
    <div className="card p-8 mb-8">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-4xl font-bold text-gray-800 mb-2">
            🐒 TestMonkey
          </h1>
          <p className="text-xl text-gray-600">
            Natural Language Browser Testing with Claude
          </p>
        </div>
        
        <div className="flex items-center space-x-6 text-gray-500">
          <div className="flex items-center space-x-2">
            <Zap className="w-5 h-5" />
            <span className="text-sm font-medium">FastAPI Backend</span>
          </div>
          <div className="flex items-center space-x-2">
            <Monitor className="w-5 h-5" />
            <span className="text-sm font-medium">Real-time Updates</span>
          </div>
        </div>
      </div>
    </div>
  );
}
