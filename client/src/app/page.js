"use client";

import React from "react";
import Navbar from "./components/Landing/Navbar";
import HeroSection from "./components/Landing/HeroSection";
import FeaturesSection from "./components/Landing/FeaturesSection";
import BenefitsSection from "./components/Landing/BenefitsSection";
import HowItWorksSection from "./components/Landing/HowItWorksSection";
import TestimonialsSection from "./components/Landing/TestimonialsSection";
import CTASection from "./components/Landing/CTASection";
import Footer from "./components/Landing/Footer";

export default function Home() {
  return (
    <div className="min-h-screen text-gray-900 dark:text-zinc-100 transition-colors duration-200 relative overflow-x-hidden">
      {/* Global Animated Background Layer */}
      <div className="fixed inset-0 z-0 pointer-events-none overflow-hidden bg-white dark:bg-zinc-950 transition-colors duration-200">
        <div className="absolute inset-0 bg-grid-pattern opacity-[0.03] dark:opacity-[0.05]" />
        <div className="absolute top-[10%] left-[-10%] w-[50vw] h-[50vw] bg-indigo-500/10 dark:bg-indigo-500/10 rounded-full blur-[120px] animate-pulse-glow" />
        <div className="absolute bottom-[10%] right-[-10%] w-[50vw] h-[50vw] bg-violet-500/10 dark:bg-violet-500/10 rounded-full blur-[120px] animate-pulse-glow [animation-delay:2000ms]" />
      </div>

      <div className="relative z-10">
        {/* Sticky Header Navigation */}
        <Navbar />

        {/* Hero Section */}
        <HeroSection />

        {/* Platform Features Grid */}
        <FeaturesSection />

        {/* Alternating Platform Benefits */}
        <BenefitsSection />

        {/* Stepped Process Workflow */}
        <HowItWorksSection />

        {/* Client Statistics & Testimonials */}
        <TestimonialsSection />

        {/* Interactive Conversion CTA */}
        <CTASection />

        {/* Universal Footer */}
        <Footer />
      </div>
    </div>
  );
}
