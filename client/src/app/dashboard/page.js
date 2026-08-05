"use client"

import React, { useState, useCallback } from 'react'
import Sidebar from '../components/Sidebar'
import Navbar from '../components/Navbar'
import Dashboard from '../features/Dashboard'
import ApiKeys from '../features/ApiKeys'
import Documents from '../features/Documents'
import ChatbotTesting from '../features/ChatbotTesting'
import ChatHistory from '../features/ChatHistory'
import Billing from '../features/Billing'
import Settings from '../features/settings'

const Page = () => {
  const [activeTab, setActiveTab] = useState("Dashboard");
  const [isSidebarOpen, setIsSidebarOpen] = useState(false);
  const [playgroundSessionId, setPlaygroundSessionId] = useState(null);

  const handleResumeInPlayground = useCallback((sessionId) => {
    setPlaygroundSessionId(sessionId);
    setActiveTab("Playground");
  }, []);

  const handleOpenPlayground = useCallback(() => {
    setPlaygroundSessionId(null);
    setActiveTab("Playground");
  }, []);

  const handleTabChange = useCallback((tab) => {
    if (tab !== "Playground") {
      setPlaygroundSessionId(null);
    }
    setActiveTab(tab);
  }, []);

  const renderContent = () => {
    switch (activeTab) {
      case "Dashboard":
        return <Dashboard />;
      case "Documents":
        return <Documents />;
      case "API Keys":
        return <ApiKeys />;
      case "Playground":
        return (
          <ChatbotTesting
            key={playgroundSessionId || "playground-default"}
            initialSessionId={playgroundSessionId}
          />
        );
      case "Chat History":
        return (
          <ChatHistory
            onResumeInPlayground={handleResumeInPlayground}
            onOpenPlayground={handleOpenPlayground}
          />
        );
      case "Billing":
        return <Billing />;
      case "Settings":
        return <Settings />;
      default:
        return <Dashboard />;
    }
  };

  return (
    <div className='flex bg-white dark:bg-zinc-950 text-gray-900 dark:text-zinc-100 transition-colors duration-200 h-screen overflow-hidden relative'>
      <Sidebar active={activeTab} setActive={handleTabChange} isOpen={isSidebarOpen} onClose={() => setIsSidebarOpen(false)} />
      
      {/* Mobile Sidebar Overlay Backdrop */}
      {isSidebarOpen && (
        <div 
          className="fixed inset-0 z-40 bg-black/40 backdrop-blur-sm lg:hidden transition-opacity duration-300"
          onClick={() => setIsSidebarOpen(false)}
        />
      )}

      <div className='flex-1 flex flex-col bg-gray-50 dark:bg-zinc-950 h-screen transition-colors duration-200 w-full overflow-hidden relative'>
        <Navbar onMenuClick={() => setIsSidebarOpen(true)} />
        <main className="flex-1 overflow-y-auto">
          {renderContent()}
        </main>
      </div>
    </div>
  )
}

export default Page
