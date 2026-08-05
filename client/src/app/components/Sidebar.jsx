"use client";

import React, { useState, useCallback, memo } from "react";
import { Icon } from "@iconify/react";
import { useTheme } from "../utils/ThemeContext";

const NavItem = memo(({ item, isActive, onClick }) => {
  return (
    <div
      onClick={() => onClick(item.name)}
      className={`flex items-center gap-2.5 px-3 py-2 rounded-lg cursor-pointer transition-colors duration-200 
        ${isActive 
          ? "bg-black text-white dark:bg-white dark:text-black font-semibold shadow-sm" 
          : "text-gray-500 hover:bg-gray-100 dark:text-zinc-400 dark:hover:bg-zinc-900 dark:hover:text-zinc-200"}`}
    >
      <Icon icon={item.icon} className="text-lg" />
      <span className="text-sm">{item.labelOverride || item.name}</span>
    </div>
  );
});

NavItem.displayName = "NavItem";

const Sidebar = ({ active, setActive, isOpen, onClose }) => {
  const { theme, toggleTheme } = useTheme();

  const handleNavigate = (name) => {
    setActive(name);
    if (onClose) onClose();
  };

  const menuGroups = [
    {
      label: "PLATFORM",
      items: [
        { name: "Dashboard", icon: "mdi:view-dashboard" },
        { name: "Documents", icon: "mdi:file-document-multiple" },
        { name: "API Keys", icon: "mdi:key-outline" },
      ],
    },
    {
      label: "TESTING",
      items: [{ name: "Playground", icon: "mdi:robot", labelOverride: "Chatbot Testing" }],
    },
    {
      label: "INSIGHTS",
      items: [
        { name: "Analytics", icon: "mdi:chart-bar" },
        { name: "Chat History", icon: "mdi:message-text-outline" },
      ],
    },
  ];

  const footerItems = [
    { name: "Billing", icon: "mdi:credit-card" },
    { name: "Settings", icon: "mdi:cog-outline" },
  ];

  return (
    <div className={`flex flex-col w-64 h-screen border-r border-gray-200 dark:border-zinc-800 bg-white dark:bg-zinc-950 transition-transform duration-300 z-50
      fixed lg:sticky top-0 left-0 ${isOpen ? "translate-x-0" : "-translate-x-full lg:translate-x-0"}`}>
      
      <div className="p-6 flex justify-between items-center">
        <span className="font-bold text-xl text-gray-900 dark:text-zinc-100 tracking-tight">RAG PLATFORM</span>
        <button 
          onClick={onClose}
          className="lg:hidden p-1.5 border border-gray-200 dark:border-zinc-800 rounded-lg hover:bg-gray-50 dark:hover:bg-zinc-900 text-gray-500 dark:text-zinc-400 transition-colors"
        >
          <Icon icon="mdi:close" className="text-xl" />
        </button>
      </div>

      <div className="flex-1 px-4 flex flex-col gap-8 overflow-y-auto">
        {menuGroups.map((group) => (
          <div key={group.label} className="flex flex-col gap-2">
            <span className="px-3 text-xs font-bold text-gray-400 dark:text-zinc-500 uppercase tracking-wider">
              {group.label}
            </span>
            <div className="flex flex-col gap-1">
              {group.items.map((item) => (
                <NavItem
                  key={item.name}
                  item={item}
                  isActive={active === item.name} 
                  onClick={handleNavigate}
                />
              ))}
            </div>
          </div>
        ))}
      </div>

      <div className="p-4 flex flex-col gap-1 border-t border-gray-200 dark:border-zinc-800 bg-white dark:bg-zinc-950">

        {footerItems.map((item) => (
          <NavItem
            key={item.name}
            item={item}
            isActive={active === item.name} 
            onClick={handleNavigate}
          />
        ))}
      </div>
    </div>
  );
};

export default Sidebar;
