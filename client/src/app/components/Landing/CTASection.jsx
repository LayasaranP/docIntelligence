"use client";

import React from "react";
import Link from "next/link";
import { Icon } from "@iconify/react";

const CTASection = () => {
  return (
    <section id="pricing" className="py-24 transition-colors">
      <div className="max-w-7xl mx-auto px-6 lg:px-8">
        
        {/* CTA Card Container */}
        <div className="relative bg-black dark:bg-zinc-900 rounded-3xl p-12 lg:p-16 overflow-hidden text-center shadow-2xl border border-zinc-800">
          
          {/* Ambient blur lights */}
          <div className="absolute -top-24 -left-24 w-72 h-72 bg-indigo-500/20 rounded-full blur-3xl pointer-events-none" />
          <div className="absolute -bottom-24 -right-24 w-72 h-72 bg-purple-500/20 rounded-full blur-3xl pointer-events-none" />

          {/* Card Content */}
          <div className="relative z-10 max-w-3xl mx-auto space-y-6">
            <h2 className="text-3xl sm:text-4xl lg:text-5xl font-extrabold text-white tracking-tight leading-tight">
              Ready to Accelerate Your Document Intelligence?
            </h2>
            <p className="text-sm sm:text-base text-zinc-400 max-w-xl mx-auto leading-relaxed">
              Sign up today and get access to unlimited local document uploads, instant chatbot groundings, and API key microservice integrations. No credit card required.
            </p>
            <div className="pt-4 flex flex-col sm:flex-row items-center justify-center gap-4">
              <Link
                href="/dashboard"
                className="w-full sm:w-auto flex items-center justify-center gap-2.5 px-8 py-4 bg-white hover:bg-zinc-100 text-black font-semibold rounded-xl text-base transition-all duration-200 transform hover:-translate-y-0.5 shadow-md hover:shadow-lg"
              >
                <span>Get Started For Free</span>
                <Icon icon="mdi:rocket-launch-outline" className="text-lg" />
              </Link>
              <Link
                href="/dashboard"
                className="w-full sm:w-auto flex items-center justify-center gap-2 px-8 py-4 bg-zinc-950 hover:bg-zinc-900 text-zinc-300 border border-zinc-800 font-semibold rounded-xl text-base transition-colors"
              >
                Launch Developer Console
              </Link>
            </div>
          </div>

        </div>

      </div>
    </section>
  );
};

export default CTASection;
