"use client";

import React, { useState, useEffect } from "react";
import Link from "next/link";
import { Icon } from "@iconify/react";
import { useTheme } from "../../utils/ThemeContext";

const Navbar = () => {
  const { theme, toggleTheme } = useTheme();
  const [scrolled, setScrolled] = useState(false);
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [hoveredIdx, setHoveredIdx] = useState(null);

  useEffect(() => {
    const handleScroll = () => {
      if (window.scrollY > 20) {
        setScrolled(true);
      } else {
        setScrolled(false);
      }
    };
    window.addEventListener("scroll", handleScroll);
    return () => window.removeEventListener("scroll", handleScroll);
  }, []);

  const navLinks = [
    { name: "Features", href: "#features" },
    { name: "How It Works", href: "#how-it-works" },
    { name: "Pricing", href: "#pricing" },
    { name: "Testimonials", href: "#testimonials" },
  ];

  return (
    <nav
      className={`fixed top-0 left-0 right-0 z-50 transition-all duration-350 border-b ${
        scrolled
          ? "bg-white/80 dark:bg-zinc-950/80 backdrop-blur-md border-gray-100 dark:border-zinc-900 py-3.5 shadow-sm"
          : "bg-transparent border-transparent py-5"
      }`}
    >
      <div className="max-w-7xl mx-auto px-6 lg:px-8 flex items-center justify-between">
        {/* Brand Logo */}
        <Link href="/" className="flex items-center gap-2 group">
          <div className="w-10 h-10 rounded-xl bg-black dark:bg-white text-white dark:text-black flex items-center justify-center font-bold text-lg shadow-md transition-transform duration-350 group-hover:scale-105">
            <Icon icon="mdi:brain" className="text-xl" />
          </div>
          <span className="font-bold text-xl tracking-tight text-gray-900 dark:text-white">
            Doc Intelligence
          </span>
        </Link>

        {/* Center/Desktop Navigation links */}
        <div 
          className="hidden md:flex items-center gap-1.5 relative"
          onMouseLeave={() => setHoveredIdx(null)}
        >
          {/* Sliding capsule background */}
          <div
            className="absolute h-9 bg-gray-100/80 dark:bg-zinc-900/60 rounded-xl transition-all duration-300 ease-out pointer-events-none"
            style={{
              left: hoveredIdx !== null ? `${hoveredIdx.left}px` : "0px",
              width: hoveredIdx !== null ? `${hoveredIdx.width}px` : "0px",
              opacity: hoveredIdx !== null ? 1 : 0,
            }}
          />
          {navLinks.map((link) => (
            <a
              key={link.name}
              href={link.href}
              onMouseEnter={(e) => {
                const target = e.currentTarget;
                setHoveredIdx({
                  left: target.offsetLeft,
                  width: target.offsetWidth,
                });
              }}
              className="relative z-10 px-3.5 py-1.5 text-sm font-semibold text-gray-600 dark:text-zinc-400 hover:text-black dark:hover:text-white transition-colors duration-300"
            >
              {link.name}
            </a>
          ))}
        </div>

        {/* Desktop Action Buttons */}
        <div className="hidden md:flex items-center gap-4">
          {/* Theme Toggle Button */}
          <button
            onClick={toggleTheme}
            className="p-2 border border-gray-200 dark:border-zinc-800 rounded-xl hover:bg-gray-50 dark:hover:bg-zinc-900 transition-colors text-gray-600 dark:text-zinc-400 cursor-pointer"
            title={theme === "dark" ? "Switch to Light Mode" : "Switch to Dark Mode"}
          >
            <Icon
              icon={theme === "dark" ? "mdi:weather-sunny" : "mdi:weather-night"}
              className="text-xl"
            />
          </button>

          {/* Login / Dashboard Link */}
          <Link
            href="/dashboard"
            className="flex items-center gap-1.5 px-5 py-2.5 bg-black hover:bg-zinc-800 dark:bg-white dark:text-black dark:hover:bg-zinc-100 text-white rounded-xl text-sm font-semibold transition-all duration-200 shadow-sm hover:shadow"
          >
            <span>Launch Console</span>
            <Icon icon="mdi:arrow-right" className="text-base" />
          </Link>
        </div>

        {/* Mobile Toggle Button */}
        <div className="flex md:hidden items-center gap-3">
          <button
            onClick={toggleTheme}
            className="p-2 border border-gray-200 dark:border-zinc-800 rounded-xl hover:bg-gray-50 dark:hover:bg-zinc-900 transition-colors text-gray-600 dark:text-zinc-400 cursor-pointer"
          >
            <Icon
              icon={theme === "dark" ? "mdi:weather-sunny" : "mdi:weather-night"}
              className="text-lg"
            />
          </button>
          <button
            onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
            className="p-2 border border-gray-200 dark:border-zinc-800 rounded-xl text-gray-600 dark:text-zinc-400 hover:bg-gray-50 dark:hover:bg-zinc-900 transition-colors"
          >
            <Icon icon={mobileMenuOpen ? "mdi:close" : "mdi:menu"} className="text-xl" />
          </button>
        </div>
      </div>

      {/* Mobile Drawer Menu */}
      {mobileMenuOpen && (
        <div className="md:hidden fixed top-[73px] left-0 right-0 bg-white dark:bg-zinc-950 border-b border-gray-100 dark:border-zinc-900 p-6 flex flex-col gap-5 shadow-xl animate-fade-in">
          {navLinks.map((link) => (
            <a
              key={link.name}
              href={link.href}
              onClick={() => setMobileMenuOpen(false)}
              className="text-base font-semibold text-gray-750 dark:text-zinc-350 hover:text-black dark:hover:text-white transition-colors"
            >
              {link.name}
            </a>
          ))}
          <hr className="border-gray-100 dark:border-zinc-900" />
          <Link
            href="/dashboard"
            onClick={() => setMobileMenuOpen(false)}
            className="w-full flex items-center justify-center gap-2 py-3 bg-black dark:bg-white text-white dark:text-black font-semibold rounded-xl text-sm transition-colors"
          >
            <span>Launch Console</span>
            <Icon icon="mdi:arrow-right" className="text-base" />
          </Link>
        </div>
      )}
    </nav>
  );
};

export default Navbar;
