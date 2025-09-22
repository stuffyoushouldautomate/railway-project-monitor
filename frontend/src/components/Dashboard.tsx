import React, { useState, useEffect } from 'react';
import { useApp } from '../context/AppContext';
import { 
  Activity, 
  AlertTriangle, 
  CheckCircle, 
  Clock, 
  TrendingUp, 
  Zap,
  Plus,
  Eye,
  Settings,
  BarChart3
} from 'lucide-react';

const Dashboard: React.FC = () => {
  const { projects, insights, addProject, addInsight } = useApp();
  const [activeTab, setActiveTab] = useState('overview');

  // Mock data for demonstration
  useEffect(() => {
    // Simulate adding some mock insights
    if (insights.length === 0) {
      addInsight({
        id: 1,
        type: 'success',
        title: 'Deployment Successful',
        message: 'Your Railway project deployed successfully with no errors detected.',
        timestamp: new Date(),
        action: 'View Project'
      });
      
      addInsight({
        id: 2,
        type: 'warning',
        title: 'API Usage Spike',
        message: 'OpenAI API calls increased by 300% in the last hour. Consider checking for infinite loops.',
        timestamp: new Date(Date.now() - 3600000),
        action: 'Check Logs'
      });
    }
  }, [insights.length, addInsight]);

  const tabs = [
    { id: 'overview', label: 'Overview', icon: BarChart3 },
    { id: 'projects', label: 'Projects', icon: Activity },
    { id: 'insights', label: 'Insights', icon: TrendingUp },
    { id: 'alerts', label: 'Alerts', icon: AlertTriangle },
  ];

  const renderOverview = () => (
    <div className="space-y-6">
      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="glass p-4 rounded-lg">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-400">Active Projects</p>
              <p className="text-2xl font-bold text-white">{projects.length}</p>
            </div>
            <Activity className="h-8 w-8 text-railway-blue" />
          </div>
        </div>
        
        <div className="glass p-4 rounded-lg">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-400">Insights Today</p>
              <p className="text-2xl font-bold text-white">{insights.length}</p>
            </div>
            <TrendingUp className="h-8 w-8 text-green-400" />
          </div>
        </div>
        
        <div className="glass p-4 rounded-lg">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-400">Uptime</p>
              <p className="text-2xl font-bold text-white">99.9%</p>
            </div>
            <CheckCircle className="h-8 w-8 text-green-400" />
          </div>
        </div>
        
        <div className="glass p-4 rounded-lg">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-400">Avg Response</p>
              <p className="text-2xl font-bold text-white">120ms</p>
            </div>
            <Clock className="h-8 w-8 text-blue-400" />
          </div>
        </div>
      </div>

      {/* Recent Activity */}
      <div className="glass p-6 rounded-lg">
        <h3 className="text-lg font-semibold text-white mb-4">Recent Activity</h3>
        <div className="space-y-3">
          {insights.slice(0, 5).map((insight) => (
            <div key={insight.id} className="flex items-center space-x-3 p-3 bg-slate-800/50 rounded-lg">
              <div className={`p-2 rounded-full ${
                insight.type === 'success' ? 'bg-green-500/20' :
                insight.type === 'warning' ? 'bg-yellow-500/20' :
                'bg-red-500/20'
              }`}>
                {insight.type === 'success' ? (
                  <CheckCircle className="h-4 w-4 text-green-400" />
                ) : insight.type === 'warning' ? (
                  <AlertTriangle className="h-4 w-4 text-yellow-400" />
                ) : (
                  <AlertTriangle className="h-4 w-4 text-red-400" />
                )}
              </div>
              <div className="flex-1">
                <p className="text-sm font-medium text-white">{insight.title}</p>
                <p className="text-xs text-gray-400">{insight.message}</p>
              </div>
              <span className="text-xs text-gray-500">
                {insight.timestamp.toLocaleTimeString()}
              </span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );

  const renderProjects = () => (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h3 className="text-lg font-semibold text-white">Your Projects</h3>
        <button className="flex items-center space-x-2 bg-railway-blue text-white px-4 py-2 rounded-lg hover:bg-blue-600 transition-colors">
          <Plus className="h-4 w-4" />
          <span>Add Project</span>
        </button>
      </div>

      {projects.length === 0 ? (
        <div className="glass p-8 rounded-lg text-center">
          <Activity className="h-12 w-12 text-gray-400 mx-auto mb-4" />
          <h4 className="text-lg font-medium text-white mb-2">No Projects Yet</h4>
          <p className="text-gray-400 mb-4">Connect your Railway projects to start monitoring</p>
          <button className="bg-railway-blue text-white px-6 py-2 rounded-lg hover:bg-blue-600 transition-colors">
            Connect Railway Account
          </button>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {projects.map((project) => (
            <div key={project.id} className="glass p-4 rounded-lg">
              <div className="flex items-center justify-between mb-3">
                <h4 className="font-medium text-white">{project.name}</h4>
                <div className="flex items-center space-x-2">
                  <div className="h-2 w-2 bg-green-400 rounded-full"></div>
                  <span className="text-xs text-gray-400">Online</span>
                </div>
              </div>
              <p className="text-sm text-gray-400 mb-3">{project.description}</p>
              <div className="flex items-center justify-between">
                <button className="flex items-center space-x-1 text-railway-blue hover:text-blue-400 transition-colors">
                  <Eye className="h-4 w-4" />
                  <span className="text-sm">View</span>
                </button>
                <button className="flex items-center space-x-1 text-gray-400 hover:text-white transition-colors">
                  <Settings className="h-4 w-4" />
                  <span className="text-sm">Settings</span>
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );

  const renderInsights = () => (
    <div className="space-y-6">
      <h3 className="text-lg font-semibold text-white">AI Insights</h3>
      
      <div className="space-y-4">
        {insights.map((insight) => (
          <div key={insight.id} className="glass p-6 rounded-lg">
            <div className="flex items-start space-x-4">
              <div className={`p-3 rounded-full ${
                insight.type === 'success' ? 'bg-green-500/20' :
                insight.type === 'warning' ? 'bg-yellow-500/20' :
                'bg-red-500/20'
              }`}>
                {insight.type === 'success' ? (
                  <CheckCircle className="h-6 w-6 text-green-400" />
                ) : insight.type === 'warning' ? (
                  <AlertTriangle className="h-6 w-6 text-yellow-400" />
                ) : (
                  <AlertTriangle className="h-6 w-6 text-red-400" />
                )}
              </div>
              <div className="flex-1">
                <h4 className="text-lg font-medium text-white mb-2">{insight.title}</h4>
                <p className="text-gray-300 mb-3">{insight.message}</p>
                <div className="flex items-center justify-between">
                  <span className="text-sm text-gray-500">
                    {insight.timestamp.toLocaleString()}
                  </span>
                  <button className="text-railway-blue hover:text-blue-400 transition-colors">
                    {insight.action}
                  </button>
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );

  const renderAlerts = () => (
    <div className="space-y-6">
      <h3 className="text-lg font-semibold text-white">Active Alerts</h3>
      
      <div className="glass p-6 rounded-lg">
        <div className="flex items-center space-x-3 mb-4">
          <AlertTriangle className="h-5 w-5 text-yellow-400" />
          <span className="text-sm font-medium text-white">API Credit Low</span>
          <span className="text-xs text-gray-400">2 hours ago</span>
        </div>
        <p className="text-gray-300 mb-4">
          Your OpenAI API credits are running low (15% remaining). Consider refilling your balance to avoid service interruption.
        </p>
        <div className="flex items-center space-x-3">
          <button className="bg-railway-blue text-white px-4 py-2 rounded-lg hover:bg-blue-600 transition-colors">
            Refill Credits
          </button>
          <button className="text-gray-400 hover:text-white transition-colors">
            Dismiss
          </button>
        </div>
      </div>
    </div>
  );

  const renderTabContent = () => {
    switch (activeTab) {
      case 'overview':
        return renderOverview();
      case 'projects':
        return renderProjects();
      case 'insights':
        return renderInsights();
      case 'alerts':
        return renderAlerts();
      default:
        return renderOverview();
    }
  };

  return (
    <div className="space-y-6">
      {/* Tab Navigation */}
      <div className="flex space-x-1 bg-slate-800/50 p-1 rounded-lg">
        {tabs.map((tab) => {
          const Icon = tab.icon;
          return (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`flex items-center space-x-2 px-4 py-2 rounded-md transition-colors ${
                activeTab === tab.id
                  ? 'bg-railway-blue text-white'
                  : 'text-gray-400 hover:text-white'
              }`}
            >
              <Icon className="h-4 w-4" />
              <span className="text-sm font-medium">{tab.label}</span>
            </button>
          );
        })}
      </div>

      {/* Tab Content */}
      {renderTabContent()}
    </div>
  );
};

export default Dashboard;
