"use client";

import React from "react";
import { Icon } from "@iconify/react";

const steps = [
  {
    step: "01",
    icon: "mdi:upload-outline",
    title: "Ingest Datasets",
    description:
      "Drop PDFs, employee handbooks, text logs, CSVs, or Word documents directly into the ingestion hub. We support single files up to 50MB.",
    badge: "Ingestion Layer",
    accent: "from-sky-500 to-cyan-400",
    tint: "bg-sky-500/10 dark:bg-sky-400/10",
    textColor: "text-sky-600 dark:text-sky-400",
  },
  {
    step: "02",
    icon: "mdi:vector-difference",
    title: "Graph Segment Chunking",
    description:
      "The engine parses paragraphs, generates embeddings, and maps relationships between document fragments for stronger context retrieval.",
    badge: "Processing Layer",
    accent: "from-violet-500 to-indigo-400",
    tint: "bg-violet-500/10 dark:bg-violet-400/10",
    textColor: "text-violet-600 dark:text-violet-400",
  },
  {
    step: "03",
    icon: "mdi:forum-outline",
    title: "Playground Grounding Check",
    description:
      "Open the sandbox, test prompts, tune temperature, inspect retrieved context, and validate the quality of every answer.",
    badge: "Testing Layer",
    accent: "from-emerald-500 to-teal-400",
    tint: "bg-emerald-500/10 dark:bg-emerald-400/10",
    textColor: "text-emerald-600 dark:text-emerald-400",
  },
  {
    step: "04",
    icon: "mdi:api",
    title: "Integrate Secure Endpoints",
    description:
      "Issue signed API keys, connect from your application servers, and fetch grounded responses through secure endpoints.",
    badge: "Integration Layer",
    accent: "from-pink-500 to-rose-400",
    tint: "bg-pink-500/10 dark:bg-pink-400/10",
    textColor: "text-pink-600 dark:text-pink-400",
  },
];

