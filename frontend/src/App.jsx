import React from 'react'
import InterviewSession from './components/InterviewSession'

function App() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      <div className="container mx-auto px-4 py-8">
        <header className="text-center mb-8">
          <h1 className="text-5xl font-bold text-indigo-900 mb-3">
            Interview Prep Tool
          </h1>
          <p className="text-xl text-gray-700">
            Practice common interview questions with AI-powered feedback
          </p>
        </header>
        <InterviewSession />
      </div>
    </div>
  )
}

export default App
