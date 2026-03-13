import React from "react";
import { Icon } from "@iconify/react";

const Navbar = () => {
  return (
    <div className="flex items-center justify-between px-8 bg-white h-20 w-full border-b border-gray-100">
      
      {/* Search Bar Container */}
      <div className="relative flex items-center group">
        <Icon 
          icon="mdi:magnify" 
          className="absolute left-4 text-xl text-gray-400 group-focus-within:text-black transition-colors" 
        />
        <input
          type="text"
          placeholder="Search documents, analytics..."
          className="bg-gray-100 rounded-full py-2 pl-12 pr-5 w-80 lg:w-112.5 outline-none focus:bg-gray-200 focus:ring-1 focus:ring-gray-300 transition-all text-sm"
        />
      </div>

      {/* Right Side Actions */}
      <div className="flex items-center gap-3">
        
        {/* Notification Button */}
        <button className="p-2 border border-gray-200 rounded-xl hover:bg-gray-50 transition-colors text-gray-600">
          <Icon icon="mdi:bell-outline" className="text-2xl" />
        </button>

        {/* User Profile Dropdown */}
        <div className="flex items-center gap-2 border border-gray-200 rounded-full py-1.5 pl-2 pr-4 hover:bg-gray-50 cursor-pointer transition-colors">
          <div className="w-8 h-8 rounded-full bg-gray-200 flex items-center justify-center overflow-hidden">
            <Icon
              icon="mdi:account-circle"
              className="text-3xl text-gray-500"
            />
          </div>
          <span className="text-sm font-medium text-gray-700">John Doe</span>
          <Icon icon="mdi:chevron-down" className="text-gray-400" />
        </div>
        
      </div>
    </div>
  );
};

export default Navbar;