const HowItWorksSection = () => {
  return (
    <section
      id="how-it-works"
      className="relative overflow-hidden py-28 transition-colors duration-300"
    >
      <div className="pointer-events-none absolute inset-0">
        <div className="absolute -top-24 left-1/4 h-72 w-72 rounded-full bg-sky-500/10 blur-3xl animate-pulse-glow" />
        <div className="absolute top-1/3 right-0 h-80 w-80 rounded-full bg-violet-500/10 blur-3xl animate-pulse-glow [animation-delay:1200ms]" />
        <div className="absolute bottom-0 left-0 h-72 w-72 rounded-full bg-emerald-500/10 blur-3xl animate-pulse-glow [animation-delay:800ms]" />
      </div>

      <div className="relative mx-auto max-w-7xl px-6 lg:px-8">
        <div className="mx-auto mb-20 max-w-3xl text-center">
          <div className="mb-4 inline-flex items-center gap-2 rounded-full border border-gray-200/80 bg-white/70 px-4 py-2 text-[11px] font-semibold uppercase tracking-[0.24em] text-indigo-600 shadow-sm backdrop-blur dark:border-zinc-800 dark:bg-zinc-900/70 dark:text-indigo-400">
            <span className="h-2 w-2 rounded-full bg-indigo-500" />
            Platform Workflow
          </div>

          <h2 className="bg-linear-to-r from-gray-950 via-gray-800 to-gray-500 bg-clip-text text-4xl font-black tracking-tight text-transparent sm:text-5xl dark:from-white dark:via-zinc-200 dark:to-zinc-500">
            How the System Works
          </h2>

          <p className="mx-auto mt-5 max-w-2xl text-base leading-7 text-gray-600 dark:text-zinc-400 sm:text-lg">
            A visual overview of the RAG pipeline, from raw documents to secure API outputs.
          </p>
        </div>

        <div className="relative">
          <div className="absolute left-1/2 top-8 hidden h-[calc(100%-4rem)] w-px -translate-x-1/2 border-r border-dashed border-gray-200 dark:border-zinc-800 lg:block" />

          <div className="space-y-14 lg:space-y-20">
            {steps.map((item, idx) => {
              const isEven = idx % 2 === 0;

              return (
                <div
                  key={item.step}
                  className="grid items-center gap-8 lg:grid-cols-[1fr_auto_1fr]"
                >
                  <div
                    className={`order-2 lg:order-1 lg:row-start-1 ${
                      isEven ? "lg:justify-self-end lg:col-start-1" : "lg:col-start-3"
                    }`}
                    style={{ animation: `fadeInUp 700ms ease both ${idx * 180}ms` }}
                  >
                    <div className="group relative overflow-hidden rounded-[28px] border border-gray-200 bg-white/80 p-6 shadow-[0_10px_30px_rgba(15,23,42,0.05)] backdrop-blur-xl transition-all duration-500 hover:-translate-y-1 hover:border-gray-300 hover:shadow-[0_18px_40px_rgba(15,23,42,0.08)] dark:border-zinc-800 dark:bg-zinc-900/70 dark:hover:border-zinc-700">
                      <div
                        className={`absolute inset-x-0 top-0 h-1 bg-linear-to-r ${item.accent}`}
                      />
                      <div
                        className={`absolute -right-10 -top-10 h-28 w-28 rounded-full ${item.tint} blur-2xl transition-transform duration-500 group-hover:scale-125`}
                      />

                      <div className="relative space-y-4">
                        <div className="flex items-center gap-3">
                          <span
                            className={`inline-flex h-11 w-11 items-center justify-center rounded-2xl ${item.tint} ring-1 ring-black/5 transition-transform duration-300 group-hover:scale-105`}
                          >
                            <Icon
                              icon={item.icon}
                              className={`text-xl ${item.textColor}`}
                            />
                          </span>

                          <span
                            className={`inline-flex items-center rounded-full border border-gray-200 bg-white px-3 py-1 text-[10px] font-bold uppercase tracking-[0.22em] ${item.textColor} dark:border-zinc-800 dark:bg-zinc-950`}
                          >
                            {item.badge}
                          </span>
                        </div>

                        <div className="flex items-start justify-between gap-4">
                          <h3 className="max-w-xl text-2xl font-bold tracking-tight text-gray-950 dark:text-white">
                            {item.title}
                          </h3>
                          <span className="hidden rounded-full border border-gray-200 bg-gray-50 px-3 py-1 text-sm font-black text-gray-800 dark:border-zinc-800 dark:bg-zinc-950 dark:text-white sm:inline-flex">
                            {item.step}
                          </span>
                        </div>

                        <p className="max-w-2xl text-sm leading-7 text-gray-600 dark:text-zinc-400">
                          {item.description}
                        </p>
                      </div>
                    </div>
                  </div>

                  <div className="relative order-1 flex items-center justify-center lg:order-2 lg:col-start-2 lg:row-start-1">
                    <div className="absolute h-16 w-16 rounded-full bg-white/60 blur-md dark:bg-zinc-900/60" />
                    <div className="absolute h-24 w-24 rounded-full border border-gray-200/70 dark:border-zinc-800/70 animate-ping opacity-50 [animation-duration:2.4s]" />
                    <div className="relative z-10 flex h-14 w-14 items-center justify-center rounded-2xl border border-gray-200 bg-white text-sm font-black text-gray-900 shadow-lg ring-8 ring-white/70 transition-transform duration-300 group-hover:scale-110 dark:border-zinc-800 dark:bg-zinc-950 dark:text-white dark:ring-zinc-950/70">
                      {item.step}
                    </div>
                  </div>

                  <div className={`${isEven ? "lg:col-start-3" : "lg:col-start-1"} order-3 hidden lg:block lg:row-start-1`} />
                </div>
              );
            })}
          </div>
        </div>
      </div>
    </section>
  );
};

export default HowItWorksSection;