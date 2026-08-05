"use client";

import React from "react";
import Link from "next/link";
import { Icon } from "@iconify/react";

const Footer = () => {
  const currentYear = new Date().getFullYear();

  const socialLinks = [
    { icon: "mdi:twitter", href: "#", label: "Twitter" },
    { icon: "mdi:github", href: "#", label: "GitHub" },
    { icon: "mdi:discord", href: "#", label: "Discord" },
    { icon: "mdi:linkedin", href: "#", label: "LinkedIn" },
  ];

  const productLinks = [
    { name: "Features", href: "#features" },
    { name: "How It Works", href: "#how-it-works" },
    { name: "Pricing", href: "#pricing" },
  ];

  const resourceLinks = [
    { name: "Developer Docs", href: "#" },
    { name: "API Reference", href: "#" },
    { name: "System Status", href: "#" },
  ];

  const legalLinks = [
    { name: "Privacy Policy", href: "#" },
    { name: "Terms of Service", href: "#" },
    { name: "Security Compliance", href: "#" },
  ];

  return (
    <footer className="bg-white dark:bg-zinc-950 border-t border-gray-100 dark:border-zinc-900/60 pt-16 pb-12 transition-colors">
      <div className="max-w-7xl mx-auto px-6 lg:px-8">
        
        {/* Main Links Area */}
        <div className="grid grid-cols-1 md:grid-cols-12 gap-10 mb-12">
          
          {/* Brand Info Column */}
          <div className="md:col-span-4 space-y-4">
            <Link href="/" className="flex items-center gap-2 group w-fit">
              <div className="w-8 h-8 rounded-lg bg-black dark:bg-white text-white dark:text-black flex items-center justify-center font-bold text-base shadow transition-transform group-hover:scale-105">
                <Icon icon="mdi:brain" />
              </div>
              <span className="font-bold text-lg tracking-tight text-gray-900 dark:text-white">
                Doc Intelligence
              </span>
            </Link>
            <p className="text-xs text-gray-500 dark:text-zinc-400 leading-relaxed max-w-sm">
              A secure knowledge graph-based document intelligence system. Parse data, model semantic relations, and test RAG agents on a unified dashboard.
            </p>
            
            {/* Social Icons */}
            <div className="flex gap-4 pt-2">
              {socialLinks.map((social, idx) => (
                <a
                  key={idx}
                  href={social.href}
                  aria-label={social.label}
                  className="text-gray-400 dark:text-zinc-500 hover:text-black dark:hover:text-white transition-colors"
                >
                  <Icon icon={social.icon} className="text-xl" />
                </a>
              ))}
            </div>
          </div>

          {/* Product Links Column */}
          <div className="md:col-span-2 space-y-3">
            <h4 className="text-xs font-bold text-gray-400 dark:text-zinc-500 uppercase tracking-widest">
              Product
            </h4>
            <ul className="space-y-2">
              {productLinks.map((link, idx) => (
                <li key={idx}>
                  <a
                    href={link.href}
                    className="text-xs text-gray-500 dark:text-zinc-400 hover:text-black dark:hover:text-white transition-colors"
                  >
                    {link.name}
                  </a>
                </li>
              ))}
            </ul>
          </div>

          {/* Resources Column */}
          <div className="md:col-span-3 space-y-3">
            <h4 className="text-xs font-bold text-gray-400 dark:text-zinc-500 uppercase tracking-widest">
              Resources
            </h4>
            <ul className="space-y-2">
              {resourceLinks.map((link, idx) => (
                <li key={idx}>
                  <a
                    href={link.href}
                    className="text-xs text-gray-500 dark:text-zinc-400 hover:text-black dark:hover:text-white transition-colors"
                  >
                    {link.name}
                  </a>
                </li>
              ))}
            </ul>
          </div>

          {/* Legal Column */}
          <div className="md:col-span-3 space-y-3">
            <h4 className="text-xs font-bold text-gray-400 dark:text-zinc-500 uppercase tracking-widest">
              Legal & Security
            </h4>
            <ul className="space-y-2">
              {legalLinks.map((link, idx) => (
                <li key={idx}>
                  <a
                    href={link.href}
                    className="text-xs text-gray-500 dark:text-zinc-400 hover:text-black dark:hover:text-white transition-colors"
                  >
                    {link.name}
                  </a>
                </li>
              ))}
            </ul>
          </div>

        </div>

        <hr className="border-gray-100 dark:border-zinc-900 mb-8" />

        {/* Bottom copyright area */}
        <div className="flex flex-col sm:flex-row items-center justify-between gap-4 text-center">
          <p className="text-[11px] text-gray-400 dark:text-zinc-500">
            &copy; {currentYear} Doc Intelligence. Built with LangSmith, Next.js, and Tailwind CSS.
          </p>
          <div className="flex gap-4 text-[11px] text-gray-400 dark:text-zinc-500">
            <span>Uptime: 99.99%</span>
            <span>•</span>
            <span>v1.0.0 Stable</span>
          </div>
        </div>

      </div>
    </footer>
  );
};

export default Footer;
