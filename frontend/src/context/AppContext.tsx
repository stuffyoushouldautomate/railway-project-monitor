import React, { createContext, useContext, useState, ReactNode } from 'react';

interface AppContextType {
  apiKeys: {
    openai: string;
    google: string;
    anthropic: string;
  };
  preferences: {
    summaryFrequency: 'hourly' | 'daily' | 'weekly';
    monitoringDepth: 'basic' | 'detailed' | 'comprehensive';
    alertPreferences: string[];
  };
  projects: any[];
  insights: any[];
  updateApiKeys: (keys: Partial<AppContextType['apiKeys']>) => void;
  updatePreferences: (prefs: Partial<AppContextType['preferences']>) => void;
  addProject: (project: any) => void;
  addInsight: (insight: any) => void;
}

const AppContext = createContext<AppContextType | undefined>(undefined);

export const useApp = () => {
  const context = useContext(AppContext);
  if (!context) {
    throw new Error('useApp must be used within an AppProvider');
  }
  return context;
};

interface AppProviderProps {
  children: ReactNode;
}

export const AppProvider: React.FC<AppProviderProps> = ({ children }) => {
  const [apiKeys, setApiKeys] = useState({
    openai: localStorage.getItem('openai_api_key') || '',
    google: localStorage.getItem('google_api_key') || '',
    anthropic: localStorage.getItem('anthropic_api_key') || '',
  });

  const [preferences, setPreferences] = useState({
    summaryFrequency: (localStorage.getItem('summary_frequency') as 'hourly' | 'daily' | 'weekly') || 'daily',
    monitoringDepth: (localStorage.getItem('monitoring_depth') as 'basic' | 'detailed' | 'comprehensive') || 'detailed',
    alertPreferences: JSON.parse(localStorage.getItem('alert_preferences') || '[]'),
  });

  const [projects, setProjects] = useState<any[]>([]);
  const [insights, setInsights] = useState<any[]>([]);

  const updateApiKeys = (keys: Partial<AppContextType['apiKeys']>) => {
    setApiKeys(prev => {
      const newKeys = { ...prev, ...keys };
      Object.entries(newKeys).forEach(([key, value]) => {
        if (value) {
          localStorage.setItem(`${key}_api_key`, value);
        } else {
          localStorage.removeItem(`${key}_api_key`);
        }
      });
      return newKeys;
    });
  };

  const updatePreferences = (prefs: Partial<AppContextType['preferences']>) => {
    setPreferences(prev => {
      const newPrefs = { ...prev, ...prefs };
      localStorage.setItem('summary_frequency', newPrefs.summaryFrequency);
      localStorage.setItem('monitoring_depth', newPrefs.monitoringDepth);
      localStorage.setItem('alert_preferences', JSON.stringify(newPrefs.alertPreferences));
      return newPrefs;
    });
  };

  const addProject = (project: any) => {
    setProjects(prev => [...prev, project]);
  };

  const addInsight = (insight: any) => {
    setInsights(prev => [insight, ...prev]);
  };

  return (
    <AppContext.Provider value={{
      apiKeys,
      preferences,
      projects,
      insights,
      updateApiKeys,
      updatePreferences,
      addProject,
      addInsight,
    }}>
      {children}
    </AppContext.Provider>
  );
};
