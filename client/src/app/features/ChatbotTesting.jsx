"use client";

import React, { useState, useEffect, useRef } from "react";
import { Icon } from "@iconify/react";
import { useTheme } from "../utils/ThemeContext";
import {
  ensureChatSessionsSeeded,
  getChatSessions,
  saveChatSessions,
  deleteChatSession,
  CHAT_UPDATE_EVENT,
} from "../utils/chatStorage";

const getSessionConfig = (session) => ({
  model: session?.model || "ChatGPT",
  temperature: typeof session?.temperature === "number" ? session.temperature : 0.7,
  ragEnabled: typeof session?.ragEnabled === "boolean" ? session.ragEnabled : true,
});

const ChatbotTesting = ({ initialSessionId }) => {
  const { theme } = useTheme();
  const seeded = ensureChatSessionsSeeded();
  const bootSession =
    (initialSessionId && seeded.find((s) => s.id === initialSessionId)) ||
    seeded[0] ||
    null;
  const bootConfig = getSessionConfig(bootSession);

  const [temp, setTemp] = useState(bootConfig.temperature);
  const [selectedModel, setSelectedModel] = useState(bootConfig.model);
  const [maxTokens, setMaxTokens] = useState(2048);
  const [systemPrompt, setSystemPrompt] = useState(
    "You are a helpful enterprise assistant. Use the retrieved context to answer accurately."
  );
  const [ragEnabled, setRagEnabled] = useState(bootConfig.ragEnabled);

  // Toggle states
  const [showConfig, setShowConfig] = useState(true);
  const [showHistory, setShowHistory] = useState(true);

  // Chat sessions state (seed demo data on first visit)
  const [sessions, setSessions] = useState(seeded);

  const [activeSessionId, setActiveSessionId] = useState(
    initialSessionId || bootSession?.id || null
  );

  const selectSession = (sessionId) => {
    setActiveSessionId(sessionId);
    const session = sessions.find((s) => s.id === sessionId) || getChatSessions().find((s) => s.id === sessionId);
    if (session) {
      const config = getSessionConfig(session);
      setSelectedModel(config.model);
      setTemp(config.temperature);
      setRagEnabled(config.ragEnabled);
    }
  };

  useEffect(() => {
    const handleUpdate = () => {
      setSessions(getChatSessions());
    };
    if (typeof window !== "undefined") {
      window.addEventListener(CHAT_UPDATE_EVENT, handleUpdate);
      return () => window.removeEventListener(CHAT_UPDATE_EVENT, handleUpdate);
    }
  }, []);

  const [inputMessage, setInputMessage] = useState("");
  const [isGenerating, setIsGenerating] = useState(false);
  const [historySearch, setHistorySearch] = useState("");

  const messagesEndRef = useRef(null);

  const updateAndSaveSessions = (newSessions) => {
    setSessions(newSessions);
    saveChatSessions(newSessions);
  };

  // Scroll chat to bottom on new message
  const activeSession = sessions.find((s) => s.id === activeSessionId) || sessions[0];

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [activeSession?.messages, isGenerating]);

  // Slider styling
  const percentage = (temp / 2) * 100;
  const sliderActiveColor = theme === "dark" ? "#ffffff" : "#000000";
  const sliderTrackColor = theme === "dark" ? "#27272a" : "#e5e7eb";

  // Handlers
  const handleNewChat = () => {
    const newId = `session-${Date.now()}`;
    const newSession = {
      id: newId,
      title: "New Test Chat",
      createdAt: new Date().toISOString(),
      model: selectedModel,
      temperature: temp,
      ragEnabled: ragEnabled,
      pinned: false,
      messages: [],
    };
    updateAndSaveSessions([newSession, ...sessions]);
    setActiveSessionId(newId);
  };

  const handleDeleteSession = (id, e) => {
    e?.stopPropagation();
    const updated = deleteChatSession(id);
    setSessions(updated);
    if (activeSessionId === id) {
      const next = updated[0] || null;
      setActiveSessionId(next?.id || null);
      if (next) {
        const config = getSessionConfig(next);
        setSelectedModel(config.model);
        setTemp(config.temperature);
        setRagEnabled(config.ragEnabled);
      }
    }
  };

  const handleClearChat = () => {
    if (!activeSessionId) return;
    const updated = sessions.map((s) =>
      s.id === activeSessionId ? { ...s, messages: [] } : s
    );
    updateAndSaveSessions(updated);
  };

  const handleSendMessage = (e) => {
    e?.preventDefault();
    if (!inputMessage.trim() || isGenerating) return;

    let targetSessionId = activeSessionId;
    let updatedSessions = [...sessions];

    // If no active session exists, create one
    if (!targetSessionId || !updatedSessions.some((s) => s.id === targetSessionId)) {
      targetSessionId = `session-${Date.now()}`;
      const newSession = {
        id: targetSessionId,
        title: inputMessage.slice(0, 30) + (inputMessage.length > 30 ? "..." : ""),
        createdAt: new Date().toISOString(),
        model: selectedModel,
        temperature: temp,
        ragEnabled: ragEnabled,
        pinned: false,
        messages: [],
      };
      updatedSessions = [newSession, ...updatedSessions];
    }

    const timeStr = new Date().toLocaleTimeString([], {
      hour: "2-digit",
      minute: "2-digit",
    });

    const userMsg = {
      id: `msg-${Date.now()}`,
      role: "user",
      text: inputMessage.trim(),
      timestamp: timeStr,
    };

    // Update user message and title if needed
    updatedSessions = updatedSessions.map((s) => {
      if (s.id === targetSessionId) {
        const isFirstMessage = s.messages.length === 0;
        const newTitle =
          isFirstMessage || s.title === "New Test Chat"
            ? inputMessage.slice(0, 32) + (inputMessage.length > 32 ? "..." : "")
            : s.title;

        return {
          ...s,
          title: newTitle,
          model: selectedModel,
          temperature: temp,
          ragEnabled,
          messages: [...s.messages, userMsg],
        };
      }
      return s;
    });

    updateAndSaveSessions(updatedSessions);
    setActiveSessionId(targetSessionId);
    setInputMessage("");
    setIsGenerating(true);

    // Simulate Bot Response
    setTimeout(() => {
      const botTimeStr = new Date().toLocaleTimeString([], {
        hour: "2-digit",
        minute: "2-digit",
      });

      const responseTemplates = ragEnabled
        ? [
            `According to internal documentation (evaluated via ${selectedModel}), here is the response for your query: "${userMsg.text}".`,
            `Found 2 relevant document matches in the knowledge base. The requested configuration operates under parameters (Temp: ${temp}, Model: ${selectedModel}).`,
          ]
        : [
            `Here is an general response generated without RAG context augmentation using ${selectedModel}: "${userMsg.text}".`,
          ];

      const chosenResponse =
        responseTemplates[Math.floor(Math.random() * responseTemplates.length)];

      const botMsg = {
        id: `msg-${Date.now() + 1}`,
        role: "assistant",
        text: chosenResponse,
        timestamp: botTimeStr,
        citation: ragEnabled ? "knowledge_base_retrieval_doc.pdf" : undefined,
      };

      setSessions((prevSessions) => {
        const next = prevSessions.map((s) =>
          s.id === targetSessionId
            ? { ...s, messages: [...s.messages, botMsg] }
            : s
        );
        saveChatSessions(next);
        return next;
      });
      setIsGenerating(false);
    }, 1000);
  };

  const filteredSessions = sessions.filter((s) =>
    s.title.toLowerCase().includes(historySearch.toLowerCase())
  );

  return (
    <div className="flex h-[calc(100vh-80px)] overflow-hidden text-gray-900 dark:text-zinc-200 transition-colors duration-200 relative">
      {/* Mobile Backdrops */}
      {(showHistory || showConfig) && (
        <div
          className="fixed inset-0 z-30 bg-black/40 backdrop-blur-sm lg:hidden transition-opacity duration-300"
          onClick={() => {
            setShowHistory(false);
            setShowConfig(false);
          }}
        />
      )}

      {/* 1. Left Sidebar - Chat History */}
      <div
        className={`w-72 border-r border-gray-200 dark:border-zinc-800 bg-white dark:bg-zinc-950 flex flex-col transition-all duration-300 z-40
        fixed lg:static top-0 bottom-0 left-0 ${
          showHistory ? "translate-x-0 w-72" : "-translate-x-full lg:w-0 lg:p-0 lg:border-none overflow-hidden"
        }`}
      >
        <div className="p-4 border-b border-gray-200 dark:border-zinc-800 flex items-center justify-between">
          <div className="flex items-center gap-2 font-semibold text-gray-900 dark:text-zinc-100 text-sm">
            <Icon icon="mdi:history" className="text-lg text-gray-500 dark:text-zinc-400" />
            <span>Chat History</span>
          </div>
          <div className="flex items-center gap-1">
            <button
              onClick={handleNewChat}
              className="p-1.5 text-xs font-medium bg-black dark:bg-white text-white dark:text-black rounded-lg hover:opacity-90 transition-opacity flex items-center gap-1"
              title="New Chat"
            >
              <Icon icon="mdi:plus" className="text-base" />
              <span>New</span>
            </button>
            <button
              onClick={() => setShowHistory(false)}
              className="p-1.5 border border-gray-200 dark:border-zinc-800 rounded-lg hover:bg-gray-50 dark:hover:bg-zinc-900 text-gray-500 dark:text-zinc-400 transition-colors"
              title="Close History"
            >
              <Icon icon="mdi:close" className="text-lg" />
            </button>
          </div>
        </div>

        {/* History Search */}
        <div className="p-3 border-b border-gray-100 dark:border-zinc-900">
          <div className="relative">
            <Icon
              icon="mdi:magnify"
              className="absolute left-3 top-2.5 text-gray-400 dark:text-zinc-500 text-sm"
            />
            <input
              type="text"
              placeholder="Search conversations..."
              value={historySearch}
              onChange={(e) => setHistorySearch(e.target.value)}
              className="w-full pl-8 pr-3 py-1.5 bg-gray-50 dark:bg-zinc-900 border border-gray-200 dark:border-zinc-800 rounded-lg text-xs focus:outline-none focus:ring-1 focus:ring-black dark:focus:ring-white transition-colors"
            />
          </div>
        </div>

        {/* Sessions List */}
        <div className="flex-1 overflow-y-auto p-2 space-y-1">
          {filteredSessions.length === 0 ? (
            <div className="p-6 text-center text-xs text-gray-400 dark:text-zinc-500">
              No conversations found.
            </div>
          ) : (
            filteredSessions.map((session) => {
              const isActive = session.id === activeSessionId;
              return (
                <div
                  key={session.id}
                  onClick={() => selectSession(session.id)}
                  className={`group relative flex items-center justify-between p-2.5 rounded-xl cursor-pointer text-xs transition-colors ${
                    isActive
                      ? "bg-gray-100 dark:bg-zinc-800/90 text-gray-900 dark:text-zinc-100 font-medium"
                      : "text-gray-600 dark:text-zinc-400 hover:bg-gray-50 dark:hover:bg-zinc-900/60"
                  }`}
                >
                  <div className="flex items-center gap-2.5 min-w-0 pr-6">
                    <Icon
                      icon="mdi:message-text-outline"
                      className={`text-base flex-shrink-0 ${
                        isActive ? "text-black dark:text-white" : "text-gray-400 dark:text-zinc-500"
                      }`}
                    />
                    <div className="truncate">
                      <p className="truncate">{session.title || "Untitled Chat"}</p>
                      <p className="text-[10px] text-gray-400 dark:text-zinc-500">
                        {session.messages.length} messages
                      </p>
                    </div>
                  </div>

                  <button
                    onClick={(e) => handleDeleteSession(session.id, e)}
                    className="opacity-0 group-hover:opacity-100 p-1 text-gray-400 hover:text-red-500 dark:text-zinc-500 dark:hover:text-red-400 transition-all rounded"
                    title="Delete Chat"
                  >
                    <Icon icon="mdi:trash-can-outline" className="text-sm" />
                  </button>
                </div>
              );
            })
          )}
        </div>
      </div>

      {/* 2. Middle Area - Main Sandbox Chat */}
      <div className="flex-1 flex flex-col bg-gray-50 dark:bg-zinc-950/20 transition-all duration-300 overflow-hidden">
        {/* Top Header Action Bar */}
        <div className="p-3 sm:p-4 border-b border-gray-200 dark:border-zinc-800 bg-white dark:bg-zinc-900 flex justify-between items-center px-4 sm:px-6 transition-colors">
          <div className="flex items-center gap-2 sm:gap-3">
            {/* Toggle History Button */}
            <button
              onClick={() => setShowHistory(!showHistory)}
              className={`p-1.5 sm:px-3 sm:py-1.5 border rounded-lg text-xs font-medium flex items-center gap-1.5 transition-colors cursor-pointer ${
                showHistory
                  ? "bg-gray-100 dark:bg-zinc-800 border-gray-300 dark:border-zinc-700 text-gray-900 dark:text-zinc-100"
                  : "border-gray-200 dark:border-zinc-800 text-gray-600 dark:text-zinc-400 hover:bg-gray-50 dark:hover:bg-zinc-800"
              }`}
              title="Toggle History Sidebar"
            >
              <Icon icon="mdi:history" className="text-lg" />
              <span className="hidden sm:inline">History</span>
            </button>

            <h2 className="font-semibold text-gray-900 dark:text-zinc-100 text-xs sm:text-base">
              Sandbox Playground
            </h2>

            <span className="px-2 py-0.5 bg-gray-100 dark:bg-zinc-800 text-gray-600 dark:text-zinc-400 rounded text-[10px] font-bold">
              {selectedModel}
            </span>
            {ragEnabled && (
              <span className="px-2 py-0.5 bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 border border-emerald-500/20 rounded text-[10px] font-bold uppercase animate-pulse">
                RAG Active
              </span>
            )}
          </div>

          <div className="flex items-center gap-2">
            <button
              onClick={handleClearChat}
              className="text-xs font-medium flex items-center gap-1.5 px-2.5 py-1.5 border border-gray-200 dark:border-zinc-700 text-gray-700 dark:text-zinc-300 rounded-lg hover:bg-gray-50 dark:hover:bg-zinc-800 transition-colors"
              title="Clear Active Chat Messages"
            >
              <Icon icon="mdi:trash-can-outline" className="text-base" />
              <span className="hidden sm:inline">Clear Chat</span>
            </button>

            {/* Toggle Configuration Sidebar Button */}
            <button
              onClick={() => setShowConfig(!showConfig)}
              className={`p-1.5 sm:px-3 sm:py-1.5 border rounded-lg text-xs font-medium flex items-center gap-1.5 transition-colors cursor-pointer ${
                showConfig
                  ? "bg-gray-100 dark:bg-zinc-800 border-gray-300 dark:border-zinc-700 text-gray-900 dark:text-zinc-100"
                  : "border-gray-200 dark:border-zinc-800 text-gray-600 dark:text-zinc-400 hover:bg-gray-50 dark:hover:bg-zinc-800"
              }`}
              title="Toggle Test Configuration Sidebar"
            >
              <Icon icon="mdi:tune" className="text-lg" />
              <span className="hidden sm:inline">Test Config</span>
            </button>
          </div>
        </div>

        {/* Chat Messages Feed */}
        <div className="flex-1 overflow-y-auto p-4 sm:p-8 space-y-6">
          {!activeSession || activeSession.messages.length === 0 ? (
            <div className="h-full flex flex-col items-center justify-center text-center p-6">
              <div className="w-12 h-12 rounded-2xl bg-gray-100 dark:bg-zinc-900 border border-gray-200 dark:border-zinc-800 flex items-center justify-center mb-4 text-gray-400 dark:text-zinc-500">
                <Icon icon="mdi:robot-happy-outline" className="text-2xl" />
              </div>
              <h3 className="text-base font-semibold text-gray-900 dark:text-zinc-100 mb-1">
                Start a New Test Conversation
              </h3>
              <p className="text-xs text-gray-500 dark:text-zinc-400 max-w-sm">
                Type your message below to test response parameters, retrieval context, and model configurations in real time.
              </p>
            </div>
          ) : (
            activeSession.messages.map((msg) =>
              msg.role === "user" ? (
                <div
                  key={msg.id}
                  className="flex justify-end gap-3 animate-in fade-in slide-in-from-bottom-2 duration-200"
                >
                  <div className="bg-gray-200 dark:bg-zinc-800 text-gray-900 dark:text-zinc-100 px-4 py-3 rounded-2xl rounded-tr-none max-w-xl text-sm transition-colors">
                    <p className="whitespace-pre-wrap">{msg.text}</p>
                    <span className="block text-[10px] text-gray-400 dark:text-zinc-500 text-right mt-1">
                      {msg.timestamp}
                    </span>
                  </div>
                  <div className="w-8 h-8 rounded-full bg-gray-300 dark:bg-zinc-700 flex-shrink-0 flex items-center justify-center text-xs font-bold">
                    U
                  </div>
                </div>
              ) : (
                <div
                  key={msg.id}
                  className="flex gap-3 animate-in fade-in slide-in-from-bottom-2 duration-300"
                >
                  <div className="w-8 h-8 rounded-lg bg-black dark:bg-zinc-800 flex items-center justify-center text-white text-xs flex-shrink-0">
                    <Icon icon="mdi:robot" className="dark:text-zinc-100" />
                  </div>
                  <div className="bg-black dark:bg-zinc-900 text-white dark:text-zinc-100 border border-transparent dark:border-zinc-800/80 px-6 py-5 rounded-2xl rounded-tl-none max-w-2xl text-sm shadow-xl leading-relaxed transition-colors">
                    <p className="whitespace-pre-wrap">{msg.text}</p>
                    {msg.citation && (
                      <div className="mt-3 inline-flex items-center gap-2 px-3 py-1.5 bg-gray-800 dark:bg-zinc-800/90 rounded-lg text-xs text-gray-200 dark:text-zinc-300 transition-colors">
                        <Icon icon="mdi:file-document-outline" className="text-emerald-400" />
                        <span>{msg.citation}</span>
                      </div>
                    )}
                    <span className="block text-[10px] text-gray-400 dark:text-zinc-500 mt-2">
                      {msg.timestamp}
                    </span>
                  </div>
                </div>
              )
            )
          )}

          {isGenerating && (
            <div className="flex gap-3">
              <div className="w-8 h-8 rounded-lg bg-black dark:bg-zinc-800 flex items-center justify-center text-white text-xs flex-shrink-0">
                <Icon icon="mdi:robot" className="dark:text-zinc-100 animate-spin-slow" />
              </div>
              <div className="bg-gray-100 dark:bg-zinc-800 p-3 rounded-xl flex gap-1.5 items-center transition-colors">
                <div className="w-2 h-2 bg-gray-400 dark:bg-zinc-400 rounded-full animate-bounce"></div>
                <div className="w-2 h-2 bg-gray-400 dark:bg-zinc-400 rounded-full animate-bounce [animation-delay:0.2s]"></div>
                <div className="w-2 h-2 bg-gray-400 dark:bg-zinc-400 rounded-full animate-bounce [animation-delay:0.4s]"></div>
              </div>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>

        {/* Input Area */}
        <div className="p-4 sm:p-6 pt-0">
          <form onSubmit={handleSendMessage} className="max-w-4xl mx-auto relative">
            <textarea
              value={inputMessage}
              onChange={(e) => setInputMessage(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter" && !e.shiftKey) {
                  e.preventDefault();
                  handleSendMessage();
                }
              }}
              className="w-full p-4 pr-14 bg-white dark:bg-zinc-900 border border-gray-200 dark:border-zinc-800 text-gray-900 dark:text-zinc-100 rounded-xl shadow-sm focus:outline-none focus:ring-1 focus:ring-black dark:focus:ring-white resize-none text-sm transition-colors"
              placeholder="Message the assistant... (Press Enter to send, Shift+Enter for new line)"
              rows="3"
            />
            <button
              type="submit"
              disabled={!inputMessage.trim() || isGenerating}
              className="absolute right-4 bottom-10 p-2.5 bg-black dark:bg-white text-white dark:text-black rounded-lg hover:bg-gray-800 dark:hover:bg-zinc-200 disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
            >
              <Icon icon="mdi:send" className="text-base" />
            </button>
            <p className="text-center text-[12px] text-gray-400 dark:text-zinc-500 mt-2">
              AI responses may be inaccurate. Verify information based on source documents.
            </p>
          </form>
        </div>
      </div>

      {/* 3. Right Sidebar - Test Configuration */}
      <div
        className={`w-80 border-l border-gray-200 dark:border-zinc-800 bg-white dark:bg-zinc-950 p-6 overflow-y-auto transition-all duration-300 z-40
        fixed lg:static top-0 bottom-0 right-0 ${
          showConfig ? "translate-x-0 w-80" : "translate-x-full lg:w-0 lg:p-0 lg:border-none overflow-hidden"
        }`}
      >
        <div className="flex items-center justify-between mb-8 text-gray-900 dark:text-zinc-100">
          <div className="flex items-center gap-2">
            <Icon icon="mdi:cog" className="text-lg animate-spin-slow text-gray-500 dark:text-zinc-400" />
            <h2 className="text-lg font-semibold">Test Configuration</h2>
          </div>
          {/* Close Sidebar Button for both Mobile & Desktop */}
          <button
            onClick={() => setShowConfig(false)}
            className="p-1.5 border border-gray-200 dark:border-zinc-800 rounded-lg hover:bg-gray-50 dark:hover:bg-zinc-900 text-gray-500 dark:text-zinc-400 transition-colors"
            title="Close Configuration"
          >
            <Icon icon="mdi:close" className="text-xl" />
          </button>
        </div>

        <div className="space-y-6">
          <div>
            <label className="block text-sm font-medium text-gray-700 dark:text-zinc-300 mb-2">
              Language Model
            </label>
            <select
              value={selectedModel}
              onChange={(e) => setSelectedModel(e.target.value)}
              className="w-full p-2 border border-gray-200 dark:border-zinc-700 bg-white dark:bg-zinc-900 text-gray-900 dark:text-zinc-100 rounded-lg text-sm focus:outline-none focus:ring-1 focus:ring-black dark:focus:ring-white transition-colors"
            >
              <option value="ChatGPT">ChatGPT</option>
              <option value="GEMINI">GEMINI</option>
              <option value="XAI">XAI</option>
            </select>
          </div>

          <div>
            <div className="flex justify-between mb-2">
              <label className="text-sm font-medium text-gray-700 dark:text-zinc-300">
                Temperature
              </label>
              <span className="text-sm text-gray-500 dark:text-zinc-400">{temp.toFixed(1)}</span>
            </div>
            <input
              type="range"
              min="0"
              max="2"
              step="0.1"
              value={temp}
              onChange={(e) => setTemp(parseFloat(e.target.value))}
              className="w-full h-2 bg-gray-200 dark:bg-zinc-800 rounded-lg appearance-none cursor-pointer accent-black dark:accent-white"
              style={{
                background: `linear-gradient(to right, ${sliderActiveColor} ${percentage}%, ${sliderTrackColor} ${percentage}%)`,
              }}
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 dark:text-zinc-300 mb-2">
              Max Tokens
            </label>
            <input
              type="number"
              value={maxTokens}
              onChange={(e) => setMaxTokens(Number(e.target.value))}
              className="w-full p-2 border border-gray-200 dark:border-zinc-700 bg-white dark:bg-zinc-900 text-gray-900 dark:text-zinc-100 rounded-lg text-sm focus:outline-none focus:ring-1 focus:ring-black dark:focus:ring-white transition-colors"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 dark:text-zinc-300 mb-2">
              System Prompt
            </label>
            <textarea
              rows="4"
              value={systemPrompt}
              onChange={(e) => setSystemPrompt(e.target.value)}
              className="w-full p-3 border border-gray-200 dark:border-zinc-700 bg-white dark:bg-zinc-900 text-gray-900 dark:text-zinc-100 rounded-lg text-sm focus:outline-none focus:ring-1 focus:ring-black dark:focus:ring-white resize-none transition-colors"
            ></textarea>
          </div>

          <div
            onClick={() => setRagEnabled(!ragEnabled)}
            className="flex items-center justify-between p-3 bg-gray-50 dark:bg-zinc-900/60 border border-gray-100 dark:border-zinc-800 rounded-xl cursor-pointer select-none transition-colors"
          >
            <div>
              <p className="text-sm font-semibold text-gray-900 dark:text-zinc-200">Retrieval (RAG)</p>
              <p className="text-xs text-gray-400 dark:text-zinc-500">Inject documents context</p>
            </div>
            <div
              className={`w-10 h-5 rounded-full relative transition-colors ${
                ragEnabled ? "bg-black dark:bg-white" : "bg-gray-300 dark:bg-zinc-700"
              }`}
            >
              <div
                className={`absolute top-1 w-3 h-3 rounded-full transition-all ${
                  ragEnabled
                    ? "right-1 bg-white dark:bg-zinc-950"
                    : "left-1 bg-white dark:bg-zinc-950"
                }`}
              ></div>
            </div>
          </div>

          <button className="w-full py-2.5 border border-gray-200 dark:border-zinc-700 text-gray-700 dark:text-zinc-300 rounded-lg text-sm font-medium flex items-center justify-center gap-2 hover:bg-gray-50 dark:hover:bg-zinc-800 transition-colors">
            <Icon icon="mdi:floppy" className="text-lg" /> Save Preset
          </button>
        </div>
      </div>
    </div>
  );
};

export default ChatbotTesting;


