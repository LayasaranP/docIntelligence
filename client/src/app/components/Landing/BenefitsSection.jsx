"use client";

import React from "react";
import { Icon } from "@iconify/react";

const BenefitsSection = () => {
  const benefits = [
    {
      badge: "Security First",
      title: "Enterprise Security and Access Control",
      description: "Manage credentials with confidence. All uploaded resources are segmented at the workspace level, and generated API keys use state-of-the-art cryptographic signatures to protect data boundaries.",
      points: [
        "Cryptographic single-reveal key creation",
        "Configurable credential expiration rules",
        "One-click immediate key revocation",
      ],
      icon: "mdi:shield-check-outline",
      visual: (
        <div className="relative p-8 bg-slate-50 dark:bg-zinc-900 rounded-2xl border border-gray-150 dark:border-zinc-800 flex flex-col justify-center gap-4 h-full shadow-inner">
          <div className="flex items-center gap-3 p-3 bg-white dark:bg-zinc-950 rounded-xl border border-gray-100 dark:border-zinc-900">
            <Icon icon="mdi:lock" className="text-emerald-500 text-xl" />
            <div className="flex-1">
              <p className="text-xs font-bold text-gray-900 dark:text-white">HMAC SHA-256 Signature</p>
              <p className="text-[10px] text-gray-400 dark:text-zinc-500">Verified at 21:39 GMT+5:30</p>
            </div>
            <span className="text-[9px] font-bold text-emerald-600 dark:text-emerald-450 bg-emerald-50/50 dark:bg-emerald-950/20 px-2 py-0.5 rounded border border-emerald-100 dark:border-emerald-900/40">Secure</span>
          </div>
          <div className="flex items-center gap-3 p-3 bg-white dark:bg-zinc-950 rounded-xl border border-gray-100 dark:border-zinc-900 opacity-60">
            <Icon icon="mdi:key" className="text-gray-400 text-xl" />
            <div className="flex-1">
              <p className="text-xs font-semibold text-gray-700 dark:text-zinc-400">key_prod_expired_v1</p>
              <p className="text-[10px] text-gray-400">Revoked 2 days ago</p>
            </div>
            <span className="text-[9px] font-bold text-red-500 bg-red-50 dark:bg-red-950/20 px-2 py-0.5 rounded border border-red-100 dark:border-red-900/40">Revoked</span>
          </div>
        </div>
      ),
    },
    {
      badge: "High Performance",
      title: "Optimized Graph-Based Retrieval Speeds",
      description: "Our document mapping uses advanced LangGraph relational nodes, accelerating text searches by locating context references instantly instead of scanning millions of unstructured lines.",
      points: [
        "Sub-100ms average query latency",
        "Smart semantic metadata filtering",
        "Optimized graph chunk connections",
      ],
      icon: "mdi:lightning-bolt-outline",
      visual: (
        <div className="relative p-8 bg-slate-50 dark:bg-zinc-900 rounded-2xl border border-gray-150 dark:border-zinc-800 flex flex-col justify-between h-full shadow-inner">
          <div className="space-y-4">
            <div className="flex justify-between text-xs">
              <span className="font-semibold text-gray-750 dark:text-zinc-350">Embedding Ingestion Delay</span>
              <span className="text-gray-500 dark:text-zinc-400 font-bold">12s (4.2MB file)</span>
            </div>
            <div className="h-2 bg-gray-200 dark:bg-zinc-800 rounded-full overflow-hidden">
              <div className="h-full bg-black dark:bg-white animate-pulse" style={{ width: '100%' }}></div>
            </div>
          </div>
          <div className="space-y-2.5 pt-4">
            <div className="flex justify-between items-center text-xs">
              <span className="text-gray-500 dark:text-zinc-400">Context Search Match Accuracy</span>
              <span className="font-semibold text-emerald-600 dark:text-emerald-450">98.4%</span>
            </div>
            <div className="flex justify-between items-center text-xs">
              <span className="text-gray-500 dark:text-zinc-400">Graph Ingestion Workers</span>
              <span className="font-semibold text-gray-900 dark:text-white">11 Workers Active</span>
            </div>
          </div>
        </div>
      ),
    },
  ];

  return (
    <section className="py-24 bg-gray-50/50 dark:bg-zinc-900/20 backdrop-blur-sm border-y border-gray-100 dark:border-zinc-900/60 transition-colors">
      <div className="max-w-7xl mx-auto px-6 lg:px-8 space-y-24">
        
        {benefits.map((benefit, idx) => {
          const isEven = idx % 2 === 0;
          return (
            <div
              key={idx}
              className="grid grid-cols-1 lg:grid-cols-12 gap-12 lg:gap-20 items-center"
            >
              {/* Text Area */}
              <div className={`lg:col-span-6 space-y-6 ${!isEven && "lg:order-2"}`}>
                <div className="inline-flex items-center gap-1 px-3 py-1 rounded-full bg-black dark:bg-white text-white dark:text-black text-[10px] font-bold uppercase tracking-wider">
                  <Icon icon={benefit.icon} />
                  <span>{benefit.badge}</span>
                </div>
                
                <h3 className="text-2xl sm:text-3xl font-extrabold text-gray-900 dark:text-white tracking-tight">
                  {benefit.title}
                </h3>
                
                <p className="text-base text-gray-650 dark:text-zinc-400 leading-relaxed">
                  {benefit.description}
                </p>

                <ul className="space-y-3">
                  {benefit.points.map((pt, i) => (
                    <li key={i} className="flex items-center gap-2.5 text-sm font-semibold text-gray-800 dark:text-zinc-300">
                      <div className="flex-shrink-0 w-5 h-5 rounded-full bg-emerald-500/10 dark:bg-emerald-500/20 text-emerald-600 dark:text-emerald-450 flex items-center justify-center">
                        <Icon icon="mdi:check" className="text-sm" />
                      </div>
                      <span>{pt}</span>
                    </li>
                  ))}
                </ul>
              </div>

              {/* Visual Area */}
              <div className={`lg:col-span-6 h-64 ${!isEven && "lg:order-1"}`}>
                {benefit.visual}
              </div>

            </div>
          );
        })}

      </div>
    </section>
  );
};

export default BenefitsSection;
