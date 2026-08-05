"use client";

import React from "react";
import Link from "next/link";
import { Icon } from "@iconify/react";

const HeroSection = () => {
  return (
    <section className="relative pt-30 pb-24 lg:pt-40 lg:pb-32 overflow-hidden">
      {/* Dynamic Glowing Ambient Blobs */}
      <div className="absolute top-0 left-1/4 w-[500px] h-[500px] bg-indigo-500/10 dark:bg-indigo-500/5 rounded-full blur-[120px] pointer-events-none animate-pulse-glow" />
      <div className="absolute bottom-1/4 right-1/4 w-[400px] h-[400px] bg-amber-500/10 dark:bg-amber-500/5 rounded-full blur-[100px] pointer-events-none animate-pulse-glow" style={{ animationDelay: "-3s" }} />

      <div className="max-w-7xl mx-auto px-6 lg:px-8 relative z-10">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-16 items-center">
          
          {/* Hero Left Content */}
          <div className="lg:col-span-6 space-y-8 text-center lg:text-left animate-fade-in-up">
            
            {/* Tagline Badge */}
            <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-slate-100 dark:bg-zinc-900 border border-gray-200/50 dark:border-zinc-800 text-xs font-semibold text-gray-700 dark:text-zinc-300">
              <span className="flex h-2 w-2 rounded-full bg-emerald-500 animate-pulse" />
              <span>Next-Gen RAG Orchestration Console</span>
            </div>

            {/* Headline */}
            <h1 className="text-4xl sm:text-5xl lg:text-6xl font-extrabold tracking-tight leading-tight text-gray-900 dark:text-white">
              Turn Documents into{" "}
              <span className="bg-linear-to-r from-indigo-600 via-purple-650 to-pink-600 bg-clip-text text-transparent dark:from-zinc-100 dark:to-zinc-400">
                Live Intelligence
              </span>
            </h1>

            {/* Description */}
            <p className="text-base sm:text-lg text-gray-650 dark:text-zinc-400 max-w-2xl mx-auto lg:mx-0 leading-relaxed">
              Upload multi-format documents, chunk and embed files automatically, and test real-time chatbot agents. Generate cryptographically secure API keys to integrate custom RAG pipelines directly into your production servers.
            </p>

            {/* Actions */}
            <div className="flex flex-col sm:flex-row items-center justify-center lg:justify-start gap-4">
              <Link
                href="/dashboard"
                className="w-full sm:w-auto flex items-center justify-center gap-2 px-8 py-4 bg-black dark:bg-white text-white dark:text-black font-semibold rounded-xl text-base shadow-lg hover:shadow-xl hover:bg-zinc-800 dark:hover:bg-zinc-100 transform hover:-translate-y-0.5 transition-all"
              >
                <span>Get Started Free</span>
                <Icon icon="mdi:arrow-right" className="text-lg" />
              </Link>
              <a
                href="#features"
                className="w-full sm:w-auto flex items-center justify-center gap-2 px-8 py-4 bg-white dark:bg-zinc-900 text-gray-800 dark:text-zinc-300 border border-gray-200 dark:border-zinc-800 font-semibold rounded-xl text-base hover:bg-gray-50 dark:hover:bg-zinc-800/80 transition-colors"
              >
                Explore Platform
              </a>
            </div>

          </div>

          {/* Hero Right Visual Mockup */}
          <div className="lg:col-span-6 flex justify-center relative animate-fade-in duration-1000">
            {/* Visual background glow */}
            <div className="absolute inset-0 bg-linear-to-tr from-indigo-500/10 via-purple-500/10 to-transparent blur-2xl rounded-2xl pointer-events-none" />

            {/* Main Mockup Box */}
            <div className="relative w-full max-w-lg bg-white/70 dark:bg-zinc-900/40 backdrop-blur-md rounded-2xl border border-gray-200/80 dark:border-zinc-800/80 shadow-2xl p-5 overflow-hidden animate-float-slow">
              
              {/* Mockup Top Window bar */}
              <div className="flex justify-between items-center pb-4 mb-4 border-b border-gray-100 dark:border-zinc-800">
                <div className="flex gap-1.5">
                  <span className="w-3 h-3 rounded-full bg-red-400" />
                  <span className="w-3 h-3 rounded-full bg-yellow-400" />
                  <span className="w-3 h-3 rounded-full bg-green-400" />
                </div>
                <div className="text-[10px] font-semibold text-gray-400 dark:text-zinc-550 bg-gray-50 dark:bg-zinc-950 px-3 py-0.5 rounded-full border border-gray-100 dark:border-zinc-900">
                  console.ragplatform.com/v1
                </div>
                <div className="w-8 h-3" />
              </div>

              {/* Mockup Dashboard Shell layout */}
              <div className="grid grid-cols-12 gap-3.5">
                
                {/* Mini Left Sidebar */}
                <div className="col-span-4 bg-gray-50/50 dark:bg-zinc-950/40 p-2.5 rounded-xl border border-gray-100 dark:border-zinc-900 space-y-3">
                  <div className="w-full h-4 bg-gray-200 dark:bg-zinc-800 rounded-md" />
                  <div className="space-y-1.5">
                    <div className="w-full h-3 bg-black dark:bg-white rounded-md" />
                    <div className="w-4/5 h-3 bg-gray-100 dark:bg-zinc-800/40 rounded-md" />
                    <div className="w-11/12 h-3 bg-gray-100 dark:bg-zinc-800/40 rounded-md" />
                  </div>
                  <hr className="border-gray-100 dark:border-zinc-900" />
                  <div className="space-y-1.5">
                    <div className="w-2/3 h-2 bg-gray-200 dark:bg-zinc-800 rounded-md" />
                    <div className="w-3/4 h-2 bg-gray-200 dark:bg-zinc-800 rounded-md" />
                  </div>
                </div>

                {/* Main panel Chat UI mockup */}
                <div className="col-span-8 bg-gray-50/20 dark:bg-zinc-900/20 p-3 rounded-xl border border-gray-100 dark:border-zinc-800/50 space-y-4">
                  
                  {/* API Key Status */}
                  <div className="flex items-center justify-between p-2 bg-emerald-50/50 dark:bg-emerald-950/10 border border-emerald-100 dark:border-emerald-950/40 rounded-lg">
                    <span className="text-[9px] font-bold text-emerald-800 dark:text-emerald-450 uppercase tracking-wider">
                      API Key Active
                    </span>
                    <span className="text-[9px] font-semibold text-emerald-700 dark:text-emerald-400 bg-white dark:bg-zinc-950 px-1.5 py-0.5 rounded border border-emerald-100 dark:border-emerald-900/40">
                      key_prod_v2
                    </span>
                  </div>

                  {/* Chat message bubbles */}
                  <div className="space-y-2.5">
                    
                    {/* User Prompt */}
                    <div className="flex justify-end">
                      <div className="bg-gray-100 dark:bg-zinc-800 p-2 rounded-lg text-[9px] font-medium text-gray-800 dark:text-zinc-200 max-w-[80%]">
                        What is our remote stipend policy?
                      </div>
                    </div>

                    {/* Agent Response */}
                    <div className="flex gap-1.5">
                      <div className="w-4 h-4 rounded-full bg-black dark:bg-white text-white dark:text-black flex items-center justify-center text-[7px] font-bold shrink-0">
                        R
                      </div>
                      <div className="bg-white dark:bg-zinc-800 p-2.5 rounded-lg border border-gray-100 dark:border-zinc-700/50 text-[9px] text-gray-700 dark:text-zinc-350 max-w-[85%] shadow-sm leading-normal">
                        <p className="mb-1 font-semibold text-black dark:text-white">RAG Agent Output:</p>
                        <p className="mb-1.5">Full-time employees receive a one-time stipend of $1,000 for home office setup.</p>
                        <div className="inline-flex items-center gap-1 px-1.5 py-0.5 bg-gray-50 dark:bg-zinc-900 border border-gray-100 dark:border-zinc-700 rounded text-[7px] text-gray-500 dark:text-zinc-400">
                          <span>📄</span> employee_handbook_2024.pdf
                        </div>
                      </div>
                    </div>

                  </div>

                </div>

              </div>

              {/* Decorative elements to add premium layering */}
              <div className="absolute -bottom-8 -right-8 w-24 h-24 bg-gradient-to-tr from-purple-500 to-pink-500 rounded-full blur-xl opacity-30" />
              <div className="absolute -top-8 -left-8 w-20 h-20 bg-indigo-500 rounded-full blur-lg opacity-25" />

            </div>

          </div>

        </div>
      </div>
    </section>
  );
};

export default HeroSection;
