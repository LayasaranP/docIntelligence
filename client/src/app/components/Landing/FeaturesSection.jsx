"use client";

import React, { useEffect, useState } from "react";
import { Icon } from "@iconify/react";

const FeaturesSection = () => {
  const [copiedKey, setCopiedKey] = useState(false);
  const [activeTemp, setActiveTemp] = useState(0.7);
  const apiKey = "sk_live_21fa8c02c...";

  useEffect(() => {
    return () => {
      setCopiedKey(false);
    };
  }, []);

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(apiKey);
      setCopiedKey(true);
      window.setTimeout(() => setCopiedKey(false), 1800);
    } catch {
      setCopiedKey(true);
      window.setTimeout(() => setCopiedKey(false), 1800);
    }
  };

  return (
    <section
      id="features"
      className="relative overflow-hidden py-28 transition-colors duration-300"
    >
      <div className="pointer-events-none absolute inset-0">
        <div className="absolute -left-24 top-20 h-80 w-80 rounded-full bg-indigo-500/10 blur-3xl animate-pulse-glow" />
        <div className="absolute right-0 top-1/4 h-96 w-96 rounded-full bg-pink-500/10 blur-3xl animate-pulse-glow [animation-delay:1000ms]" />
      </div>

      <div className="relative mx-auto max-w-7xl px-6 lg:px-8">
        <div className="mx-auto mb-20 max-w-3xl text-center">
          <div className="mb-4 inline-flex items-center gap-2 rounded-full border border-gray-200/80 bg-white/70 px-4 py-2 text-[11px] font-semibold uppercase tracking-[0.24em] text-indigo-600 shadow-sm backdrop-blur dark:border-zinc-800 dark:bg-zinc-900/70 dark:text-indigo-400">
            <span className="h-2 w-2 rounded-full bg-indigo-500" />
            Platform Capabilities
          </div>

          <h2 className="bg-linear-to-r from-gray-950 via-gray-800 to-gray-500 bg-clip-text text-4xl font-black tracking-tight text-transparent sm:text-5xl dark:from-white dark:via-zinc-200 dark:to-zinc-500">
            Developer Ecosystem &amp; Tools
          </h2>

          <p className="mx-auto mt-5 max-w-2xl text-base leading-7 text-gray-600 dark:text-zinc-400 sm:text-lg">
            A high-contrast workspace for parsing documents, rotating keys, testing prompts, and monitoring performance.
          </p>
        </div>

        <div className="grid grid-cols-1 gap-6 md:grid-cols-3">
          <div
            className="group relative overflow-hidden rounded-[30px] border border-gray-200 bg-white/80 p-8 shadow-[0_10px_30px_rgba(15,23,42,0.05)] backdrop-blur-xl transition-all duration-500 hover:-translate-y-1 hover:border-gray-300 hover:shadow-[0_18px_40px_rgba(15,23,42,0.08)] md:col-span-2 dark:border-zinc-800 dark:bg-zinc-900/70 dark:hover:border-zinc-700"
            style={{ animation: "fadeInUp 700ms ease both 0ms" }}
          >
            <div className="absolute -right-16 -top-16 h-56 w-56 rounded-full bg-indigo-500/10 blur-3xl transition-transform duration-500 group-hover:scale-125" />
            <div className="relative space-y-5">
              <div className="flex items-start justify-between gap-4">
                <div className="flex items-center gap-3">
                  <span className="flex h-12 w-12 items-center justify-center rounded-2xl bg-indigo-500/10 ring-1 ring-black/5 dark:bg-indigo-400/10">
                    <Icon
                      icon="mdi:file-document-multiple-outline"
                      className="text-xl text-indigo-600 dark:text-indigo-400"
                    />
                  </span>
                  <div>
                    <h3 className="text-2xl font-bold tracking-tight text-gray-950 dark:text-white">
                      Multi-Format Document Ingestion
                    </h3>
                    <p className="mt-2 max-w-2xl text-sm leading-7 text-gray-600 dark:text-zinc-400">
                      Upload PDFs, manuals, logs, and spreadsheets. The pipeline chunks text, creates embeddings, and prepares context for retrieval.
                    </p>
                  </div>
                </div>

                <span className="hidden rounded-full border border-gray-200 bg-white px-3 py-1 text-[10px] font-bold uppercase tracking-[0.2em] text-gray-600 dark:border-zinc-800 dark:bg-zinc-950 dark:text-zinc-300 sm:inline-flex">
                  Live Queue
                </span>
              </div>

              <div className="rounded-[22px] border border-gray-200 bg-white p-4 shadow-sm dark:border-zinc-800 dark:bg-zinc-950">
                <div className="mb-4 flex items-center justify-between border-b border-gray-100 pb-3 text-xs dark:border-zinc-900">
                  <span className="font-semibold text-gray-900 dark:text-white">
                    Processing Queue
                  </span>
                  <span className="rounded-full border border-gray-200 bg-gray-50 px-2.5 py-1 text-[10px] font-bold text-gray-600 dark:border-zinc-800 dark:bg-zinc-900 dark:text-zinc-300">
                    2 files active
                  </span>
                </div>

                <div className="space-y-3">
                  <div className="flex items-center justify-between gap-4 text-xs">
                    <div className="flex items-center gap-2">
                      <span className="text-base">📄</span>
                      <span className="font-medium text-gray-700 dark:text-zinc-300">
                        financial_report_Q3.pdf
                      </span>
                    </div>
                    <div className="flex items-center gap-3">
                      <div className="h-1.5 w-24 overflow-hidden rounded-full bg-gray-100 dark:bg-zinc-800">
                        <div
                          className="h-full rounded-full bg-gray-950 dark:bg-white"
                          style={{ width: "65%" }}
                        />
                      </div>
                      <span className="text-[10px] font-bold text-gray-500 dark:text-zinc-400">
                        65%
                      </span>
                    </div>
                  </div>

                  <div className="flex items-center justify-between gap-4 text-xs">
                    <div className="flex items-center gap-2">
                      <span className="text-base">📄</span>
                      <span className="font-medium text-gray-700 dark:text-zinc-300">
                        employee_handbook.docx
                      </span>
                    </div>
                    <span className="rounded-full border border-emerald-200 bg-emerald-50 px-2.5 py-1 text-[9px] font-bold text-emerald-700 dark:border-emerald-900/40 dark:bg-emerald-950/20 dark:text-emerald-400">
                      Processed
                    </span>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <div
            className="group relative overflow-hidden rounded-[30px] border border-gray-200 bg-white/80 p-8 shadow-[0_10px_30px_rgba(15,23,42,0.05)] backdrop-blur-xl transition-all duration-500 hover:-translate-y-1 hover:border-gray-300 hover:shadow-[0_18px_40px_rgba(15,23,42,0.08)] dark:border-zinc-800 dark:bg-zinc-900/70 dark:hover:border-zinc-700"
            style={{ animation: "fadeInUp 700ms ease both 120ms" }}
          >
            <div className="absolute -right-12 -top-12 h-48 w-48 rounded-full bg-emerald-500/10 blur-3xl transition-transform duration-500 group-hover:scale-125" />

            <div className="relative flex h-full flex-col justify-between space-y-5">
              <div className="space-y-4">
                <span className="flex h-12 w-12 items-center justify-center rounded-2xl bg-emerald-500/10 ring-1 ring-black/5 dark:bg-emerald-400/10">
                  <Icon
                    icon="mdi:robot-vacuum-variant"
                    className="text-xl text-emerald-600 dark:text-emerald-400"
                  />
                </span>

                <div>
                  <h3 className="text-2xl font-bold tracking-tight text-gray-950 dark:text-white">
                    Sandbox Customization
                  </h3>
                  <p className="mt-2 text-sm leading-7 text-gray-600 dark:text-zinc-400">
                    Validate LLM responses. Configure prompts, tweak temperature, and inspect retrieved context before shipping.
                  </p>
                </div>
              </div>

              <div className="rounded-[22px] border border-gray-200 bg-white p-4 shadow-sm dark:border-zinc-800 dark:bg-zinc-950">
                <div className="mb-3 flex items-center justify-between text-xs">
                  <span className="font-semibold text-gray-700 dark:text-zinc-300">
                    Temperature
                  </span>
                  <span className="font-black text-gray-950 dark:text-white">
                    {activeTemp.toFixed(1)}
                  </span>
                </div>

                <input
                  type="range"
                  min="0"
                  max="2"
                  step="0.1"
                  value={activeTemp}
                  onChange={(e) => setActiveTemp(parseFloat(e.target.value))}
                  className="w-full cursor-pointer accent-gray-950 dark:accent-white"
                />

                <div className="mt-3 flex items-center gap-2 rounded-2xl border border-gray-100 bg-gray-50 p-2 text-[10px] text-gray-500 dark:border-zinc-800 dark:bg-zinc-900/70 dark:text-zinc-400">
                  <span className="inline-flex shrink-0 rounded-full bg-emerald-500/10 px-2 py-1 font-bold uppercase tracking-[0.2em] text-emerald-700 dark:text-emerald-400">
                    RAG
                  </span>
                  <span className="truncate">
                    Injected financial_report_Q3.pdf
                  </span>
                </div>
              </div>
            </div>
          </div>

          <div
            className="group relative overflow-hidden rounded-[30px] border border-gray-200 bg-white/80 p-8 shadow-[0_10px_30px_rgba(15,23,42,0.05)] backdrop-blur-xl transition-all duration-500 hover:-translate-y-1 hover:border-gray-300 hover:shadow-[0_18px_40px_rgba(15,23,42,0.08)] dark:border-zinc-800 dark:bg-zinc-900/70 dark:hover:border-zinc-700"
            style={{ animation: "fadeInUp 700ms ease both 240ms" }}
          >
            <div className="absolute -right-12 -top-12 h-48 w-48 rounded-full bg-violet-500/10 blur-3xl transition-transform duration-500 group-hover:scale-125" />

            <div className="relative flex h-full flex-col justify-between space-y-5">
              <div className="space-y-4">
                <span className="flex h-12 w-12 items-center justify-center rounded-2xl bg-violet-500/10 ring-1 ring-black/5 dark:bg-violet-400/10">
                  <Icon
                    icon="mdi:key-link"
                    className="text-xl text-violet-600 dark:text-violet-400"
                  />
                </span>

                <div>
                  <h3 className="text-2xl font-bold tracking-tight text-gray-950 dark:text-white">
                    API Key Rotation
                  </h3>
                  <p className="mt-2 text-sm leading-7 text-gray-600 dark:text-zinc-400">
                    Generate production keys, rotate credentials, set expirations, and revoke access with confidence.
                  </p>
                </div>
              </div>

              <div className="rounded-[22px] border border-gray-200 bg-white p-4 shadow-sm dark:border-zinc-800 dark:bg-zinc-950">
                <div className="flex items-center justify-between gap-2 rounded-2xl border border-gray-100 bg-gray-50 px-3 py-2.5 dark:border-zinc-800 dark:bg-zinc-900">
                  <code className="min-w-0 flex-1 truncate text-[10px] font-mono text-gray-700 dark:text-zinc-300">
                    {copiedKey ? "key_prod_v2_copied" : apiKey}
                  </code>
                  <button
                    onClick={handleCopy}
                    className="rounded-lg p-1.5 transition-colors hover:bg-gray-200 dark:hover:bg-zinc-800"
                    aria-label="Copy API key"
                    title="Copy key"
                  >
                    <Icon
                      icon={copiedKey ? "mdi:check-bold" : "mdi:content-copy"}
                      className={`text-lg ${
                        copiedKey
                          ? "text-emerald-600 dark:text-emerald-400"
                          : "text-gray-500 dark:text-zinc-400"
                      }`}
                    />
                  </button>
                </div>
              </div>
            </div>
          </div>

          <div
            className="group relative overflow-hidden rounded-[30px] border border-gray-200 bg-white/80 p-8 shadow-[0_10px_30px_rgba(15,23,42,0.05)] backdrop-blur-xl transition-all duration-500 hover:-translate-y-1 hover:border-gray-300 hover:shadow-[0_18px_40px_rgba(15,23,42,0.08)] md:col-span-2 dark:border-zinc-800 dark:bg-zinc-900/70 dark:hover:border-zinc-700"
            style={{ animation: "fadeInUp 700ms ease both 360ms" }}
          >
            <div className="absolute -right-16 -top-16 h-56 w-56 rounded-full bg-pink-500/10 blur-3xl transition-transform duration-500 group-hover:scale-125" />

            <div className="relative space-y-5">
              <div className="flex items-start justify-between gap-4">
                <div className="flex items-center gap-3">
                  <span className="flex h-12 w-12 items-center justify-center rounded-2xl bg-pink-500/10 ring-1 ring-black/5 dark:bg-pink-400/10">
                    <Icon
                      icon="mdi:chart-box-outline"
                      className="text-xl text-pink-600 dark:text-pink-400"
                    />
                  </span>
                  <div>
                    <h3 className="text-2xl font-bold tracking-tight text-gray-950 dark:text-white">
                      Real-Time Ingestion Analytics
                    </h3>
                    <p className="mt-2 max-w-2xl text-sm leading-7 text-gray-600 dark:text-zinc-400">
                      Track throughput, retrieval latency, and token usage with a clean dashboard that feels alive.
                    </p>
                  </div>
                </div>

                <span className="hidden rounded-full border border-gray-200 bg-white px-3 py-1 text-[10px] font-bold uppercase tracking-[0.2em] text-gray-600 dark:border-zinc-800 dark:bg-zinc-950 dark:text-zinc-300 sm:inline-flex">
                  Live Metrics
                </span>
              </div>

              <div className="flex h-32 items-end gap-3 rounded-[22px] border border-gray-200 bg-white p-4 shadow-sm dark:border-zinc-800 dark:bg-zinc-950">
                {[45, 60, 30, 80, 55, 90, 70, 85].map((h, i) => (
                  <div key={i} className="flex-1">
                    <div
                      className={`w-full rounded-md transition-all duration-700 ${
                        i === 5
                          ? "bg-gray-950 dark:bg-white"
                          : "bg-gray-100 dark:bg-zinc-800"
                      }`}
                      style={{
                        height: `${h * 0.7}px`,
                        animation: `fadeInUp 650ms ease both ${i * 80}ms`,
                      }}
                    />
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      </div>

    </section>
  );
};

export default FeaturesSection;