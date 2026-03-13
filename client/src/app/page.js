import React from 'react'
import Sidebar from './components/Sidebar'
import Navbar from './components/Navbar'
import Dashboard from './features/Dashboard'
import ApiKeys from './features/ApiKeys'

const page = () => {
  return (
    <div className='flex'>
      <Sidebar />
      <div className='flex-1 flex flex-col'>
        <Navbar />
        <ApiKeys />
      </div>
    </div>
  )
}

export default page
