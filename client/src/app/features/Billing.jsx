import React from 'react';
import { Icon } from '@iconify/react';

const Billing = () => {
  return (
    <div className="p-8 bg-gray-100/90 dark:bg-zinc-950/20 min-h-screen transition-colors duration-200">
      <h1 className="text-2xl font-bold mb-1 text-gray-900 dark:text-zinc-100">Billing & Subscription</h1>
      <p className="text-gray-500 dark:text-zinc-400 mb-8 text-sm">Manage your billing information, active plan, and view invoices.</p>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
        {/* Current Plan */}
        <div className="bg-white dark:bg-zinc-900 p-6 rounded-2xl border border-gray-100 dark:border-zinc-800 shadow-sm relative overflow-hidden transition-colors duration-200">
          <span className="absolute top-4 right-4 px-2 py-1 bg-black dark:bg-white text-white dark:text-black text-[10px] font-bold rounded uppercase">Current Plan</span>
          <h2 className="text-sm font-medium text-gray-500 dark:text-zinc-400 mb-4">Enterprise Pro</h2>
          <div className="flex items-baseline gap-1 mb-6">
            <span className="text-4xl font-bold text-gray-900 dark:text-zinc-100">$499</span>
            <span className="text-gray-400 dark:text-zinc-500 text-sm">/month</span>
          </div>
          <ul className="space-y-3 mb-8">
            <li className="text-sm flex items-center gap-2">✅ <span className="text-gray-600 dark:text-zinc-300">Up to 100,000 Documents</span></li>
            <li className="text-sm flex items-center gap-2">✅ <span className="text-gray-600 dark:text-zinc-300">100M Tokens per month</span></li>
            <li className="text-sm flex items-center gap-2">✅ <span className="text-gray-600 dark:text-zinc-300">Dedicated IP & Priority SLA Support</span></li>
          </ul>
          <div className="mb-6">
            <div className="flex justify-between text-xs mb-2">
              <span className="font-semibold text-gray-900 dark:text-zinc-200">Token Usage This Month</span>
              <span className="text-gray-400 dark:text-zinc-500">42.1M / 100M</span>
            </div>
            <div className="h-2 bg-gray-100 dark:bg-zinc-800 rounded-full overflow-hidden">
              <div className="h-full bg-black dark:bg-white" style={{ width: '42.1%' }}></div>
            </div>
          </div>
          <div className="flex gap-3">
            <button className="flex-1 py-2 bg-black dark:bg-white text-white dark:text-black text-sm font-semibold rounded-lg hover:bg-gray-800 dark:hover:bg-zinc-200 transition-colors">Change Plan</button>
            <button className="flex-1 py-2 border border-gray-200 dark:border-zinc-700 text-sm font-semibold rounded-lg hover:bg-gray-50 dark:hover:bg-zinc-800 text-gray-700 dark:text-zinc-300 transition-colors">Cancel Subscription</button>
          </div>
        </div>

        {/* Payment Method */}
        <div className="bg-white dark:bg-zinc-900 p-6 rounded-2xl border border-gray-100 dark:border-zinc-800 shadow-sm transition-colors duration-200">
          <h2 className="text-sm font-medium text-gray-500 dark:text-zinc-400 mb-4">Payment Method</h2>
          <p className="text-xs text-gray-400 dark:text-zinc-500 mb-4">Manage your billing information and payment details.</p>
          
          <div className="flex items-center justify-between p-4 border border-gray-200 dark:border-zinc-800 rounded-xl mb-6">
            <div className="flex items-center gap-3">
              <div className="w-10 h-6 bg-gray-100 dark:bg-zinc-800 rounded border border-gray-200 dark:border-zinc-700 flex items-center justify-center font-bold text-[8px] text-gray-800 dark:text-zinc-200">VISA</div>
              <div>
                <p className="text-sm font-semibold text-gray-900 dark:text-zinc-200">Visa ending in 4242</p>
                <p className="text-xs text-gray-400 dark:text-zinc-500">Expires 12/2025</p>
              </div>
            </div>
            <span className="text-[10px] font-bold text-gray-400 dark:text-zinc-500 border border-gray-200 dark:border-zinc-700 px-1.5 py-0.5 rounded">Default</span>
          </div>

          <div className="mb-6">
            <h3 className="text-xs font-bold text-gray-900 dark:text-zinc-200 mb-2 uppercase">Billing Address</h3>
            <p className="text-sm text-gray-500 dark:text-zinc-400 leading-relaxed">
              Acme Corp Inc.<br />
              123 Enterprise Way, Suite 400<br />
              San Francisco, CA 94105<br />
              United States
            </p>
          </div>

          <div className="flex gap-3">
            <button className="flex-1 py-2 border border-gray-200 dark:border-zinc-700 text-sm font-semibold rounded-lg hover:bg-gray-50 dark:hover:bg-zinc-800 text-gray-700 dark:text-zinc-300 transition-colors">Update Payment Method</button>
            <button className="flex-1 py-2 border border-gray-200 dark:border-zinc-700 text-sm font-semibold rounded-lg hover:bg-gray-50 dark:hover:bg-zinc-800 text-gray-700 dark:text-zinc-300 transition-colors">Edit Address</button>
          </div>
        </div>
      </div>

      {/* Billing History */}
      <div className="bg-white dark:bg-zinc-900 rounded-2xl border border-gray-100 dark:border-zinc-800 shadow-sm overflow-hidden transition-colors duration-200">
        <div className="p-4 border-b border-gray-50 dark:border-zinc-800 flex justify-between items-center">
          <h2 className="text-sm font-bold text-gray-900 dark:text-zinc-100">Billing History</h2>
          <button className="text-xs font-semibold px-3 py-1.5 border border-gray-200 dark:border-zinc-700 rounded-lg hover:bg-gray-50 dark:hover:bg-zinc-800 text-gray-700 dark:text-zinc-300 transition-colors flex items-center gap-2">
            <Icon icon="mdi:download" className="text-lg" /> Download All
          </button>
        </div>
        <table className="w-full text-left">
          <thead>
            <tr className="text-[10px] font-bold text-gray-400 dark:text-zinc-500 uppercase tracking-wider bg-gray-50/50 dark:bg-zinc-800/30">
              <th className="px-6 py-3">Date</th>
              <th className="px-6 py-3">Invoice ID</th>
              <th className="px-6 py-3">Amount</th>
              <th className="px-6 py-3">Status</th>
              <th className="px-6 py-3 text-right">Action</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-50 dark:divide-zinc-800">
            {[
              { date: 'Oct 01, 2023', id: 'INV-2023-10-001', amount: '$499.00', status: 'Paid' },
              { date: 'Sep 01, 2023', id: 'INV-2023-09-042', amount: '$499.00', status: 'Paid' },
              { date: 'Aug 01, 2023', id: 'INV-2023-08-118', amount: '$499.00', status: 'Paid' },
              { date: 'Jul 01, 2023', id: 'INV-2023-07-091', amount: '$299.00', status: 'Paid' },
            ].map((inv, i) => (
              <tr key={i} className="text-sm hover:bg-gray-50/40 dark:hover:bg-zinc-800/30 transition-colors">
                <td className="px-6 py-4 text-gray-600 dark:text-zinc-300">{inv.date}</td>
                <td className="px-6 py-4 text-gray-400 dark:text-zinc-500">{inv.id}</td>
                <td className="px-6 py-4 font-semibold text-gray-900 dark:text-zinc-200">{inv.amount}</td>
                <td className="px-6 py-4">
                  <span className="bg-black dark:bg-white text-white dark:text-black text-[10px] font-bold px-2 py-0.5 rounded uppercase">{inv.status}</span>
                </td>
                <td className="px-6 py-4 text-right">
                  <button className="text-gray-400 dark:text-zinc-500 hover:text-black dark:hover:text-white transition-colors"><Icon icon="mdi:download" className="text-lg" /></button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default Billing;
