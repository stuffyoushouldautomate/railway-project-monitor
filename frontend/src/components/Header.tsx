import React from 'react';
import { Train, Settings, Bell } from 'lucide-react';

const Header: React.FC = () => {
  return (
    <header className="glass border-b border-white/10">
      <div className="container mx-auto px-4 py-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <div className="p-2 bg-gradient-to-r from-railway-blue to-blue-500 rounded-lg">
              <Train className="h-6 w-6 text-white" />
            </div>
            <div>
              <h1 className="text-xl font-bold text-white">Railway Monitor</h1>
              <p className="text-sm text-gray-400">AI-Powered Project Assistant</p>
            </div>
          </div>
          
          <div className="flex items-center space-x-4">
            <button className="p-2 text-gray-400 hover:text-white transition-colors">
              <Bell className="h-5 w-5" />
            </button>
            <button className="p-2 text-gray-400 hover:text-white transition-colors">
              <Settings className="h-5 w-5" />
            </button>
            <div className="h-8 w-px bg-gray-600"></div>
            <div className="flex items-center space-x-2">
              <div className="h-2 w-2 bg-green-400 rounded-full"></div>
              <span className="text-sm text-gray-400">Connected</span>
            </div>
          </div>
        </div>
      </div>
    </header>
  );
};

export default Header;
