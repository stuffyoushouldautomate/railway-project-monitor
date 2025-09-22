import React, { useState } from 'react';
import { useApp } from '../context/AppContext';
import { CheckCircle, AlertCircle, Key, Settings, Zap } from 'lucide-react';

const Setup: React.FC = () => {
  const { apiKeys, preferences, updateApiKeys, updatePreferences } = useApp();
  const [currentStep, setCurrentStep] = useState(1);
  const [formData, setFormData] = useState({
    openai: '',
    google: '',
    anthropic: '',
    summaryFrequency: 'daily',
    monitoringDepth: 'detailed',
  });

  const steps = [
    { id: 1, title: 'API Keys', description: 'Connect your AI provider' },
    { id: 2, title: 'Preferences', description: 'Configure monitoring settings' },
    { id: 3, title: 'Complete', description: 'Ready to monitor!' },
  ];

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    updateApiKeys({
      openai: formData.openai,
      google: formData.google,
      anthropic: formData.anthropic,
    });
    updatePreferences({
      summaryFrequency: formData.summaryFrequency as any,
      monitoringDepth: formData.monitoringDepth as any,
    });
    setCurrentStep(3);
  };

  const renderStepContent = () => {
    switch (currentStep) {
      case 1:
        return (
          <div className="space-y-6">
            <div className="text-center">
              <Key className="h-12 w-12 text-railway-blue mx-auto mb-4" />
              <h2 className="text-2xl font-bold text-white mb-2">Connect Your AI Provider</h2>
              <p className="text-gray-400">Choose at least one AI provider to power your monitoring</p>
            </div>

            <div className="space-y-4">
              <div className="glass p-4 rounded-lg">
                <label className="block text-sm font-medium text-white mb-2">
                  OpenAI API Key
                </label>
                <input
                  type="password"
                  value={formData.openai}
                  onChange={(e) => setFormData({ ...formData, openai: e.target.value })}
                  placeholder="sk-..."
                  className="w-full px-3 py-2 bg-slate-800 border border-slate-600 rounded-md text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-railway-blue"
                />
                <p className="text-xs text-gray-400 mt-1">Get your key from platform.openai.com</p>
              </div>

              <div className="glass p-4 rounded-lg">
                <label className="block text-sm font-medium text-white mb-2">
                  Google Gemini API Key
                </label>
                <input
                  type="password"
                  value={formData.google}
                  onChange={(e) => setFormData({ ...formData, google: e.target.value })}
                  placeholder="AI..."
                  className="w-full px-3 py-2 bg-slate-800 border border-slate-600 rounded-md text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-railway-blue"
                />
                <p className="text-xs text-gray-400 mt-1">Get your key from makersuite.google.com</p>
              </div>

              <div className="glass p-4 rounded-lg">
                <label className="block text-sm font-medium text-white mb-2">
                  Anthropic Claude API Key
                </label>
                <input
                  type="password"
                  value={formData.anthropic}
                  onChange={(e) => setFormData({ ...formData, anthropic: e.target.value })}
                  placeholder="sk-ant-..."
                  className="w-full px-3 py-2 bg-slate-800 border border-slate-600 rounded-md text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-railway-blue"
                />
                <p className="text-xs text-gray-400 mt-1">Get your key from console.anthropic.com</p>
              </div>
            </div>

            <button
              onClick={() => setCurrentStep(2)}
              disabled={!formData.openai && !formData.google && !formData.anthropic}
              className="w-full bg-gradient-to-r from-railway-blue to-blue-500 text-white py-3 px-4 rounded-lg font-medium disabled:opacity-50 disabled:cursor-not-allowed hover:from-blue-600 hover:to-blue-600 transition-all"
            >
              Continue to Preferences
            </button>
          </div>
        );

      case 2:
        return (
          <div className="space-y-6">
            <div className="text-center">
              <Settings className="h-12 w-12 text-railway-blue mx-auto mb-4" />
              <h2 className="text-2xl font-bold text-white mb-2">Configure Monitoring</h2>
              <p className="text-gray-400">Set your preferences for how we monitor your projects</p>
            </div>

            <div className="space-y-4">
              <div className="glass p-4 rounded-lg">
                <label className="block text-sm font-medium text-white mb-2">
                  Summary Frequency
                </label>
                <select
                  value={formData.summaryFrequency}
                  onChange={(e) => setFormData({ ...formData, summaryFrequency: e.target.value })}
                  className="w-full px-3 py-2 bg-slate-800 border border-slate-600 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-railway-blue"
                >
                  <option value="hourly">Hourly</option>
                  <option value="daily">Daily</option>
                  <option value="weekly">Weekly</option>
                </select>
                <p className="text-xs text-gray-400 mt-1">How often to generate insights</p>
              </div>

              <div className="glass p-4 rounded-lg">
                <label className="block text-sm font-medium text-white mb-2">
                  Monitoring Depth
                </label>
                <select
                  value={formData.monitoringDepth}
                  onChange={(e) => setFormData({ ...formData, monitoringDepth: e.target.value })}
                  className="w-full px-3 py-2 bg-slate-800 border border-slate-600 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-railway-blue"
                >
                  <option value="basic">Basic - Essential metrics only</option>
                  <option value="detailed">Detailed - Comprehensive analysis</option>
                  <option value="comprehensive">Comprehensive - Deep insights</option>
                </select>
                <p className="text-xs text-gray-400 mt-1">Level of analysis and monitoring</p>
              </div>
            </div>

            <div className="flex space-x-4">
              <button
                onClick={() => setCurrentStep(1)}
                className="flex-1 bg-slate-700 text-white py-3 px-4 rounded-lg font-medium hover:bg-slate-600 transition-colors"
              >
                Back
              </button>
              <button
                onClick={handleSubmit}
                className="flex-1 bg-gradient-to-r from-railway-blue to-blue-500 text-white py-3 px-4 rounded-lg font-medium hover:from-blue-600 hover:to-blue-600 transition-all"
              >
                Complete Setup
              </button>
            </div>
          </div>
        );

      case 3:
        return (
          <div className="text-center space-y-6">
            <CheckCircle className="h-16 w-16 text-green-400 mx-auto" />
            <div>
              <h2 className="text-2xl font-bold text-white mb-2">Setup Complete!</h2>
              <p className="text-gray-400">Your Railway Monitor is ready to help you deploy and monitor projects</p>
            </div>
            
            <div className="glass p-6 rounded-lg text-left">
              <h3 className="text-lg font-semibold text-white mb-3">What's Next?</h3>
              <ul className="space-y-2 text-sm text-gray-300">
                <li className="flex items-center space-x-2">
                  <Zap className="h-4 w-4 text-railway-blue" />
                  <span>Connect your Railway projects for monitoring</span>
                </li>
                <li className="flex items-center space-x-2">
                  <Zap className="h-4 w-4 text-railway-blue" />
                  <span>Get smart deployment assistance</span>
                </li>
                <li className="flex items-center space-x-2">
                  <Zap className="h-4 w-4 text-railway-blue" />
                  <span>Receive automated insights and summaries</span>
                </li>
              </ul>
            </div>

            <button
              onClick={() => window.location.href = '/dashboard'}
              className="w-full bg-gradient-to-r from-railway-blue to-blue-500 text-white py-3 px-4 rounded-lg font-medium hover:from-blue-600 hover:to-blue-600 transition-all"
            >
              Go to Dashboard
            </button>
          </div>
        );

      default:
        return null;
    }
  };

  return (
    <div className="max-w-2xl mx-auto">
      {/* Progress Steps */}
      <div className="flex items-center justify-center mb-8">
        {steps.map((step, index) => (
          <div key={step.id} className="flex items-center">
            <div className={`flex items-center justify-center w-10 h-10 rounded-full border-2 ${
              currentStep >= step.id 
                ? 'bg-railway-blue border-railway-blue text-white' 
                : 'border-gray-600 text-gray-400'
            }`}>
              {currentStep > step.id ? (
                <CheckCircle className="h-5 w-5" />
              ) : (
                <span className="text-sm font-medium">{step.id}</span>
              )}
            </div>
            <div className="ml-3">
              <p className={`text-sm font-medium ${
                currentStep >= step.id ? 'text-white' : 'text-gray-400'
              }`}>
                {step.title}
              </p>
              <p className="text-xs text-gray-500">{step.description}</p>
            </div>
            {index < steps.length - 1 && (
              <div className={`w-16 h-px mx-4 ${
                currentStep > step.id ? 'bg-railway-blue' : 'bg-gray-600'
              }`} />
            )}
          </div>
        ))}
      </div>

      {/* Step Content */}
      <div className="glass p-8 rounded-xl">
        {renderStepContent()}
      </div>
    </div>
  );
};

export default Setup;
