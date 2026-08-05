import React from "react";
import { Icon } from "@iconify/react";

const Card = ({ name, usage, icon, day }) => {
  return (
    <div className="flex flex-col gap-3 bg-white dark:bg-zinc-900 rounded-lg shadow-5xl border border-gray-100 dark:border-zinc-800 p-4 w-full transition-colors duration-200">
      <div className="flex justify-between text-gray-500 dark:text-zinc-400">
        <h1>{name}</h1>
        <Icon icon={icon} className="text-lg" />
      </div>
        <p className="text-3xl text-gray-900 dark:text-zinc-100 font-bold">{usage}</p>
        <h2 className="text-sm text-gray-500 dark:text-zinc-400">{day}</h2>
    </div>
  );
};

export default Card;
