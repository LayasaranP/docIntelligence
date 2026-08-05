import React from 'react';

const Documents = () => {
  return (
    <div className="p-8 bg-neutral-100/90 dark:bg-zinc-950/20 min-h-screen transition-colors duration-200">
      <h1 className="text-2xl font-bold mb-2 text-gray-900 dark:text-zinc-100">Documents</h1>
      <p className="text-gray-500 dark:text-zinc-400 mb-6">Upload and manage documents for your knowledge base. They will be automatically processed and embedded.</p>
      
      {/* Upload Area */}
      <div className="border-2 border-dashed border-gray-300 dark:border-zinc-800 rounded-xl p-12 flex flex-col items-center justify-center bg-white dark:bg-zinc-900 mb-8 transition-colors duration-200">
        <div className="w-12 h-12 bg-gray-100 dark:bg-zinc-800 rounded-full flex items-center justify-center mb-4">
          <svg className="w-6 h-6 text-gray-600 dark:text-zinc-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 16V8m0 0l-4 4m4-4l4 4m-4 4v8" />
          </svg>
        </div>
        <p className="text-lg font-semibold text-gray-900 dark:text-zinc-100">Click or drag and drop files here</p>
        <p className="text-sm text-gray-500 dark:text-zinc-400 mb-4">Supports PDF, DOCX, TXT, CSV (Max 50MB per file)</p>
        <button className="px-4 py-2 border border-gray-300 dark:border-zinc-700 rounded-lg text-sm font-medium hover:bg-gray-50 dark:hover:bg-zinc-800 text-gray-700 dark:text-zinc-300 transition-colors">Select Files</button>
      </div>

      {/* Processing Queue */}
      <div className="mb-8">
        <h2 className="text-lg font-semibold mb-4 text-gray-900 dark:text-zinc-100">Processing Queue</h2>
        <div className="space-y-3">
          <div className="bg-white dark:bg-zinc-900 p-4 rounded-xl border border-gray-100 dark:border-zinc-800 flex items-center justify-between shadow-sm transition-colors duration-200">
            <div className="flex items-center gap-3">
              <div className="p-2 bg-gray-50 dark:bg-zinc-800 rounded">📄</div>
              <div>
                <p className="text-sm font-medium text-gray-900 dark:text-zinc-100">Q3_Financial_Report.pdf</p>
                <p className="text-xs text-gray-400 dark:text-zinc-500">4.2 MB • Uploading...</p>
              </div>
            </div>
            <div className="flex items-center gap-4 flex-1 max-w-md mx-8">
              <div className="flex-1 h-1 bg-gray-100 dark:bg-zinc-800 rounded-full overflow-hidden">
                <div className="h-full bg-black dark:bg-white" style={{ width: '45%' }}></div>
              </div>
              <span className="text-xs font-medium text-gray-900 dark:text-zinc-100">45%</span>
            </div>
            <button className="text-gray-400 dark:text-zinc-500 hover:text-gray-600 dark:hover:text-zinc-300">×</button>
          </div>
          
          <div className="bg-white dark:bg-zinc-900 p-4 rounded-xl border border-gray-100 dark:border-zinc-800 flex items-center justify-between shadow-sm transition-colors duration-200">
            <div className="flex items-center gap-3">
              <div className="p-2 bg-gray-50 dark:bg-zinc-800 rounded">📄</div>
              <div>
                <p className="text-sm font-medium text-gray-900 dark:text-zinc-100">Employee_Handbook_2024.docx</p>
                <p className="text-xs text-gray-400 dark:text-zinc-500">1.8 MB • Processing (Chunking)...</p>
              </div>
            </div>
            <div className="flex items-center gap-4 flex-1 max-w-md mx-8">
              <div className="flex-1 h-1 bg-gray-100 dark:bg-zinc-800 rounded-full overflow-hidden">
                <div className="h-full bg-gray-200 dark:bg-zinc-700" style={{ width: '0%' }}></div>
              </div>
              <span className="text-xs font-medium text-gray-900 dark:text-zinc-100">—</span>
            </div>
            <button className="text-gray-400 dark:text-zinc-500 hover:text-gray-600 dark:hover:text-zinc-300">×</button>
          </div>
        </div>
      </div>

      {/* Document Library */}
      <div className="bg-white dark:bg-zinc-900 rounded-xl border border-gray-200 dark:border-zinc-800 shadow-sm overflow-hidden transition-colors duration-200">
        <div className="p-4 border-b border-gray-100 dark:border-zinc-800 flex justify-between items-center">
          <h2 className="text-lg font-semibold text-gray-900 dark:text-zinc-100">Document Library</h2>
          <div className="relative">
            <input 
              type="text" 
              placeholder="Search documents..." 
              className="pl-9 pr-4 py-2 border border-gray-200 dark:border-zinc-700 bg-white dark:bg-zinc-800 rounded-lg text-sm focus:outline-none focus:ring-1 focus:ring-black dark:focus:ring-white w-64 text-gray-900 dark:text-zinc-100"
            />
            <span className="absolute left-3 top-2.5 text-gray-400 dark:text-zinc-500">🔍</span>
          </div>
        </div>
        <table className="w-full text-left">
          <thead>
            <tr className="text-xs font-semibold text-gray-400 dark:text-zinc-500 uppercase tracking-wider border-b border-gray-100 dark:border-zinc-800">
              <th className="px-6 py-4">Name</th>
              <th className="px-6 py-4">Size</th>
              <th className="px-6 py-4">Status</th>
              <th className="px-6 py-4">Upload Date</th>
              <th className="px-6 py-4 text-right">Action</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-100 dark:divide-zinc-800">
            {[
              { name: 'API_Documentation_v2.pdf', size: '3.1 MB', status: 'Embedded', date: 'Today, 10:42' },
              { name: 'Customer_Support_Logs_Jan.csv', size: '12.4 MB', status: 'Embedded', date: 'Yesterday, 14:15' },
              { name: 'Marketing_Guidelines_Old.txt', size: '0.5 MB', status: 'Failed', date: 'Oct 24, 2023' },
              { name: 'Product_Requirements_Q4.docx', size: '2.2 MB', status: 'Embedded', date: 'Oct 20, 2023' },
            ].map((doc, i) => (
              <tr key={i} className="text-sm hover:bg-gray-50 dark:hover:bg-zinc-800/40 transition-colors text-gray-900 dark:text-zinc-100">
                <td className="px-6 py-4 flex items-center gap-2">
                  <span>📄</span> {doc.name}
                </td>
                <td className="px-6 py-4 text-gray-500 dark:text-zinc-400">{doc.size}</td>
                <td className="px-6 py-4">
                  <span className={`px-2.5 py-0.5 rounded-full text-xs font-medium transition-colors ${
                    doc.status === 'Embedded' ? 'bg-black text-white dark:bg-white dark:text-black' : 'bg-gray-100 text-gray-600 border border-gray-200 dark:bg-zinc-800 dark:text-zinc-400 dark:border-zinc-700'
                  }`}>
                    {doc.status}
                  </span>
                </td>
                <td className="px-6 py-4 text-gray-500 dark:text-zinc-400">{doc.date}</td>
                <td className="px-6 py-4 text-right">
                  <button className="text-gray-400 dark:text-zinc-500 hover:text-red-500">🗑️</button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default Documents;
