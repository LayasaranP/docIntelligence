import React from 'react';
import Cards from '../UI/Cards';

const Dashboard = () => {
  const stats = [
    { id: 1, name: "Documents", usage: "1,200", icon: "mdi:file-document-multiple", day: "Today" },
    { id: 2, name: "API Calls", usage: "45.2k", icon: "mdi:api", day: "Today" },
    { id: 3, name: "Storage", usage: "1.2 GB", icon: "mdi:database", day: "Used" },
    { id: 4, name: "Latency", usage: "140ms", icon: "mdi:speedometer", day: "Average" },
  ];

  return (
    <div className="p-6">
      <div className="flex flex-wrap lg:justify-start gap-3">
        {stats.map((stat) => (
          <div key={stat.id} className="flex-1 min-w-62.5 max-w-350">
            <Cards 
              name={stat.name}
              usage={stat.usage}
              icon={stat.icon}
              day={stat.day}
            />
          </div>
        ))}
      </div>
    </div>
  );
};

export default Dashboard;