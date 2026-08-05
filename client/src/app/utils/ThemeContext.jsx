"use client";

import React, { createContext, useContext, useEffect, useState } from "react";

const ThemeContext = createContext({
  theme: "light",
  themeMode: "system",
  toggleTheme: () => {},
  setThemeMode: () => {},
});

export const ThemeProvider = ({ children }) => {
  const [themeMode, setThemeModeState] = useState("system");
  const [theme, setThemeState] = useState("light");
  const [mounted, setMounted] = useState(false);

  // Load theme mode from localStorage on mount (only on client)
  useEffect(() => {
    try {
      const stored = localStorage.getItem("theme");
      if (stored === "light" || stored === "dark" || stored === "system") {
        setThemeModeState(stored);
      } else {
        setThemeModeState("system");
      }
    } catch (_) {}
    setMounted(true);
  }, []);

  // Update active theme when themeMode or system preference changes
  useEffect(() => {
    const handleSystemThemeChange = (e) => {
      if (themeMode === "system") {
        setThemeState(e.matches ? "dark" : "light");
      }
    };

    const mediaQuery = window.matchMedia("(prefers-color-scheme: dark)");

    if (themeMode === "system") {
      setThemeState(mediaQuery.matches ? "dark" : "light");
      mediaQuery.addEventListener("change", handleSystemThemeChange);
    } else {
      setThemeState(themeMode);
    }

    return () => {
      mediaQuery.removeEventListener("change", handleSystemThemeChange);
    };
  }, [themeMode]);

  // Sync active theme class to document root
  useEffect(() => {
    const root = document.documentElement;
    if (theme === "dark") {
      root.classList.add("dark");
    } else {
      root.classList.remove("dark");
    }
  }, [theme]);

  const setThemeMode = (mode) => {
    if (mode === "light" || mode === "dark" || mode === "system") {
      setThemeModeState(mode);
      try {
        localStorage.setItem("theme", mode);
      } catch (_) {}
    }
  };

  const toggleTheme = () => {
    setThemeMode(theme === "dark" ? "light" : "dark");
  };

  return (
    <ThemeContext.Provider value={{ theme, themeMode, toggleTheme, setThemeMode, mounted }}>
      {children}
    </ThemeContext.Provider>
  );
};

export const useTheme = () => useContext(ThemeContext);
