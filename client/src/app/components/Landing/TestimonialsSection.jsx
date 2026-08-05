"use client";

import React from "react";

const TestimonialsSection = () => {
  const stats = [
    { value: "100K+", label: "Documents Ingested" },
    { value: "< 80ms", label: "Semantic Search Latency" },
    { value: "99.99%", label: "Console API Uptime" },
    { value: "11", label: "Concurrent Worker Threads" },
  ];

  return (
    <section id="testimonials" className="py-24 bg-gray-50/50 dark:bg-zinc-900/20 backdrop-blur-sm border-t border-gray-100 dark:border-zinc-900/60 transition-colors">
      <div className="max-w-7xl mx-auto px-6 lg:px-8 space-y-20">
        
        {/* Stats Row */}
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-8">
          {stats.map((stat, idx) => (
            <div
              key={idx}
              className="bg-white dark:bg-zinc-900 p-6 rounded-2xl border border-gray-150 dark:border-zinc-800/80 shadow-sm text-center transition-transform hover:-translate-y-0.5"
            >
              <p className="text-3xl sm:text-4xl font-extrabold text-black dark:text-white">
                {stat.value}
              </p>
              <p className="text-xs font-semibold text-gray-500 dark:text-zinc-400 mt-2 uppercase tracking-wider">
                {stat.label}
              </p>
            </div>
          ))}
        </div>

      </div>
    </section>
  );
};

export default TestimonialsSection;
