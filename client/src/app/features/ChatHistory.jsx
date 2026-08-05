"use client";

import React, { useState, useEffect, useMemo } from "react";
import { Icon } from "@iconify/react";
import {
  ensureChatSessionsSeeded,
  getChatSessions,
  deleteChatSession,
  togglePinSession,
  clearAllSessions,
  CHAT_UPDATE_EVENT,
} from "../utils/chatStorage";

const sortSessions = (list) =>
  [...list].sort((a, b) => {
    if (Boolean(a.pinned) !== Boolean(b.pinned)) {
      return a.pinned ? -1 : 1;
    }
    return new Date(b.createdAt || 0) - new Date(a.createdAt || 0);
  });

const ChatHistory = ({ onResumeInPlayground, onOpenPlayground }) => {
  const [sessions, setSessions] = useState(() => sortSessions(ensureChatSessionsSeeded()));
  const [activeSessionId, setActiveSessionId] = useState(() => {
    const data = sortSessions(ensureChatSessionsSeeded());
    return data[0]?.id ?? null;
  });
  const [searchQuery, setSearchQuery] = useState("");
  const [selectedModel, setSelectedModel] = useState("ALL");
  const [selectedRag, setSelectedRag] = useState("ALL");
  const [showPinnedOnly, setShowPinnedOnly] = useState(false);
  const [showMobileList, setShowMobileList] = useState(true);
  const [confirmClearModal, setConfirmClearModal] = useState(false);

  useEffect(() => {
    const handleUpdate = () => {
      setSessions(sortSessions(getChatSessions()));
    };

    if (typeof window !== "undefined") {
      window.addEventListener(CHAT_UPDATE_EVENT, handleUpdate);
      return () => {
        window.removeEventListener(CHAT_UPDATE_EVENT, handleUpdate);
      };
    }
  }, []);

  // Derive a valid selection without syncing via effects
  const resolvedActiveId = useMemo(() => {
    if (sessions.length === 0) return null;
    if (sessions.some((s) => s.id === activeSessionId)) return activeSessionId;
    return sessions[0].id;
  }, [sessions, activeSessionId]);

  // Metric computations
  const metrics = useMemo(() => {
    const totalSessions = sessions.length;
    const totalMessages = sessions.reduce((acc, s) => acc + (s.messages?.length || 0), 0);
    const ragCount = sessions.filter((s) => s.ragEnabled).length;
    const ragRatio = totalSessions > 0 ? Math.round((ragCount / totalSessions) * 100) : 0;

    const modelCounts = sessions.reduce((acc, s) => {
      const m = s.model || "ChatGPT";
      acc[m] = (acc[m] || 0) + 1;
      return acc;
    }, {});

    let topModel = "N/A";
    let maxCount = 0;
    Object.entries(modelCounts).forEach(([m, count]) => {
      if (count > maxCount) {
        maxCount = count;
        topModel = m;
      }
    });

    return { totalSessions, totalMessages, ragRatio, topModel };
  }, [sessions]);

  // Filtered + sorted sessions (pinned first, then newest)
  const filteredSessions = useMemo(() => {
    const filtered = sessions.filter((session) => {
      if (showPinnedOnly && !session.pinned) return false;

      if (selectedModel !== "ALL" && session.model?.toUpperCase() !== selectedModel.toUpperCase()) {
        return false;
      }

      if (selectedRag === "RAG" && !session.ragEnabled) return false;
      if (selectedRag === "STANDARD" && session.ragEnabled) return false;

      if (searchQuery.trim() !== "") {
        const q = searchQuery.toLowerCase();
        const titleMatch = session.title?.toLowerCase().includes(q);
        const messageMatch = session.messages?.some((m) =>
          m.text?.toLowerCase().includes(q)
        );
        if (!titleMatch && !messageMatch) return false;
      }

      return true;
    });

    return sortSessions(filtered);
  }, [sessions, searchQuery, selectedModel, selectedRag, showPinnedOnly]);

  const activeSession = sessions.find((s) => s.id === resolvedActiveId) || null;

  // Handlers
  const handleDeleteSession = (id, e) => {
    e?.stopPropagation();
    const updated = sortSessions(deleteChatSession(id));
    setSessions(updated);
    if (activeSessionId === id) {
      setActiveSessionId(updated.length > 0 ? updated[0].id : null);
    }
  };

  const handleTogglePin = (id, e) => {
    e?.stopPropagation();
    const updated = sortSessions(togglePinSession(id));
    setSessions(updated);
  };

  const handleClearAll = () => {
    clearAllSessions();
    setSessions([]);
    setActiveSessionId(null);
    setConfirmClearModal(false);
  };

  const exportAsJSON = (session) => {
    if (!session) return;
    const blob = new Blob([JSON.stringify(session, null, 2)], {
      type: "application/json",
    });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `chat-transcript-${session.id}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const exportAsMarkdown = (session) => {
    if (!session) return;
    let md = `# Chat Transcript: ${session.title}\n\n`;
    md += `- **Date**: ${new Date(session.createdAt).toLocaleString()}\n`;
    md += `- **Model**: ${session.model}\n`;
    md += `- **Temperature**: ${session.temperature}\n`;
    md += `- **RAG Enabled**: ${session.ragEnabled ? "Yes" : "No"}\n\n`;
    md += `---\n\n`;

    session.messages.forEach((msg) => {
      const sender = msg.role === "user" ? "User" : `Assistant (${session.model})`;
      md += `### ${sender} [${msg.timestamp}]\n\n${msg.text}\n\n`;
      if (msg.citation) {
        md += `*Citation*: \`${msg.citation}\`\n\n`;
      }
    });

    const blob = new Blob([md], { type: "text/markdown" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `chat-transcript-${session.id}.md`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="p-4 sm:p-8 space-y-6 max-w-7xl mx-auto min-h-screen">
      {/* Top Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-gray-900 dark:text-zinc-100 flex items-center gap-2">
            <Icon icon="mdi:message-text-outline" className="text-2xl text-black dark:text-white" />
            Chat History & Analytics
          </h1>
          <p className="text-sm text-gray-500 dark:text-zinc-400 mt-1">
            Review past test sessions, analyze document citations, export transcripts, and resume conversations.
          </p>
        </div>

        <div className="flex items-center gap-2">
          {onOpenPlayground && (
            <button
              onClick={onOpenPlayground}
              className="px-3.5 py-2 text-xs font-semibold bg-black dark:bg-white text-white dark:text-black rounded-xl hover:opacity-90 transition-opacity flex items-center gap-1.5 cursor-pointer shadow-sm"
            >
              <Icon icon="mdi:robot" className="text-base" />
              <span>Open Playground</span>
            </button>
          )}
          {sessions.length > 0 && (
            <button
              onClick={() => setConfirmClearModal(true)}
              className="px-3.5 py-2 text-xs font-medium border border-red-200 dark:border-red-900/50 text-red-600 dark:text-red-400 hover:bg-red-50 dark:hover:bg-red-950/30 rounded-xl transition-colors flex items-center gap-1.5 cursor-pointer"
            >
              <Icon icon="mdi:trash-can-outline" className="text-base" />
              <span>Clear History</span>
            </button>
          )}
        </div>
      </div>

      {/* Global empty state when no sessions exist at all */}
      {sessions.length === 0 && (
        <div className="bg-white dark:bg-zinc-900 border border-gray-200 dark:border-zinc-800 rounded-2xl shadow-sm p-10 sm:p-14 text-center">
          <div className="w-16 h-16 mx-auto mb-4 rounded-2xl bg-gray-100 dark:bg-zinc-800 flex items-center justify-center text-gray-400 dark:text-zinc-500">
            <Icon icon="mdi:message-off-outline" className="text-3xl" />
          </div>
          <h2 className="text-lg font-bold text-gray-900 dark:text-zinc-100 mb-2">
            No chat history yet
          </h2>
          <p className="text-sm text-gray-500 dark:text-zinc-400 max-w-md mx-auto mb-6">
            Conversations from the Chatbot Testing playground will appear here. Start a test chat to build your history, then review, pin, export, or resume sessions.
          </p>
          {onOpenPlayground && (
            <button
              onClick={onOpenPlayground}
              className="inline-flex items-center gap-2 px-5 py-2.5 text-sm font-semibold bg-black dark:bg-white text-white dark:text-black rounded-xl hover:opacity-90 transition-opacity cursor-pointer"
            >
              <Icon icon="mdi:play-circle-outline" className="text-lg" />
              Start in Playground
            </button>
          )}
        </div>
      )}

      {sessions.length > 0 && (
      <>
      {/* Analytics Summary Cards */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div className="p-4 rounded-2xl bg-white dark:bg-zinc-900 border border-gray-200 dark:border-zinc-800 shadow-sm flex items-center gap-3">
          <div className="p-3 rounded-xl bg-blue-500/10 text-blue-600 dark:text-blue-400">
            <Icon icon="mdi:forum-outline" className="text-xl" />
          </div>
          <div>
            <p className="text-xs font-medium text-gray-500 dark:text-zinc-400">Total Conversations</p>
            <p className="text-xl font-bold text-gray-900 dark:text-zinc-100">{metrics.totalSessions}</p>
          </div>
        </div>

        <div className="p-4 rounded-2xl bg-white dark:bg-zinc-900 border border-gray-200 dark:border-zinc-800 shadow-sm flex items-center gap-3">
          <div className="p-3 rounded-xl bg-purple-500/10 text-purple-600 dark:text-purple-400">
            <Icon icon="mdi:message-outline" className="text-xl" />
          </div>
          <div>
            <p className="text-xs font-medium text-gray-500 dark:text-zinc-400">Total Messages</p>
            <p className="text-xl font-bold text-gray-900 dark:text-zinc-100">{metrics.totalMessages}</p>
          </div>
        </div>

        <div className="p-4 rounded-2xl bg-white dark:bg-zinc-900 border border-gray-200 dark:border-zinc-800 shadow-sm flex items-center gap-3">
          <div className="p-3 rounded-xl bg-emerald-500/10 text-emerald-600 dark:text-emerald-400">
            <Icon icon="mdi:file-document-check-outline" className="text-xl" />
          </div>
          <div>
            <p className="text-xs font-medium text-gray-500 dark:text-zinc-400">RAG Coverage</p>
            <p className="text-xl font-bold text-gray-900 dark:text-zinc-100">{metrics.ragRatio}%</p>
          </div>
        </div>

        <div className="p-4 rounded-2xl bg-white dark:bg-zinc-900 border border-gray-200 dark:border-zinc-800 shadow-sm flex items-center gap-3">
          <div className="p-3 rounded-xl bg-amber-500/10 text-amber-600 dark:text-amber-400">
            <Icon icon="mdi:cpu-64-bit" className="text-xl" />
          </div>
          <div>
            <p className="text-xs font-medium text-gray-500 dark:text-zinc-400">Primary Model</p>
            <p className="text-xl font-bold text-gray-900 dark:text-zinc-100">{metrics.topModel}</p>
          </div>
        </div>
      </div>

      {/* Main Container - Filter Bar & Master Detail */}
      <div className="bg-white dark:bg-zinc-900 border border-gray-200 dark:border-zinc-800 rounded-2xl shadow-sm overflow-hidden flex flex-col min-h-[600px]">
        {/* Filter Toolbar */}
        <div className="p-4 border-b border-gray-200 dark:border-zinc-800 flex flex-wrap items-center justify-between gap-3 bg-gray-50/50 dark:bg-zinc-900/50">
          <div className="flex items-center gap-2 flex-1 min-w-[240px]">
            <div className="relative w-full max-w-sm">
              <Icon
                icon="mdi:magnify"
                className="absolute left-3 top-2.5 text-gray-400 dark:text-zinc-500 text-sm"
              />
              <input
                type="text"
                placeholder="Search history by keyword..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="w-full pl-9 pr-3 py-1.5 bg-white dark:bg-zinc-950 border border-gray-200 dark:border-zinc-800 rounded-xl text-xs text-gray-900 dark:text-zinc-100 focus:outline-none focus:ring-1 focus:ring-black dark:focus:ring-white transition-colors"
              />
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-2 text-xs">
            {/* Model Filter */}
            <select
              value={selectedModel}
              onChange={(e) => setSelectedModel(e.target.value)}
              className="px-3 py-1.5 bg-white dark:bg-zinc-950 border border-gray-200 dark:border-zinc-800 text-gray-700 dark:text-zinc-300 rounded-xl focus:outline-none focus:ring-1 focus:ring-black dark:focus:ring-white transition-colors cursor-pointer"
            >
              <option value="ALL">All Models</option>
              <option value="ChatGPT">ChatGPT</option>
              <option value="GEMINI">GEMINI</option>
              <option value="XAI">XAI</option>
            </select>

            {/* RAG Filter */}
            <select
              value={selectedRag}
              onChange={(e) => setSelectedRag(e.target.value)}
              className="px-3 py-1.5 bg-white dark:bg-zinc-950 border border-gray-200 dark:border-zinc-800 text-gray-700 dark:text-zinc-300 rounded-xl focus:outline-none focus:ring-1 focus:ring-black dark:focus:ring-white transition-colors cursor-pointer"
            >
              <option value="ALL">All Context Modes</option>
              <option value="RAG">RAG Active</option>
              <option value="STANDARD">Standard Mode</option>
            </select>

            {/* Pinned Toggle */}
            <button
              onClick={() => setShowPinnedOnly(!showPinnedOnly)}
              className={`px-3 py-1.5 rounded-xl border flex items-center gap-1.5 transition-colors cursor-pointer ${
                showPinnedOnly
                  ? "bg-amber-500/10 border-amber-500/30 text-amber-600 dark:text-amber-400 font-semibold"
                  : "bg-white dark:bg-zinc-950 border-gray-200 dark:border-zinc-800 text-gray-600 dark:text-zinc-400 hover:bg-gray-100 dark:hover:bg-zinc-800"
              }`}
            >
              <Icon
                icon={showPinnedOnly ? "mdi:star" : "mdi:star-outline"}
                className={`text-sm ${showPinnedOnly ? "text-amber-500" : ""}`}
              />
              <span>Pinned</span>
            </button>
          </div>
        </div>

        {/* Content Body */}
        <div className="flex-1 flex flex-col md:flex-row overflow-hidden relative">
          {/* Mobile Toggle Drawer Button */}
          <div className="md:hidden p-3 border-b border-gray-200 dark:border-zinc-800 bg-white dark:bg-zinc-900 flex justify-between items-center">
            <button
              onClick={() => setShowMobileList(!showMobileList)}
              className="text-xs font-medium flex items-center gap-1.5 px-3 py-1.5 border border-gray-200 dark:border-zinc-800 rounded-lg text-gray-700 dark:text-zinc-300"
            >
              <Icon icon="mdi:format-list-bulleted" className="text-base" />
              <span>{showMobileList ? "Hide List" : "Show Conversations"}</span>
            </button>

            <span className="text-xs text-gray-400 dark:text-zinc-500">
              {filteredSessions.length} session{filteredSessions.length !== 1 ? "s" : ""}
            </span>
          </div>

          {/* Left Session List */}
          <div
            className={`w-full md:w-80 border-r border-gray-200 dark:border-zinc-800 flex flex-col bg-white dark:bg-zinc-950 transition-all ${
              showMobileList ? "block" : "hidden md:flex"
            }`}
          >
            <div className="flex-1 overflow-y-auto p-2 space-y-1.5 max-h-[600px] md:max-h-none">
              {filteredSessions.length === 0 ? (
                <div className="p-8 text-center text-xs text-gray-400 dark:text-zinc-500">
                  <Icon icon="mdi:folder-search-outline" className="text-3xl mx-auto mb-2 opacity-50" />
                  <p>No matching conversations found.</p>
                </div>
              ) : (
                filteredSessions.map((session) => {
                  const isActive = session.id === resolvedActiveId;
                  const dateStr = session.createdAt
                    ? new Date(session.createdAt).toLocaleDateString([], {
                        month: "short",
                        day: "numeric",
                      })
                    : "";

                  return (
                    <div
                      key={session.id}
                      onClick={() => {
                        setActiveSessionId(session.id);
                        setShowMobileList(false);
                      }}
                      className={`group relative p-3 rounded-xl cursor-pointer text-xs transition-all border ${
                        isActive
                          ? "bg-gray-100 dark:bg-zinc-800/90 border-gray-300 dark:border-zinc-700 text-gray-900 dark:text-zinc-100 font-medium shadow-sm"
                          : "border-transparent text-gray-600 dark:text-zinc-400 hover:bg-gray-50 dark:hover:bg-zinc-900/60"
                      }`}
                    >
                      <div className="flex items-start justify-between gap-2 mb-1.5">
                        <div className="flex items-center gap-1.5 min-w-0 pr-4">
                          <Icon
                            icon="mdi:message-text-outline"
                            className={`text-base flex-shrink-0 ${
                              isActive ? "text-black dark:text-white" : "text-gray-400 dark:text-zinc-500"
                            }`}
                          />
                          <p className="font-semibold truncate text-xs text-gray-900 dark:text-zinc-100">
                            {session.title || "Untitled Chat"}
                          </p>
                        </div>

                        <button
                          onClick={(e) => handleTogglePin(session.id, e)}
                          className={`p-1 hover:text-amber-500 transition-colors ${
                            session.pinned
                              ? "text-amber-500 opacity-100"
                              : "text-gray-300 dark:text-zinc-600 opacity-0 group-hover:opacity-100"
                          }`}
                          title={session.pinned ? "Unpin session" : "Pin session"}
                        >
                          <Icon icon={session.pinned ? "mdi:star" : "mdi:star-outline"} className="text-sm" />
                        </button>
                      </div>

                      <div className="flex items-center justify-between text-[11px] text-gray-400 dark:text-zinc-500">
                        <div className="flex items-center gap-1.5">
                          <span className="px-1.5 py-0.5 rounded bg-gray-200 dark:bg-zinc-800 text-gray-700 dark:text-zinc-300 font-medium text-[10px]">
                            {session.model || "ChatGPT"}
                          </span>
                          {session.ragEnabled && (
                            <span className="px-1.5 py-0.5 rounded bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 font-bold text-[10px]">
                              RAG
                            </span>
                          )}
                        </div>

                        <div className="flex items-center gap-2">
                          <span>{session.messages?.length || 0} msgs</span>
                          <span>•</span>
                          <span>{dateStr}</span>

                          <button
                            onClick={(e) => handleDeleteSession(session.id, e)}
                            className="p-1 opacity-0 group-hover:opacity-100 text-gray-400 hover:text-red-500 dark:text-zinc-500 dark:hover:text-red-400 transition-opacity rounded"
                            title="Delete Session"
                          >
                            <Icon icon="mdi:trash-can-outline" className="text-sm" />
                          </button>
                        </div>
                      </div>
                    </div>
                  );
                })
              )}
            </div>
          </div>

          {/* Right Detailed Conversation Feed */}
          <div className="flex-1 flex flex-col bg-gray-50/50 dark:bg-zinc-950/40">
            {!activeSession ? (
              <div className="flex-1 flex flex-col items-center justify-center p-8 text-center">
                <div className="w-14 h-14 rounded-2xl bg-gray-100 dark:bg-zinc-900 border border-gray-200 dark:border-zinc-800 flex items-center justify-center mb-4 text-gray-400 dark:text-zinc-500">
                  <Icon icon="mdi:message-text-outline" className="text-3xl" />
                </div>
                <h3 className="text-base font-semibold text-gray-900 dark:text-zinc-100 mb-1">
                  Select a Conversation
                </h3>
                <p className="text-xs text-gray-500 dark:text-zinc-400 max-w-sm">
                  Choose a session from the list on the left to inspect detailed messages, document citations, and export logs.
                </p>
              </div>
            ) : (
              <>
                {/* Header Bar for Active Session */}
                <div className="p-4 border-b border-gray-200 dark:border-zinc-800 bg-white dark:bg-zinc-900 flex flex-wrap items-center justify-between gap-3">
                  <div>
                    <div className="flex items-center gap-2">
                      <h2 className="text-base font-bold text-gray-900 dark:text-zinc-100">
                        {activeSession.title}
                      </h2>
                      <button
                        onClick={(e) => handleTogglePin(activeSession.id, e)}
                        className={`p-1 transition-colors ${
                          activeSession.pinned ? "text-amber-500" : "text-gray-400 hover:text-amber-500"
                        }`}
                        title="Toggle Pin"
                      >
                        <Icon icon={activeSession.pinned ? "mdi:star" : "mdi:star-outline"} className="text-base" />
                      </button>
                    </div>

                    <div className="flex items-center gap-2 mt-1 text-xs text-gray-500 dark:text-zinc-400">
                      <span>Created: {new Date(activeSession.createdAt).toLocaleString()}</span>
                      <span>•</span>
                      <span className="font-semibold text-gray-700 dark:text-zinc-300">
                        Model: {activeSession.model}
                      </span>
                      <span>•</span>
                      <span>Temp: {activeSession.temperature}</span>
                    </div>
                  </div>

                  {/* Actions Toolbar */}
                  <div className="flex items-center gap-2">
                    {/* Resume in Playground Button */}
                    {onResumeInPlayground && (
                      <button
                        onClick={() => onResumeInPlayground(activeSession.id)}
                        className="px-3 py-1.5 text-xs font-semibold bg-black dark:bg-white text-white dark:text-black rounded-xl hover:opacity-90 transition-opacity flex items-center gap-1.5 shadow-sm cursor-pointer"
                        title="Continue this conversation in Playground"
                      >
                        <Icon icon="mdi:play-circle-outline" className="text-base" />
                        <span>Resume Chat</span>
                      </button>
                    )}

                    {/* Export Dropdown / Buttons */}
                    <div className="flex items-center border border-gray-200 dark:border-zinc-800 rounded-xl overflow-hidden bg-white dark:bg-zinc-950">
                      <button
                        onClick={() => exportAsMarkdown(activeSession)}
                        className="px-2.5 py-1.5 text-xs text-gray-700 dark:text-zinc-300 hover:bg-gray-100 dark:hover:bg-zinc-800 transition-colors flex items-center gap-1 border-r border-gray-200 dark:border-zinc-800"
                        title="Export Markdown"
                      >
                        <Icon icon="mdi:language-markdown" className="text-base text-blue-500" />
                        <span>.MD</span>
                      </button>

                      <button
                        onClick={() => exportAsJSON(activeSession)}
                        className="px-2.5 py-1.5 text-xs text-gray-700 dark:text-zinc-300 hover:bg-gray-100 dark:hover:bg-zinc-800 transition-colors flex items-center gap-1"
                        title="Export JSON"
                      >
                        <Icon icon="mdi:code-json" className="text-base text-amber-500" />
                        <span>.JSON</span>
                      </button>
                    </div>

                    <button
                      onClick={(e) => handleDeleteSession(activeSession.id, e)}
                      className="p-1.5 border border-gray-200 dark:border-zinc-800 text-gray-400 hover:text-red-500 dark:hover:text-red-400 rounded-xl hover:bg-gray-100 dark:hover:bg-zinc-800 transition-colors"
                      title="Delete Conversation"
                    >
                      <Icon icon="mdi:trash-can-outline" className="text-base" />
                    </button>
                  </div>
                </div>

                {/* Messages List */}
                <div className="flex-1 overflow-y-auto p-4 sm:p-6 space-y-6 max-h-[550px]">
                  {activeSession.messages.length === 0 ? (
                    <div className="p-8 text-center text-xs text-gray-400 dark:text-zinc-500">
                      No messages recorded in this test session.
                    </div>
                  ) : (
                    activeSession.messages.map((msg) =>
                      msg.role === "user" ? (
                        <div key={msg.id} className="flex justify-end gap-3">
                          <div className="bg-gray-200 dark:bg-zinc-800 text-gray-900 dark:text-zinc-100 px-4 py-3 rounded-2xl rounded-tr-none max-w-xl text-sm shadow-xs">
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
                        <div key={msg.id} className="flex gap-3">
                          <div className="w-8 h-8 rounded-lg bg-black dark:bg-zinc-800 flex items-center justify-center text-white text-xs flex-shrink-0">
                            <Icon icon="mdi:robot" className="dark:text-zinc-100" />
                          </div>
                          <div className="bg-black dark:bg-zinc-900 text-white dark:text-zinc-100 border border-transparent dark:border-zinc-800 px-6 py-5 rounded-2xl rounded-tl-none max-w-2xl text-sm shadow-xl leading-relaxed">
                            <p className="whitespace-pre-wrap">{msg.text}</p>
                            {msg.citation && (
                              <div className="mt-3 inline-flex items-center gap-2 px-3 py-1.5 bg-gray-800 dark:bg-zinc-800/90 rounded-lg text-xs text-gray-200 dark:text-zinc-300">
                                <Icon icon="mdi:file-document-outline" className="text-emerald-400" />
                                <span>Citation: {msg.citation}</span>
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
                </div>
              </>
            )}
          </div>
        </div>
      </div>
      </>
      )}

      {/* Clear All Confirmation Modal */}
      {confirmClearModal && (
        <div className="fixed inset-0 z-50 bg-black/50 backdrop-blur-xs flex items-center justify-center p-4">
          <div className="bg-white dark:bg-zinc-900 border border-gray-200 dark:border-zinc-800 rounded-2xl max-w-md w-full p-6 shadow-2xl space-y-4">
            <div className="flex items-center gap-3 text-red-600 dark:text-red-400">
              <Icon icon="mdi:alert-circle-outline" className="text-3xl" />
              <h3 className="text-lg font-bold text-gray-900 dark:text-zinc-100">Clear All Chat History?</h3>
            </div>
            <p className="text-xs text-gray-500 dark:text-zinc-400 leading-relaxed">
              Are you sure you want to permanently delete all chat history sessions? This action cannot be undone.
            </p>
            <div className="flex justify-end gap-2 pt-2">
              <button
                onClick={() => setConfirmClearModal(false)}
                className="px-4 py-2 text-xs font-medium border border-gray-200 dark:border-zinc-700 rounded-xl hover:bg-gray-50 dark:hover:bg-zinc-800 text-gray-700 dark:text-zinc-300 transition-colors"
              >
                Cancel
              </button>
              <button
                onClick={handleClearAll}
                className="px-4 py-2 text-xs font-medium bg-red-600 hover:bg-red-700 text-white rounded-xl transition-colors"
              >
                Yes, Delete All
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default ChatHistory;
