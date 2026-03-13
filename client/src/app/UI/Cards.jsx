import React from "react";
import { Icon } from "@iconify/react";

const Card = ({ name, usage, icon, day }) => {
  return (
    <div className="flex flex-col gap-3 bg-white rounded-lg shadow-5xl p-4 w-full">
      <div className="flex justify-between text-gray-500">
        <h1>{name}</h1>
        <Icon icon={icon} />
      </div>
        <p className="text-3xl text-gray-900 font-bold">{usage}</p>
        <h2 className="text-sm text-gray-500">{day}</h2>
    </div>
  );
};

export default Card;
