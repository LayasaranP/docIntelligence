import React from "react";
import { Icon } from "@iconify/react";
import { useTheme } from "../utils/ThemeContext";

const Navbar = ({ onMenuClick }) => {
  const { theme, toggleTheme } = useTheme();

  return (
    <div className="flex items-center justify-between px-6 lg:px-8 bg-white/80 dark:bg-zinc-950/80 backdrop-blur-md h-20 w-full border-b border-gray-100 dark:border-zinc-900 sticky top-0 z-30 transition-colors duration-200">
      
      <div className="flex items-center gap-3">
        {/* Hamburger toggle button on mobile */}
        <button 
          onClick={onMenuClick}
          className="lg:hidden p-2 border border-gray-200 dark:border-zinc-800 rounded-xl hover:bg-gray-50 dark:hover:bg-zinc-900 text-gray-500 dark:text-zinc-400 transition-colors cursor-pointer"
        >
          <Icon icon="mdi:menu" className="text-2xl" />
        </button>

        {/* Search Bar Container */}
        <div className="relative flex items-center group">
          <Icon 
            icon="mdi:magnify" 
            className="absolute left-4 text-xl text-gray-400 group-focus-within:text-black dark:group-focus-within:text-white transition-colors" 
          />
          <input
            type="text"
            placeholder="Search documents..."
            className="bg-gray-100 dark:bg-zinc-900 text-gray-900 dark:text-zinc-100 rounded-full py-2 pl-12 pr-5 w-44 sm:w-60 md:w-80 outline-none focus:bg-gray-200 dark:focus:bg-zinc-800 focus:ring-1 focus:ring-gray-300 dark:focus:ring-zinc-700 transition-all text-sm"
          />
        </div>
      </div>

      {/* Right Side Actions */}
      <div className="flex items-center gap-2 sm:gap-3">
        
        {/* Theme Toggle Button */}
        <button 
          onClick={toggleTheme}
          className="p-2 border border-gray-200 dark:border-zinc-800 rounded-xl hover:bg-gray-50 dark:hover:bg-zinc-900 transition-colors text-gray-600 dark:text-zinc-400 cursor-pointer"
          title={theme === "dark" ? "Switch to Light Mode" : "Switch to Dark Mode"}
        >
          <Icon icon={theme === "dark" ? "mdi:weather-sunny" : "mdi:weather-night"} className="text-xl sm:text-2xl" />
        </button>

        {/* Notification Button */}
        <button className="p-2 border border-gray-200 dark:border-zinc-800 rounded-xl hover:bg-gray-50 dark:hover:bg-zinc-900 transition-colors text-gray-600 dark:text-zinc-400 cursor-pointer">
          <Icon icon="mdi:bell-outline" className="text-xl sm:text-2xl" />
        </button>

        {/* User Profile Dropdown */}
        <div className="flex items-center gap-1.5 sm:gap-2 border border-gray-200 dark:border-zinc-800 rounded-full py-1.5 pl-2 pr-3 sm:pr-4 hover:bg-gray-50 dark:hover:bg-zinc-900 cursor-pointer transition-colors text-gray-700 dark:text-zinc-300">
          <div className="w-7 h-7 sm:w-8 sm:h-8 rounded-full bg-gray-200 dark:bg-zinc-800 flex items-center justify-center overflow-hidden">
            <Icon
              icon="mdi:account-circle"
              className="text-2xl sm:text-3xl text-gray-500 dark:text-zinc-400"
            />
          </div>
          <span className="text-xs sm:text-sm font-medium hidden xs:inline">John Doe</span>
          <Icon icon="mdi:chevron-down" className="text-gray-400 dark:text-zinc-500 text-sm sm:text-base" />
        </div>
        
      </div>
    </div>
  );
};

export default Navbar;