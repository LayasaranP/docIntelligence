"use client";

import React, { useState, useCallback, memo } from "react";
import { Icon } from "@iconify/react";

const NavItem = memo(({ item, isActive, onClick }) => {
  
  return (
    <div
      onClick={() => onClick(item.name)}
      className={`flex items-center gap-2 px-3 py-2 rounded-lg cursor-pointer transition-colors duration-200 
        ${isActive ? "bg-black text-white" : "text-gray-500 hover:bg-gray-200"}`}
    >
      <Icon icon={item.icon} className="text-lg" />
      <span className="text-sm">{item.labelOverride || item.name}</span>
    </div>
  );
});

NavItem.displayName = "NavItem";

const Sidebar = () => {
  const [active, setActive] = useState("Dashboard");

  const handleNavigate = useCallback((name) => {
    setActive(name);
  }, []);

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
    <div className="flex flex-col w-64 h-screen border-r border-gray-300">
      <div className="p-6 font-bold text-lg">RAG PLATFORM</div>

      <div className="flex-1 px-4 flex flex-col gap-8">
        {menuGroups.map((group) => (
          <div key={group.label} className="flex flex-col gap-2">
            <span className="px-3 text-xs font-semibold text-gray-600 uppercase">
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
      <div className="p-4 flex flex-col gap-1 border-t border-gray-300">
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


