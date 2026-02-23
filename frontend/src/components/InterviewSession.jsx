import React, { useState, useRef, useEffect } from 'react'
import ReactMarkdown from 'react-markdown'

const WS_URL = import.meta.env.VITE_WS_URL || (window.location.protocol === 'https:' ? 'wss://' : 'ws://') + window.location.host

const STATUS = {
  IDLE: 'idle',
  CONNECTING: 'connecting',
  READY: 'ready',
  USER_SPEAKING: 'user_speaking',
  ASSISTANT_SPEAKING: 'assistant_speaking',
  ERROR: 'error'
}

function InterviewSession() {
  const [status, setStatus] = useState(STATUS.IDLE)
  const [error, setError] = useState('')
  const [messages, setMessages] = useState([])
  const [isRecording, setIsRecording] = useState(false)
  const [currentUserTranscript, setCurrentUserTranscript] = useState('')
  const [currentAssistantTranscript, setCurrentAssistantTranscript] = useState('')
  const [analysisResult, setAnalysisResult] = useState('')
  const [isAnalysing, setIsAnalysing] = useState(false)
  const [showAnalysis, setShowAnalysis] = useState(false)
  
  const websocketRef = useRef(null)
  const streamRef = useRef(null)
  const audioContextRef = useRef(null)
  const processorRef = useRef(null)
  const audioPlaybackContextRef = useRef(null)
  const audioQueueRef = useRef([])
  const isPlayingRef = useRef(false)
  const isRecordingRef = useRef(false) // Use ref instead of state for audio callback
  
  const messagesEndRef = useRef(null)

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const addMessage = (role, content) => {
    setMessages(prev => [...prev, { role, content, timestamp: new Date() }])
  }

  const updateLastMessage = (role, content) => {
    setMessages(prev => {
      const newMessages = [...prev]
      // Find the last message with this role
      for (let i = newMessages.length - 1; i >= 0; i--) {
        if (newMessages[i].role === role) {
          newMessages[i].content = content
          return newMessages
        }
      }
      // If no message found, add new one
      return [...prev, { role, content, timestamp: new Date() }]
    })
  }

  const startInterview = async () => {
    try {
      setStatus(STATUS.CONNECTING)
      setError('')
      setMessages([])
      
      // Add welcome message
      addMessage('system', 'Connecting to interview session...')
      
      // Get microphone access
      const stream = await navigator.mediaDevices.getUserMedia({ 
        audio: {
          echoCancellation: true,
          noiseSuppression: true,
          autoGainControl: true
        } 
      })
      streamRef.current = stream
      
      // Create WebSocket connection to VoiceLive endpoint
      const ws = new WebSocket(`${WS_URL}/api/voicelive`)
      websocketRef.current = ws
      
      ws.onopen = () => {
        console.log('VoiceLive WebSocket connected')
      }
      
      ws.onmessage = (event) => {
        handleWebSocketMessage(event)
      }
      
      ws.onerror = (error) => {
        console.error('WebSocket error:', error)
        setError('Connection error. Please try again.')
        setStatus(STATUS.ERROR)
      }
      
      ws.onclose = () => {
        console.log('WebSocket closed')
        stopInterview()
      }
      
      // Wait for WebSocket to be ready
      await new Promise((resolve) => {
        if (ws.readyState === WebSocket.OPEN) {
          resolve()
        } else {
          ws.onopen = () => resolve()
        }
      })
      
      // Set up Web Audio API for audio capture (24kHz PCM16)
      const audioContext = new (window.AudioContext || window.webkitAudioContext)({
        sampleRate: 48000 // Browser default, we'll resample
      })
      audioContextRef.current = audioContext
      
      const source = audioContext.createMediaStreamSource(stream)
      
      // Create script processor for audio data
      const processor = audioContext.createScriptProcessor(4096, 1, 1)
      processorRef.current = processor
      
      let audioChunksSent = 0
      processor.onaudioprocess = (e) => {
        if (ws.readyState === WebSocket.OPEN && isRecordingRef.current) {
          audioChunksSent++
          if (audioChunksSent === 1) {
            console.log('[Audio] Starting to send audio chunks')
          }
          if (audioChunksSent % 100 === 0) {
            console.log(`[Audio] Sent ${audioChunksSent} audio chunks`)
          }
          const inputData = e.inputBuffer.getChannelData(0) // Float32Array
          
          // Resample from 48kHz to 24kHz and convert to 16-bit PCM
          const targetSampleRate = 24000
          const sourceSampleRate = audioContext.sampleRate
          const sampleRateRatio = sourceSampleRate / targetSampleRate
          const newLength = Math.round(inputData.length / sampleRateRatio)
          const resampledData = new Float32Array(newLength)
          
          // Simple linear interpolation resampling
          for (let i = 0; i < newLength; i++) {
            const srcIndex = i * sampleRateRatio
            const srcIndexInt = Math.floor(srcIndex)
            const weight = srcIndex - srcIndexInt
            
            if (srcIndexInt + 1 < inputData.length) {
              resampledData[i] = inputData[srcIndexInt] * (1 - weight) + inputData[srcIndexInt + 1] * weight
            } else {
              resampledData[i] = inputData[srcIndexInt]
            }
          }
          
          // Convert Float32 to Int16 (PCM 16-bit)
          const pcm16 = new Int16Array(resampledData.length)
          for (let i = 0; i < resampledData.length; i++) {
            const s = Math.max(-1, Math.min(1, resampledData[i]))
            pcm16[i] = s < 0 ? s * 0x8000 : s * 0x7FFF
          }
          
          // Send as binary data
          ws.send(pcm16.buffer)
        }
      }
      
      source.connect(processor)
      processor.connect(audioContext.destination)
      
      // Set up audio playback context (24kHz PCM16)
      const playbackContext = new (window.AudioContext || window.webkitAudioContext)({
        sampleRate: 24000
      })
      audioPlaybackContextRef.current = playbackContext
      
      console.log('[Audio] Audio system initialized, waiting for ready signal before recording')
      // Note: isRecording will be set to true when we receive the 'ready' message
      
    } catch (err) {
      setError('Failed to start interview. Please allow microphone access.')
      console.error(err)
      setStatus(STATUS.ERROR)
    }
  }

  const handleWebSocketMessage = async (event) => {
    if (typeof event.data === 'string') {
      // JSON message
      const data = JSON.parse(event.data)
      console.log('[WebSocket] Received message:', data.type)
      
      if (data.type === 'ready') {
        console.log('[WebSocket] VoiceLive session ready - starting audio recording')
        setStatus(STATUS.READY)
        setIsRecording(true)
        isRecordingRef.current = true
        addMessage('system', 'Interview session started! The interviewer will greet you shortly.')
        
      } else if (data.type === 'session_ready') {
        console.log('Session ID:', data.session_id)
        
      } else if (data.type === 'user_speech_started') {
        console.log('[WebSocket] User started speaking')
        setStatus(STATUS.USER_SPEAKING)
        // Stop any ongoing playback
        stopAudioPlayback()
        
      } else if (data.type === 'user_speech_stopped') {
        console.log('User stopped speaking')
        setStatus(STATUS.READY)
        
      } else if (data.type === 'assistant_response_started') {
        console.log('Assistant response started')
        setStatus(STATUS.ASSISTANT_SPEAKING)
        
      } else if (data.type === 'assistant_response_complete') {
        console.log('Assistant finished speaking')
        setStatus(STATUS.READY)
        
      } else if (data.type === 'response_done') {
        console.log('Response complete')
        
      } else if (data.type === 'user_transcript') {
        console.log('[WebSocket] User transcript:', data.transcript)
        addMessage('user', data.transcript)
        setCurrentUserTranscript('')
        
      } else if (data.type === 'assistant_transcript_delta') {
        // Accumulate assistant transcript as it comes in
        setCurrentAssistantTranscript(prev => prev + data.delta)
        
      } else if (data.type === 'assistant_transcript_done') {
        console.log('[WebSocket] Assistant transcript done:', data.transcript)
        addMessage('assistant', data.transcript)
        setCurrentAssistantTranscript('')
        
      } else if (data.type === 'error') {
        console.error('[WebSocket] VoiceLive error:', data.message)
        // Only show error to user if it's not a normal cancellation
        if (!data.message.includes('Cancellation failed') && !data.message.includes('no active response')) {
          setError(`Error: ${data.message}`)
          setStatus(STATUS.ERROR)
        } else {
          console.log('[WebSocket] Ignoring benign cancellation error')
        }
      }
      
    } else {
      // Binary audio data from assistant
      const audioData = await event.data.arrayBuffer()
      queueAudioForPlayback(audioData)
    }
  }

  const queueAudioForPlayback = (audioData) => {
    audioQueueRef.current.push(audioData)
    
    // Start playback if not already playing
    if (!isPlayingRef.current) {
      playNextAudio()
    }
  }

  const playNextAudio = async () => {
    if (audioQueueRef.current.length === 0) {
      isPlayingRef.current = false
      return
    }
    
    isPlayingRef.current = true
    const audioData = audioQueueRef.current.shift()
    
    const playbackContext = audioPlaybackContextRef.current
    if (!playbackContext) return
    
    try {
      // Convert Int16Array to Float32Array for Web Audio API
      const int16Array = new Int16Array(audioData)
      const float32Array = new Float32Array(int16Array.length)
      
      for (let i = 0; i < int16Array.length; i++) {
        float32Array[i] = int16Array[i] / (int16Array[i] < 0 ? 32768 : 32767)
      }
      
      // Create audio buffer
      const audioBuffer = playbackContext.createBuffer(1, float32Array.length, 24000)
      audioBuffer.getChannelData(0).set(float32Array)
      
      // Create source and play
      const source = playbackContext.createBufferSource()
      source.buffer = audioBuffer
      source.connect(playbackContext.destination)
      
      source.onended = () => {
        playNextAudio()
      }
      
      source.start()
      
    } catch (error) {
      console.error('Error playing audio:', error)
      isPlayingRef.current = false
    }
  }

  const stopAudioPlayback = () => {
    audioQueueRef.current = []
    isPlayingRef.current = false
  }

  const stopInterview = () => {
    // Send stop signal
    if (websocketRef.current && websocketRef.current.readyState === WebSocket.OPEN) {
      websocketRef.current.send('stop')
      websocketRef.current.close()
    }
    
    // Clean up audio processing
    if (processorRef.current) {
      processorRef.current.disconnect()
      processorRef.current = null
    }
    
    if (audioContextRef.current) {
      audioContextRef.current.close()
      audioContextRef.current = null
    }
    
    if (audioPlaybackContextRef.current) {
      audioPlaybackContextRef.current.close()
      audioPlaybackContextRef.current = null
    }
    
    // Stop all tracks
    if (streamRef.current) {
      streamRef.current.getTracks().forEach(track => track.stop())
      streamRef.current = null
    }
    
    setIsRecording(false)
    isRecordingRef.current = false
    setStatus(STATUS.IDLE)
    stopAudioPlayback()
  }

  const analyseConversation = async () => {
    if (messages.length === 0) {
      setError('No conversation to analyze')
      return
    }

    setIsAnalysing(true)
    setError('')

    try {
      // Filter messages to send only user and assistant messages
      const conversationMessages = messages
        .filter(msg => msg.role !== 'system')
        .map(msg => ({
          role: msg.role,
          content: msg.content
        }))

      const response = await fetch(`${WS_URL.replace('ws://', 'http://').replace('wss://', 'https://')}/api/analyse-conversation`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ messages: conversationMessages })
      })

      if (!response.ok) {
        throw new Error('Failed to analyze conversation')
      }

      const data = await response.json()
      setAnalysisResult(data.analysis)
      setShowAnalysis(true)

    } catch (err) {
      console.error('Error analyzing conversation:', err)
      setError('Failed to analyze conversation. Please try again.')
    } finally {
      setIsAnalysing(false)
    }
  }

  const getStatusText = () => {
    switch (status) {
      case STATUS.IDLE:
        return 'Ready to start'
      case STATUS.CONNECTING:
        return 'Connecting...'
      case STATUS.READY:
        return 'Listening...'
      case STATUS.USER_SPEAKING:
        return 'You are speaking...'
      case STATUS.ASSISTANT_SPEAKING:
        return 'Interviewer is speaking...'
      case STATUS.ERROR:
        return 'Error'
      default:
        return ''
    }
  }

  const getStatusColor = () => {
    switch (status) {
      case STATUS.USER_SPEAKING:
        return 'bg-blue-500'
      case STATUS.ASSISTANT_SPEAKING:
        return 'bg-green-500'
      case STATUS.READY:
        return 'bg-yellow-500'
      case STATUS.ERROR:
        return 'bg-red-500'
      default:
        return 'bg-gray-500'
    }
  }

  return (
    <div className="flex flex-col h-screen bg-gray-900">
      {/* Header */}
      <div className="bg-gray-800 border-b border-gray-700 px-6 py-4">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-white mb-1">
              AI Interview Coach
            </h1>
            <p className="text-sm text-gray-400">
              Real-time conversational interview practice
            </p>
          </div>
          
          {/* Status indicator */}
          <div className="flex items-center space-x-3">
            <div className="flex items-center space-x-2">
              <div className={`w-3 h-3 rounded-full ${getStatusColor()} ${status === STATUS.USER_SPEAKING || status === STATUS.ASSISTANT_SPEAKING ? 'animate-pulse' : ''}`}></div>
              <span className="text-sm text-gray-300">{getStatusText()}</span>
            </div>
          </div>
        </div>
      </div>

      {/* Chat Area */}
      <div className="flex-1 overflow-y-auto px-6 py-6 space-y-4">
        {messages.length === 0 && status === STATUS.IDLE && (
          <div className="flex items-center justify-center h-full">
            <div className="text-center max-w-md">
              <div className="text-6xl mb-6">🎤</div>
              <h2 className="text-2xl font-semibold text-white mb-3">
                Welcome to Your Interview Practice Session
              </h2>
              <p className="text-gray-400 mb-6">
                This AI interviewer will have a natural conversation with you, asking follow-up questions based on your answers. Just like a real interview!
              </p>
              <button
                onClick={startInterview}
                className="bg-indigo-600 hover:bg-indigo-700 text-white font-semibold py-3 px-8 rounded-lg transition-colors duration-200"
              >
                Start Interview
              </button>
            </div>
          </div>
        )}

        {messages.map((message, index) => (
          <div
            key={index}
            className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}
          >
            <div
              className={`max-w-[70%] rounded-lg px-4 py-3 ${
                message.role === 'system'
                  ? 'bg-gray-800 text-gray-300 text-sm italic'
                  : message.role === 'user'
                  ? 'bg-indigo-600 text-white'
                  : 'bg-gray-700 text-gray-100'
              }`}
            >
              {message.role !== 'system' && (
                <div className="text-xs font-semibold mb-1 opacity-70">
                  {message.role === 'user' ? 'You' : 'Interviewer'}
                </div>
              )}
              <div>{message.content}</div>
            </div>
          </div>
        ))}
        
        {/* Show current assistant transcript being built */}
        {currentAssistantTranscript && (
          <div className="flex justify-start">
            <div className="max-w-[70%] rounded-lg px-4 py-3 bg-gray-700 text-gray-100 opacity-70">
              <div className="text-xs font-semibold mb-1 opacity-70">
                Interviewer
              </div>
              <div>{currentAssistantTranscript}</div>
            </div>
          </div>
        )}
        
        <div ref={messagesEndRef} />
      </div>

      {/* Error Display */}
      {error && (
        <div className="mx-6 mb-4 bg-red-900/50 border border-red-700 text-red-200 px-4 py-3 rounded-lg">
          <p className="font-semibold">Error</p>
          <p className="text-sm">{error}</p>
        </div>
      )}

      {/* Analysis Modal */}
      {showAnalysis && (
        <div className="fixed inset-0 bg-black bg-opacity-75 flex items-center justify-center z-50 p-4">
          <div className="bg-gray-800 rounded-lg max-w-4xl w-full max-h-[90vh] overflow-hidden flex flex-col">
            <div className="bg-gray-900 px-6 py-4 border-b border-gray-700 flex items-center justify-between">
              <h2 className="text-2xl font-bold text-white">Interview Analysis</h2>
              <button
                onClick={() => setShowAnalysis(false)}
                className="text-gray-400 hover:text-white text-2xl"
              >
                ×
              </button>
            </div>
            <div className="px-6 py-6 overflow-y-auto flex-1">
              <div className="prose prose-invert prose-lg max-w-none">
                <ReactMarkdown>{analysisResult}</ReactMarkdown>
              </div>
            </div>
            <div className="bg-gray-900 px-6 py-4 border-t border-gray-700 flex justify-end">
              <button
                onClick={() => setShowAnalysis(false)}
                className="bg-indigo-600 hover:bg-indigo-700 text-white font-semibold py-2 px-6 rounded-lg transition-colors duration-200"
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Control Bar */}
      <div className="bg-gray-800 border-t border-gray-700 px-6 py-4">
        <div className="flex items-center justify-center space-x-4">
          {status === STATUS.IDLE ? (
            <>
              <button
                onClick={startInterview}
                className="bg-indigo-600 hover:bg-indigo-700 text-white font-semibold py-3 px-8 rounded-lg transition-colors duration-200"
              >
                Start Interview
              </button>
              
              {messages.length > 0 && (
                <button
                  onClick={analyseConversation}
                  disabled={isAnalysing}
                  className="bg-green-600 hover:bg-green-700 disabled:bg-gray-600 disabled:cursor-not-allowed text-white font-semibold py-3 px-8 rounded-lg transition-colors duration-200"
                >
                  {isAnalysing ? 'Analysing...' : 'Analyse Interview'}
                </button>
              )}
            </>
          ) : (
            <>
              <div className="text-gray-400 text-sm">
                {status === STATUS.USER_SPEAKING && '🎤 Speaking...'}
                {status === STATUS.ASSISTANT_SPEAKING && '🔊 Listening to interviewer...'}
                {status === STATUS.READY && '💬 Ready for your response'}
                {status === STATUS.CONNECTING && '⏳ Connecting...'}
              </div>
              
              <button
                onClick={stopInterview}
                className="bg-red-600 hover:bg-red-700 text-white font-semibold py-3 px-8 rounded-lg transition-colors duration-200"
              >
                End Interview
              </button>
            </>
          )}
        </div>
        
        <div className="mt-3 text-center text-xs text-gray-500">
          {status !== STATUS.IDLE && 'Speak naturally - the AI will respond with contextual follow-up questions'}
        </div>
      </div>
    </div>
  )
}

export default InterviewSession
