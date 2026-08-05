import { Icon } from "@iconify/react";
import React from "react";
import { useTheme } from "../utils/ThemeContext";

const Settings = () => {
  const { themeMode, setThemeMode, mounted } = useTheme();

  const isLightActive = mounted && themeMode === "light";
  const isDarkActive = mounted && themeMode === "dark";
  const isSystemActive = !mounted || themeMode === "system";

  return (
    <div className="min-h-screen flex items-center justify-center p-4 font-sans bg-transparent text-gray-900 dark:text-zinc-100 transition-colors duration-200">
      {/* Modal Container */}
      <div className="bg-white dark:bg-zinc-900 rounded-lg border border-slate-100 dark:border-zinc-800 shadow-xl w-full max-w-[560px] flex flex-col max-h-[85vh] transition-colors duration-200">
        {/* Header */}
        <div className="flex items-center justify-between p-6 pb-4 border-b border-gray-100 dark:border-zinc-800">
          <h2 className="text-xl font-bold text-gray-900 dark:text-zinc-100">Settings</h2>
          <button className="text-gray-500 dark:text-zinc-400 hover:text-gray-700 dark:hover:text-zinc-200 transition-colors">
            <svg
              className="w-5 h-5"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth="2"
                d="M6 18L18 6M6 6l12 12"
              />
            </svg>
          </button>
        </div>

        {/* Scrollable Content */}
        <div className="p-6 overflow-y-auto flex-1 space-y-10">
          
          {/* Theme Settings Section */}
          <section>
            <h3 className="text-[13px] font-bold text-gray-400 dark:text-zinc-500 uppercase tracking-wider mb-5">
              Theme Settings
            </h3>
            <div className="grid grid-cols-3 gap-3">
              <button 
                onClick={() => setThemeMode("light")}
                className={`flex flex-col items-center justify-center p-4 border rounded-xl transition-all cursor-pointer ${
                  isLightActive
                    ? "border-black dark:border-white bg-slate-50 dark:bg-zinc-800" 
                    : "border-gray-200 dark:border-zinc-800 hover:bg-gray-50 dark:hover:bg-zinc-800"
                }`}
              >
                <Icon icon="mdi:weather-sunny" className="text-2xl mb-2 text-gray-800 dark:text-zinc-200" />
                <span className="text-sm font-semibold text-gray-900 dark:text-zinc-200">Light</span>
              </button>
              <button 
                onClick={() => setThemeMode("dark")}
                className={`flex flex-col items-center justify-center p-4 border rounded-xl transition-all cursor-pointer ${
                  isDarkActive
                    ? "border-black dark:border-white bg-slate-50 dark:bg-zinc-800" 
                    : "border-gray-200 dark:border-zinc-800 hover:bg-gray-50 dark:hover:bg-zinc-800"
                }`}
              >
                <Icon icon="mdi:weather-night" className="text-2xl mb-2 text-gray-800 dark:text-zinc-200" />
                <span className="text-sm font-semibold text-gray-900 dark:text-zinc-200">Dark</span>
              </button>
              <button 
                onClick={() => setThemeMode("system")}
                className={`flex flex-col items-center justify-center p-4 border rounded-xl transition-all cursor-pointer ${
                  isSystemActive
                    ? "border-black dark:border-white bg-slate-50 dark:bg-zinc-800" 
                    : "border-gray-200 dark:border-zinc-800 hover:bg-gray-50 dark:hover:bg-zinc-800"
                }`}
              >
                <Icon icon="mdi:monitor" className="text-2xl mb-2 text-gray-800 dark:text-zinc-200" />
                <span className="text-sm font-semibold text-gray-900 dark:text-zinc-200">System</span>
              </button>
            </div>
          </section>

          {/* Profile Info Section */}
          <section>
            <h3 className="text-[13px] font-bold text-gray-400 dark:text-zinc-500 uppercase tracking-wider mb-5">
              Profile Info
            </h3>

            {/* Avatar & Actions */}
            <div className="flex items-center gap-6 mb-6">
              <img
                src="https://images.unsplash.com/photo-1438761681033-6461ffad8d80?ixlib=rb-1.2.1&auto=format&fit=facearea&facepad=2&w=256&h=256&q=80"
                alt="Profile"
                className="w-16 h-16 rounded-full object-cover shadow-sm"
              />
              <div className="flex items-center gap-4">
                <button className="flex items-center gap-2 px-4 py-2 border border-gray-200 dark:border-zinc-700 rounded-md text-sm font-medium text-gray-900 dark:text-zinc-200 bg-white dark:bg-zinc-900 hover:bg-gray-50 dark:hover:bg-zinc-800 transition-colors">
                  <svg
                    className="w-4 h-4"
                    fill="none"
                    stroke="currentColor"
                    viewBox="0 0 24 24"
                  >
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth="2"
                      d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-8l-4-4m0 0L8 8m4-4v12"
                    />
                  </svg>
                  Upload new
                </button>
                <button className="text-sm font-medium text-gray-900 dark:text-zinc-200 hover:text-gray-600 dark:hover:text-zinc-400 transition-colors">
                  Remove
                </button>
              </div>
            </div>

            {/* Profile Form Fields */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-900 dark:text-zinc-300 mb-1">
                  Full Name
                </label>
                <input
                  type="text"
                  defaultValue="Acme Corp Admin"
                  className="w-full px-3 py-2.5 border border-gray-200 dark:border-zinc-700 bg-white dark:bg-zinc-800 text-gray-900 dark:text-zinc-100 rounded-md text-sm focus:outline-none focus:border-blue-500 focus:ring-1 focus:ring-blue-500"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-900 dark:text-zinc-300 mb-1">
                  Email Address
                </label>
                <input
                  type="email"
                  defaultValue="admin@acmecorp.com"
                  className="w-full px-3 py-2.5 border border-gray-200 dark:border-zinc-700 bg-white dark:bg-zinc-800 text-gray-900 dark:text-zinc-100 rounded-md text-sm focus:outline-none focus:border-blue-500 focus:ring-1 focus:ring-blue-500"
                />
              </div>
            </div>
          </section>

          {/* Organization Section */}
          <section>
            <h3 className="text-[13px] font-bold text-gray-500 dark:text-zinc-500 uppercase tracking-wider mb-5">
              Organization
            </h3>

            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-900 dark:text-zinc-300 mb-1">
                  Organization Name
                </label>
                <input
                  type="text"
                  defaultValue="Acme Corporation"
                  className="w-full px-3 py-2.5 border border-gray-200 dark:border-zinc-700 bg-white dark:bg-zinc-800 text-gray-900 dark:text-zinc-100 rounded-md text-sm focus:outline-none focus:border-blue-500 focus:ring-1 focus:ring-blue-500"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-900 dark:text-zinc-300 mb-1">
                  API Endpoint URL
                </label>
                <div className="relative">
                  <input
                    type="text"
                    readOnly
                    defaultValue="https://api.ragplatform.com/v1/acme-corp"
                    className="w-full px-3 py-2.5 bg-gray-50 dark:bg-zinc-800 border border-gray-100 dark:border-zinc-700 rounded-md text-sm text-gray-500 dark:text-zinc-400 pr-10 focus:outline-none"
                  />
                  <button className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-500 dark:text-zinc-400 hover:text-gray-700 dark:hover:text-zinc-200">
                    <svg
                      className="w-4 h-4"
                      fill="none"
                      stroke="currentColor"
                      viewBox="0 0 24 24"
                    >
                      <path
                        strokeLinecap="round"
                        strokeLinejoin="round"
                        strokeWidth="2"
                        d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z"
                      />
                    </svg>
                  </button>
                </div>
              </div>
            </div>
          </section>

          {/* Security Section */}
          <section className="flex flex-col gap-3">
            <h1 className="text-[13px] font-bold text-gray-500 dark:text-zinc-500 tracking-wider mb-2">
              SECURITY
            </h1>
            <h3 className="block text-sm font-medium text-gray-900 dark:text-zinc-200 mb-1">
              Change Password
            </h3>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 items-end">
              <div>
                <label className="block text-sm font-medium text-gray-900 dark:text-zinc-300 mb-1">
                  Old Password
                </label>
                <input
                  type="password"
                  autoComplete="current-password"
                  defaultValue="*******"
                  className="w-full px-3 py-2 border border-gray-200 dark:border-zinc-700 bg-white dark:bg-zinc-800 text-gray-900 dark:text-zinc-100 rounded-md text-sm focus:outline-none focus:border-blue-500 focus:ring-1 focus:ring-blue-500"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-900 dark:text-zinc-300 mb-1">
                  New Password
                </label>
                <input
                  type="password"
                  autoComplete="new-password"
                  defaultValue=""
                  className="w-full px-3 py-2 border border-gray-200 dark:border-zinc-700 bg-white dark:bg-zinc-800 text-gray-900 dark:text-zinc-100 rounded-md text-sm focus:outline-none focus:border-blue-500 focus:ring-1 focus:ring-blue-500"
                />
              </div>
              <div className="sm:col-span-2">
                <button className="w-full sm:w-auto px-4 py-2 border border-gray-200 dark:border-zinc-700 rounded-md text-sm font-medium text-white dark:text-black bg-gray-800 hover:bg-gray-600 dark:bg-white dark:hover:bg-zinc-200 transition-colors">
                  Update Password
                </button>
              </div>
            </div>
          </section>
        </div>

        {/* Danger Zone Section */}
        <section className="p-6 bg-gray-100 dark:bg-zinc-950/40 border-t border-gray-100 dark:border-zinc-800 rounded-b-lg">
          <h1 className="text-[13px] font-bold text-gray-500 dark:text-zinc-500 tracking-wider mb-2">
            DANGER ZONE
          </h1>
          <h3 className="block text-sm font-medium text-gray-500 dark:text-zinc-400 mb-4">
            Manage your account session and data permanently.
          </h3>
          <div className="flex flex-wrap gap-4">
            {/* Logout Button */}
            <button className="flex items-center justify-center gap-2 w-full sm:w-auto px-4 py-2 border border-gray-200 dark:border-zinc-700 rounded-md text-sm font-medium text-gray-700 dark:text-zinc-300 bg-white dark:bg-zinc-900 hover:bg-gray-100 dark:hover:bg-zinc-800 transition-colors">
              <Icon icon="mdi:logout" className="text-lg" />
              <span>Logout</span>
            </button>

            {/* Delete Account Button */}
            <button className="flex items-center justify-center gap-2 w-full sm:w-auto px-4 py-2 border border-transparent rounded-md text-sm font-medium text-white bg-red-600 hover:bg-red-700 dark:bg-red-700 dark:hover:bg-red-800 transition-colors">
              <Icon icon="mdi:delete" className="text-lg" />
              <span>Delete Account</span>
            </button>
          </div>
        </section>
      </div>
    </div>
  );
};

export default Settings;
