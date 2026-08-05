import React from 'react';
import Cards from '../UI/Cards';

const Dashboard = () => {
  const stats = [
    { id: 1, name: "Total Documents", usage: "1,248", icon: "mdi:file-document-multiple", day: "12 this week" },
    { id: 2, name: "Total API Calls", usage: "845.2K", icon: "mdi:lightning-bolt", day: "5.4% vs last month" },
    { id: 3, name: "Total Conversations", usage: "12,491", icon: "mdi:message-text-outline", day: "14% vs last month" },
    { id: 4, name: "Token Usage", usage: "42.1M", icon: "mdi:pound", day: "2.1% vs last month" },
  ];

  return (
    <div className="p-6 overflow-y-auto bg-[#f8fafc] dark:bg-zinc-950 min-h-screen transition-colors duration-200">
      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
        {stats.map((stat) => (
          <Cards 
            key={stat.id}
            name={stat.name}
            usage={stat.usage}
            icon={stat.icon}
            day={stat.day}
          />
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
        {/* Line Chart Placeholder */}
        <div className="bg-white dark:bg-zinc-900/55 dark:backdrop-blur-md p-6 rounded-xl border border-gray-100 dark:border-zinc-800/80 shadow-sm transition-colors duration-200">
          <div className="flex justify-between items-center mb-6">
            <div>
              <h3 className="font-bold text-sm text-gray-900 dark:text-zinc-100">API Calls Over Time</h3>
              <p className="text-xs text-gray-400 dark:text-zinc-400">Daily request volume for the past 7 days</p>
            </div>
            <button className="text-gray-400 dark:text-zinc-500 hover:text-black dark:hover:text-white transition-colors cursor-pointer">⋮</button>
          </div>
          <div className="h-48 w-full flex items-end gap-1">
            <svg className="w-full h-full" viewBox="0 0 400 100">
               <path d="M0,80 L50,75 L100,85 L150,70 L200,60 L250,65 L300,50 L350,40 L400,20" fill="none" stroke="currentColor" className="text-indigo-600 dark:text-zinc-200" strokeWidth="2" />
               <path d="M0,80 L50,75 L100,85 L150,70 L200,60 L250,65 L300,50 L350,40 L400,20 L400,100 L0,100 Z" fill="currentColor" className="text-indigo-600/5 dark:text-zinc-200/5" />
            </svg>
          </div>
          <div className="flex justify-between mt-2 text-[10px] text-gray-400 dark:text-zinc-400 font-medium">
            <span>Mon</span><span>Tue</span><span>Wed</span><span>Thu</span><span>Fri</span><span>Sat</span><span>Sun</span>
          </div>
        </div>

        {/* Bar Chart Placeholder */}
        <div className="bg-white dark:bg-zinc-900/55 dark:backdrop-blur-md p-6 rounded-xl border border-gray-100 dark:border-zinc-800/80 shadow-sm transition-colors duration-200">
          <div className="flex justify-between items-center mb-6">
            <div>
              <h3 className="font-bold text-sm text-gray-900 dark:text-zinc-100">Token Usage</h3>
              <p className="text-xs text-gray-400 dark:text-zinc-400">Millions of tokens processed per month</p>
            </div>
            <button className="text-gray-400 dark:text-zinc-500 hover:text-black dark:hover:text-white transition-colors cursor-pointer">⋮</button>
          </div>
          <div className="h-48 w-full flex items-end justify-between px-2">
            {[30, 45, 60, 40, 55, 70].map((h, i) => (
              <div key={i} className="flex flex-col items-center gap-2 flex-1">
                <div 
                  className={`w-8 rounded-sm transition-colors duration-200 ${i === 5 ? 'bg-indigo-600 dark:bg-zinc-200' : 'bg-gray-100 dark:bg-zinc-800/60'}`} 
                  style={{ height: `${h * 1.5}px` }}
                ></div>
              </div>
            ))}
          </div>
          <div className="flex justify-between mt-2 text-[10px] text-gray-400 dark:text-zinc-400 font-medium ml-4 mr-4">
            <span>Jan</span><span>Feb</span><span>Mar</span><span>Apr</span><span>May</span><span>Jun</span>
          </div>
        </div>
      </div>

      {/* Recent Activity Table */}
      <div className="bg-white dark:bg-zinc-900/40 dark:backdrop-blur-md rounded-xl border border-gray-100 dark:border-zinc-800/80 shadow-sm overflow-hidden transition-colors duration-200">
        <div className="p-4 border-b border-gray-50 dark:border-zinc-800/80 flex justify-between items-center">
          <h2 className="text-sm font-bold text-gray-900 dark:text-zinc-100">Recent Activity</h2>
          <button className="text-xs font-semibold px-3 py-1.5 border border-gray-200 dark:border-zinc-800 rounded-lg hover:bg-gray-50 dark:hover:bg-zinc-800 text-gray-700 dark:text-zinc-300 transition-colors cursor-pointer">View All Logs</button>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left">
            <thead>
              <tr className="text-[10px] font-bold text-gray-400 dark:text-zinc-500 uppercase tracking-wider bg-gray-50/50 dark:bg-zinc-950/40">
                <th className="px-6 py-3">Timestamp</th>
                <th className="px-6 py-3">Event / Query</th>
                <th className="px-6 py-3">Source</th>
                <th className="px-6 py-3">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-50 dark:divide-zinc-800/60">
              {[
                { time: 'Today, 14:32', event: 'Uploaded employee_handbook.pdf', source: 'Documents', status: 'Processed' },
                { time: 'Today, 14:15', event: 'Query: "What is the updated PTO policy for 2024?"', source: 'Chatbot Testing', status: 'Success' },
                { time: 'Today, 13:45', event: 'API Key "Production" generated', source: 'API Keys', status: 'Info' },
                { time: 'Today, 12:20', event: 'Query: "How to reset password based on IT docs?"', source: 'API Agent', status: 'Failed' },
                { time: 'Today, 10:05', event: 'Deleted old_guidelines_v1.pdf', source: 'Documents', status: 'Info' },
              ].map((item, i) => (
                <tr key={i} className="text-sm hover:bg-gray-50/50 dark:hover:bg-zinc-900/20 transition-colors">
                  <td className="px-6 py-4 text-gray-400 dark:text-zinc-500">{item.time}</td>
                  <td className="px-6 py-4 font-medium text-gray-700 dark:text-zinc-300">{item.event}</td>
                  <td className="px-6 py-4 text-gray-400 dark:text-zinc-500">{item.source}</td>
                  <td className="px-6 py-4">
                    <span className={`px-2 py-0.5 rounded-full text-[10px] font-bold uppercase transition-colors ${
                      item.status === 'Processed' ? 'bg-black text-white dark:bg-white dark:text-black shadow-sm' :
                      item.status === 'Success' ? 'bg-black text-white dark:bg-white dark:text-black shadow-sm' :
                      item.status === 'Failed' ? 'bg-white text-gray-400 border border-gray-200 dark:bg-zinc-800 dark:text-zinc-400 dark:border-zinc-700' :
                      'bg-gray-100 text-gray-500 dark:bg-zinc-800 dark:text-zinc-400'
                    }`}>
                      {item.status}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;