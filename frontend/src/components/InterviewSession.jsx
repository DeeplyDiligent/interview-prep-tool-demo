import React, { useState, useRef, useEffect } from 'react'
import axios from 'axios'
import ReactMarkdown from 'react-markdown'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

const STAGES = {
  LOADING: 'loading',
  READY: 'ready',
  QUESTION: 'question',
  RECORDING: 'recording',
  PROCESSING: 'processing',
  CRITIQUE: 'critique',
  FINAL_SUMMARY: 'final_summary',
}

function InterviewSession() {
  const [stage, setStage] = useState(STAGES.LOADING)
  const [questions, setQuestions] = useState([])
  const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0)
  const [answers, setAnswers] = useState([])
  const [critiques, setCritiques] = useState([])
  const [finalSummary, setFinalSummary] = useState('')
  const [isRecording, setIsRecording] = useState(false)
  const [error, setError] = useState('')
  
  const mediaRecorderRef = useRef(null)
  const audioChunksRef = useRef([])

  // Load questions on mount
  useEffect(() => {
    loadQuestions()
  }, [])

  const loadQuestions = async () => {
    try {
      setStage(STAGES.LOADING)
      const response = await axios.get(`${API_URL}/api/questions`)
      setQuestions(response.data.questions)
      setStage(STAGES.READY)
    } catch (err) {
      setError('Failed to load questions. Please try again.')
      console.error(err)
    }
  }

  const startInterview = () => {
    setCurrentQuestionIndex(0)
    setAnswers([])
    setCritiques([])
    setFinalSummary('')
    setError('')
    setStage(STAGES.QUESTION)
  }

  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
      const mediaRecorder = new MediaRecorder(stream, {
        mimeType: 'audio/webm',
      })
      
      mediaRecorderRef.current = mediaRecorder
      audioChunksRef.current = []

      mediaRecorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          audioChunksRef.current.push(event.data)
        }
      }

      mediaRecorder.onstop = async () => {
        const audioBlob = new Blob(audioChunksRef.current, { type: 'audio/webm' })
        await processRecording(audioBlob)
        
        // Stop all tracks
        stream.getTracks().forEach(track => track.stop())
      }

      mediaRecorder.start()
      setIsRecording(true)
      setStage(STAGES.RECORDING)
    } catch (err) {
      setError('Failed to access microphone. Please allow microphone access.')
      console.error(err)
    }
  }

  const stopRecording = () => {
    if (mediaRecorderRef.current && isRecording) {
      mediaRecorderRef.current.stop()
      setIsRecording(false)
    }
  }

  const processRecording = async (audioBlob) => {
    try {
      setStage(STAGES.PROCESSING)

      // Transcribe audio
      const formData = new FormData()
      formData.append('audio', audioBlob, 'recording.webm')
      
      const transcribeResponse = await axios.post(
        `${API_URL}/api/transcribe`,
        formData,
        {
          headers: { 'Content-Type': 'multipart/form-data' },
        }
      )

      const transcript = transcribeResponse.data.transcript

      if (!transcript) {
        setError('No speech detected. Please try again.')
        setStage(STAGES.QUESTION)
        return
      }

      // Get critique
      const critiqueResponse = await axios.post(`${API_URL}/api/critique`, {
        question: questions[currentQuestionIndex],
        answer: transcript,
      })

      const critique = critiqueResponse.data.critique

      // Save answer and critique
      const newAnswers = [...answers, transcript]
      const newCritiques = [
        ...critiques,
        {
          question: questions[currentQuestionIndex],
          answer: transcript,
          critique: critique,
        },
      ]

      setAnswers(newAnswers)
      setCritiques(newCritiques)
      setStage(STAGES.CRITIQUE)

    } catch (err) {
      setError('Failed to process recording. Please try again.')
      console.error(err)
      setStage(STAGES.QUESTION)
    }
  }

  const nextQuestion = () => {
    if (currentQuestionIndex < questions.length - 1) {
      setCurrentQuestionIndex(currentQuestionIndex + 1)
      setStage(STAGES.QUESTION)
    } else {
      // All questions answered, generate final summary
      generateFinalSummary()
    }
  }

  const generateFinalSummary = async () => {
    try {
      setStage(STAGES.PROCESSING)
      
      const response = await axios.post(`${API_URL}/api/final-summary`, {
        critiques: critiques,
      })

      setFinalSummary(response.data.summary)
      setStage(STAGES.FINAL_SUMMARY)
    } catch (err) {
      setError('Failed to generate final summary.')
      console.error(err)
    }
  }

  const retry = () => {
    loadQuestions()
  }

  return (
    <div className="max-w-4xl mx-auto">
      {error && (
        <div className="mb-6 p-4 bg-red-100 border border-red-400 text-red-700 rounded-lg">
          {error}
        </div>
      )}

      {stage === STAGES.LOADING && (
        <div className="text-center py-12">
          <div className="inline-block animate-spin rounded-full h-16 w-16 border-4 border-indigo-600 border-t-transparent"></div>
          <p className="mt-4 text-xl text-gray-700">Loading questions...</p>
        </div>
      )}

      {stage === STAGES.READY && (
        <div className="bg-white rounded-2xl shadow-xl p-8 text-center">
          <div className="mb-6">
            <svg className="w-24 h-24 mx-auto text-indigo-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 11a7 7 0 01-7 7m0 0a7 7 0 01-7-7m7 7v4m0 0H8m4 0h4m-4-8a3 3 0 01-3-3V5a3 3 0 116 0v6a3 3 0 01-3 3z" />
            </svg>
          </div>
          <h2 className="text-3xl font-bold text-gray-900 mb-4">Ready to Start?</h2>
          <p className="text-lg text-gray-600 mb-8">
            You'll be asked 3 random interview questions. Record your answer for each question,
            and receive AI-powered feedback to improve your interview skills.
          </p>
          <button
            onClick={startInterview}
            className="px-8 py-4 bg-indigo-600 text-white text-lg font-semibold rounded-xl hover:bg-indigo-700 transition-colors shadow-lg"
          >
            Start Interview
          </button>
        </div>
      )}

      {stage === STAGES.QUESTION && (
        <div className="bg-white rounded-2xl shadow-xl p-8">
          <div className="mb-6">
            <span className="text-sm font-semibold text-indigo-600">
              Question {currentQuestionIndex + 1} of {questions.length}
            </span>
            <div className="mt-2 w-full bg-gray-200 rounded-full h-2">
              <div
                className="bg-indigo-600 h-2 rounded-full transition-all"
                style={{ width: `${((currentQuestionIndex + 1) / questions.length) * 100}%` }}
              ></div>
            </div>
          </div>
          
          <h3 className="text-2xl font-bold text-gray-900 mb-8">
            {questions[currentQuestionIndex]}
          </h3>

          <div className="text-center">
            <button
              onClick={startRecording}
              className="px-8 py-4 bg-red-600 text-white text-lg font-semibold rounded-xl hover:bg-red-700 transition-colors shadow-lg"
            >
              Start Recording
            </button>
            <p className="mt-4 text-sm text-gray-500">
              Click to start recording your answer
            </p>
          </div>
        </div>
      )}

      {stage === STAGES.RECORDING && (
        <div className="bg-white rounded-2xl shadow-xl p-8">
          <div className="mb-6">
            <span className="text-sm font-semibold text-indigo-600">
              Question {currentQuestionIndex + 1} of {questions.length}
            </span>
          </div>
          
          <h3 className="text-2xl font-bold text-gray-900 mb-8">
            {questions[currentQuestionIndex]}
          </h3>

          <div className="text-center">
            <div className="mb-6">
              <div className="inline-block relative">
                <div className="w-24 h-24 bg-red-600 rounded-full animate-pulse flex items-center justify-center">
                  <svg className="w-12 h-12 text-white" fill="currentColor" viewBox="0 0 24 24">
                    <path d="M12 14c1.66 0 3-1.34 3-3V5c0-1.66-1.34-3-3-3S9 3.34 9 5v6c0 1.66 1.34 3 3 3z"/>
                    <path d="M17 11c0 2.76-2.24 5-5 5s-5-2.24-5-5H5c0 3.53 2.61 6.43 6 6.92V21h2v-3.08c3.39-.49 6-3.39 6-6.92h-2z"/>
                  </svg>
                </div>
              </div>
            </div>
            
            <p className="text-xl font-semibold text-red-600 mb-8">Recording...</p>
            
            <button
              onClick={stopRecording}
              className="px-8 py-4 bg-gray-800 text-white text-lg font-semibold rounded-xl hover:bg-gray-900 transition-colors shadow-lg"
            >
              Stop Recording
            </button>
          </div>
        </div>
      )}

      {stage === STAGES.PROCESSING && (
        <div className="bg-white rounded-2xl shadow-xl p-8 text-center">
          <div className="inline-block animate-spin rounded-full h-16 w-16 border-4 border-indigo-600 border-t-transparent mb-6"></div>
          <p className="text-xl text-gray-700">Processing your answer...</p>
          <p className="text-sm text-gray-500 mt-2">This may take a moment</p>
        </div>
      )}

      {stage === STAGES.CRITIQUE && (
        <div className="bg-white rounded-2xl shadow-xl p-8">
          <div className="mb-6">
            <span className="text-sm font-semibold text-indigo-600">
              Question {currentQuestionIndex + 1} of {questions.length}
            </span>
          </div>

          <h3 className="text-xl font-bold text-gray-900 mb-3">Question:</h3>
          <p className="text-lg text-gray-700 mb-6">{questions[currentQuestionIndex]}</p>

          <h3 className="text-xl font-bold text-gray-900 mb-3">Your Answer:</h3>
          <p className="text-gray-700 mb-6 bg-gray-50 p-4 rounded-lg">
            {answers[currentQuestionIndex]}
          </p>

          <h3 className="text-xl font-bold text-gray-900 mb-3">Feedback:</h3>
          <article className="mb-8 bg-blue-50 p-6 rounded-lg prose prose-sm max-w-none prose-headings:font-semibold prose-a:text-blue-600 prose-code:text-pink-600 prose-code:bg-gray-100 prose-code:px-1 prose-code:py-0.5 prose-code:rounded prose-pre:bg-gray-900 prose-pre:text-gray-100 prose-strong:text-gray-900 prose-ul:my-2 prose-ol:my-2 prose-li:my-1">
            <ReactMarkdown>{critiques[currentQuestionIndex]?.critique}</ReactMarkdown>
          </article>

          <div className="text-center">
            <button
              onClick={nextQuestion}
              className="px-8 py-4 bg-indigo-600 text-white text-lg font-semibold rounded-xl hover:bg-indigo-700 transition-colors shadow-lg"
            >
              {currentQuestionIndex < questions.length - 1 ? 'Next Question' : 'View Final Summary'}
            </button>
          </div>
        </div>
      )}

      {stage === STAGES.FINAL_SUMMARY && (
        <div className="bg-white rounded-2xl shadow-xl p-8">
          <div className="text-center mb-8">
            <div className="inline-block p-4 bg-green-100 rounded-full mb-4">
              <svg className="w-16 h-16 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
            </div>
            <h2 className="text-3xl font-bold text-gray-900">Interview Complete!</h2>
          </div>

          <h3 className="text-2xl font-bold text-gray-900 mb-4">Final Summary</h3>
          <article className="mb-8 bg-gradient-to-br from-blue-50 to-indigo-50 p-6 rounded-lg prose prose-sm max-w-none prose-headings:font-semibold prose-a:text-blue-600 prose-code:text-pink-600 prose-code:bg-gray-100 prose-code:px-1 prose-code:py-0.5 prose-code:rounded prose-pre:bg-gray-900 prose-pre:text-gray-100 prose-strong:text-gray-900 prose-ul:my-2 prose-ol:my-2 prose-li:my-1">
            <ReactMarkdown>{finalSummary}</ReactMarkdown>
          </article>

          <div className="border-t pt-6">
            <h3 className="text-xl font-bold text-gray-900 mb-4">All Your Responses:</h3>
            {critiques.map((item, index) => (
              <div key={index} className="mb-6 pb-6 border-b last:border-b-0">
                <h4 className="font-semibold text-gray-900 mb-2">
                  Question {index + 1}: {item.question}
                </h4>
                <p className="text-sm text-gray-600 mb-2">
                  <strong>Your answer:</strong> {item.answer}
                </p>
              </div>
            ))}
          </div>

          <div className="text-center mt-8">
            <button
              onClick={retry}
              className="px-8 py-4 bg-indigo-600 text-white text-lg font-semibold rounded-xl hover:bg-indigo-700 transition-colors shadow-lg"
            >
              Start New Interview
            </button>
          </div>
        </div>
      )}
    </div>
  )
}

export default InterviewSession
