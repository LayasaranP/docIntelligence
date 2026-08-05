"use client";

import React, { useState } from "react";
import { Icon } from "@iconify/react";
import axios from "axios";
// import { usePostData, useDeleteData } from "../utils/apiCall";

const ApiKeys = () => {
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [loading, setLoading] = useState(false);
  const [generatedKey, setGeneratedKey] = useState(null);
  const [showSuccessUI, setShowSuccessUI] = useState(false); 
  const [copied, setCopied] = useState(false);

  const handleCopy = (text) => {
    navigator.clipboard.writeText(text);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  // --- SUB-COMPONENT ---
  const GenerateApiKeyModal = ({ onClose }) => {

    // const postMutation = usePostData();
    // const deleteMutation = useDeleteData();

    const [apiData, setApiData] = useState({
      api_name: "",
      user_id: "69a55632e72d6fc1b0a2d171",
      expire_at: "",
    });

    const handleGenerateKey = async () => {
       const response = await axios.post("http://localhost:8000/api/V1/api-keys/generate", apiData);
       if ( response.data ) {
        setLoading(false)
        setGeneratedKey(response.data);
        setIsModalOpen(false);
       } else {
        setLoading(true);
       }
       
    }

    return (
      <div className="flex flex-col gap-6 w-full max-w-md bg-white dark:bg-zinc-900 p-6 rounded-xl border border-slate-200 dark:border-zinc-800 shadow-2xl animate-in fade-in zoom-in duration-200 transition-colors">
        <div className="flex justify-between items-center">
          <h1 className="text-2xl font-bold text-slate-900 dark:text-zinc-100">
            {showSuccessUI ? "API Key Generated" : "Create New API Key"}
          </h1>
          {!showSuccessUI && (
            <Icon
              icon="mdi:close"
              className="text-2xl text-gray-600 dark:text-zinc-400 cursor-pointer hover:text-black dark:hover:text-white"
              onClick={onClose}
            />
          )}
        </div>

        <hr className="border-slate-200 dark:border-zinc-800" />

        {showSuccessUI ? (
          /* SUCCESS UI: Display full key once */
          <div className="space-y-6">
            <div className="bg-amber-50 dark:bg-amber-950/20 border border-amber-200 dark:border-amber-900/40 p-4 rounded-lg flex gap-3">
              <Icon icon="mdi:alert-circle" className="text-amber-600 dark:text-amber-400 text-2xl shrink-0" />
              <p className="text-sm text-amber-800 dark:text-amber-300">
                <strong>Important:</strong> Copy this key now. For your security, we won't show it again. If you lose it, you'll need to create a new one.
              </p>
            </div>

            <div className="flex flex-col gap-2">
              <label className="text-xs font-semibold text-slate-500 dark:text-zinc-400 uppercase">Your API Key</label>
              <div className="flex items-center gap-2 bg-slate-50 dark:bg-zinc-800 border border-slate-200 dark:border-zinc-700 p-3 rounded-lg group">
                <code className="flex-1 font-mono text-sm break-all text-slate-900 dark:text-zinc-100">
                  {generatedKey?.api_key}
                </code>
                <button
                  onClick={() => handleCopy(generatedKey?.api_key)}
                  className="p-2 hover:bg-slate-200 dark:hover:bg-zinc-800 rounded-md transition-colors"
                  title="Copy to clipboard"
                >
                  <Icon 
                    icon={copied ? "mdi:check-bold" : "mdi:content-copy"} 
                    className={copied ? "text-green-600" : "text-slate-600 dark:text-zinc-400"}
                  />
                </button>
              </div>
            </div>

            <button
              onClick={() => {
                setShowSuccessUI(false);
                onClose();
              }}
              className="w-full bg-black hover:bg-zinc-800 dark:bg-white dark:text-black dark:hover:bg-zinc-200 text-white py-3 rounded-lg font-medium transition-colors"
            >
              I've saved my key
            </button>
          </div>
        ) : (
          /* FORM UI */
          <>
            <div className="flex flex-col gap-2">
              <label className="font-medium text-slate-700 dark:text-zinc-300">Name</label>
              <input
                type="text"
                value={apiData.api_name || ""}
                onChange={(e) => setApiData({ ...apiData, api_name: e.target.value })}
                placeholder="e.g. Production-Server"
                className="bg-neutral-50 dark:bg-zinc-800 border border-gray-300 dark:border-zinc-700 text-slate-900 dark:text-zinc-100 rounded-lg p-2 focus:ring-2 focus:ring-black dark:focus:ring-white outline-none"
              />
            </div>

            <div className="flex flex-col gap-2">
              <label className="font-medium text-slate-700 dark:text-zinc-300">Expiration</label>
              <input
                type="date"
                value={apiData.expire_at || ""}
                onChange={(e) => setApiData({ ...apiData, expire_at: e.target.value })}
                className="bg-neutral-50 dark:bg-zinc-800 border border-gray-300 dark:border-zinc-700 text-slate-900 dark:text-zinc-100 rounded-lg p-2 focus:ring-2 focus:ring-black dark:focus:ring-white outline-none"
              />
            </div>

            <div className="flex gap-3 justify-end mt-4">
              <button onClick={onClose} className="px-4 py-2 hover:bg-neutral-100 dark:hover:bg-zinc-800 text-slate-700 dark:text-zinc-300 rounded-lg">
                Cancel
              </button>
              <button
                onClick={handleGenerateKey}
                disabled={loading || !apiData.api_name}
                className="bg-black hover:bg-zinc-800 dark:bg-white dark:text-black dark:hover:bg-zinc-200 text-white px-6 py-2 rounded-lg disabled:bg-slate-400 dark:disabled:bg-zinc-700 transition-colors"
              >
                {loading ? "Generating..." : "Create Key"}
              </button>
            </div>
          </>
        )}
      </div>
    );
  };

  return (
    <div className="relative min-h-screen bg-slate-50 dark:bg-zinc-950/20 transition-colors duration-200">
      <div className="flex flex-col gap-3 p-7 space-y-6">
        <div className="flex md:flex-row md:items-end justify-between gap-4">
          <div>
            <h1 className="text-2xl font-bold text-slate-900 dark:text-zinc-100">API Keys</h1>
            <p className="text-slate-500 dark:text-zinc-400 mt-1">Manage keys to authenticate your applications.</p>
          </div>
          <button
            onClick={() => setIsModalOpen(true)}
            className="flex items-center p-2 gap-2 bg-black hover:bg-zinc-800 dark:bg-white dark:text-black dark:hover:bg-zinc-200 text-white rounded-lg px-4 transition-colors"
          >
            <Icon icon="mdi:plus" className="text-xl" />
            <span className="font-medium">Generate New Key</span>
          </button>
        </div>

        {/* Security Info Card */}
        <div className="flex flex-col box-content p-4 gap-4 bg-white dark:bg-zinc-900 rounded-xl shadow-sm border border-slate-100 dark:border-zinc-800 transition-colors">
          <div className="flex gap-3">
            <Icon icon="mdi:shield-alert-outline" className="text-3xl shrink-0 text-slate-800 dark:text-zinc-200" />
            <div className="space-y-1">
              <p className="font-bold text-xl text-slate-800 dark:text-zinc-200">Keep your API keys secure</p>
              <p className="text-sm text-slate-600 dark:text-zinc-400 opacity-90">
                1. For security reasons, keys are only displayed <strong>once</strong> upon creation.
              </p>
              <p className="text-sm text-slate-600 dark:text-zinc-400">2. Rotate keys regularly to minimize leaks.</p>
              <p className="text-sm text-slate-600 dark:text-zinc-400">3. Do not share your keys in publicly accessible areas.</p>
            </div>
          </div>
        </div>
      </div>

      {isModalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 dark:bg-black/70 backdrop-blur-sm">
          <GenerateApiKeyModal onClose={() => setIsModalOpen(false)} />
        </div>
      )}

      {/* Table Section */}
      <div className="px-7">
        <div className="overflow-x-auto bg-white dark:bg-zinc-900 rounded-xl shadow-sm border border-slate-200 dark:border-zinc-800 transition-colors">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="border-b border-slate-100 dark:border-zinc-800 text-slate-500 dark:text-zinc-400 text-sm font-semibold uppercase tracking-wider">
                <th className="px-6 py-4">Name & Status</th>
                <th className="px-6 py-4">Secret Key</th>
                <th className="px-6 py-4">Created</th>
                <th className="px-6 py-4 text-center">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-zinc-800">
              {generatedKey ? (
                <tr className="hover:bg-slate-50 dark:hover:bg-zinc-800/40 transition-colors">
                  <td className="px-6 py-4">
                    <div className="flex flex-col">
                      <span className="font-medium text-slate-900 dark:text-zinc-100">{generatedKey.apikey_name}</span>
                      <span className="text-xs text-green-500 flex items-center gap-1">
                        <span className="h-1.5 w-1.5 rounded-full bg-green-500"></span> Active
                      </span>
                    </div>
                  </td>
                  <td className="px-6 py-4 font-mono text-sm text-slate-600 dark:text-zinc-400">
                    {generatedKey.api_key.substring(0, 8)} ••••••••••••••••
                  </td>
                  <td className="px-6 py-4 text-sm text-slate-500 dark:text-zinc-400">
                    {generatedKey.created_at || "Just now"}
                  </td>
                  <td className="px-6 py-4 text-center">
                    <button className="text-slate-400 dark:text-zinc-500 hover:text-red-500 transition-colors">
                      <Icon icon="mdi:delete" className="text-xl" />
                    </button>
                  </td>
                </tr>
              ) : (
                <tr>
                  <td colSpan="4" className="px-6 py-10 text-center text-slate-400 dark:text-zinc-500 italic">
                    No API keys generated yet.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default ApiKeys;