'use client';

import { useEffect, useState, useRef } from 'react';
import { useRouter, useParams } from 'next/navigation';
import { chat } from '@/lib/api';

export default function AdvisorChat() {
  const router = useRouter();
  const params = useParams();
  const advisorType = params.advisorType as string;
  
  const [messages, setMessages] = useState<any[]>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [classification, setClassification] = useState<any>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  const advisorInfo = {
    batch: {
      name: 'Batch Advisor',
      description: 'Career counseling and university information',
      gradient: 'from-blue-500 to-cyan-400',
      iconBg: 'bg-blue-500',
    },
    psychiatrist: {
      name: 'Psychiatrist',
      description: 'Mental health support and guidance',
      gradient: 'from-rose-500 to-pink-400',
      iconBg: 'bg-rose-500',
    },
    warning: {
      name: 'Warning Advisor',
      description: 'Academic guidance for students on warning',
      gradient: 'from-amber-500 to-orange-400',
      iconBg: 'bg-amber-500',
    },
  };

  const currentAdvisor = advisorInfo[advisorType as keyof typeof advisorInfo];

  useEffect(() => {
    const token = localStorage.getItem('token');
    if (!token) {
      router.push('/student/login');
      return;
    }
    fetchHistory();
  }, [advisorType, router]);

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const fetchHistory = async () => {
    try {
      const response = await chat.getHistory(advisorType);
      setMessages(response.history);
    } catch (error) {
      console.error('Failed to fetch history:', error);
    }
  };

  const handleSend = async () => {
    if (!input.trim() || loading) return;

    const userMessage = input;
    setInput('');
    if (textareaRef.current) {
      textareaRef.current.style.height = '52px';
    }
    setMessages([...messages, { role: 'user', message: userMessage }]);
    setLoading(true);

    try {
      if (advisorType === 'psychiatrist') {
        const classifyResponse = await chat.classifyMessage(userMessage);
        setClassification(classifyResponse.classification);
      }

      const response = await chat.sendMessage(userMessage, advisorType);
      setMessages((prev) => [...prev, { role: 'assistant', message: response.response }]);
    } catch (error: any) {
      console.error('Failed to send message:', error);
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', message: 'Sorry, I encountered an error. Please try again.' },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const handleTextareaChange = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    setInput(e.target.value);
    // Auto-resize textarea
    e.target.style.height = '52px';
    e.target.style.height = Math.min(e.target.scrollHeight, 150) + 'px';
  };

  return (
    <div className="h-screen flex flex-col bg-[#fafbfc] overflow-hidden">
      {/* Header */}
      <header className="gradient-bg flex-shrink-0">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center h-16 gap-4">
            <button
              onClick={() => router.push('/student/dashboard')}
              className="w-10 h-10 flex items-center justify-center rounded-xl bg-white/10 hover:bg-white/20 text-white transition-colors"
            >
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
              </svg>
            </button>
            <div className="flex items-center gap-3">
              <div className={`w-10 h-10 ${currentAdvisor?.iconBg} rounded-xl flex items-center justify-center`}>
                <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
                </svg>
              </div>
              <div>
                <h1 className="text-white font-semibold">{currentAdvisor?.name}</h1>
                <p className="text-white/70 text-sm">{currentAdvisor?.description}</p>
              </div>
            </div>
            <div className="ml-auto flex items-center gap-2">
              <div className="w-2 h-2 bg-emerald-400 rounded-full animate-pulse" />
              <span className="text-white/70 text-sm hidden sm:inline">Online</span>
            </div>
          </div>
        </div>
      </header>

      {/* Main Chat Area */}
      <div className="flex-1 flex overflow-hidden">
        {/* Messages Section */}
        <div className={`flex-1 flex flex-col min-w-0 ${advisorType === 'psychiatrist' ? 'lg:border-r lg:border-gray-200' : ''}`}>
          {/* Messages Container */}
          <div className="flex-1 overflow-y-auto">
            <div className="max-w-3xl mx-auto px-4 py-6">
              {messages.length === 0 && (
                <div className="text-center py-16">
                  <div className={`w-16 h-16 mx-auto mb-4 rounded-2xl bg-gradient-to-br ${currentAdvisor?.gradient} flex items-center justify-center shadow-lg`}>
                    <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
                    </svg>
                  </div>
                  <h3 className="text-lg font-semibold text-gray-900 mb-2">Start a conversation</h3>
                  <p className="text-gray-500 text-sm max-w-sm mx-auto">
                    Ask me anything and I will be happy to assist you with your questions.
                  </p>
                </div>
              )}
              
              <div className="space-y-4">
                {messages.map((msg, index) => (
                  <div 
                    key={index} 
                    className={`chat-message ${msg.role === 'user' ? 'chat-message-user' : 'chat-message-assistant'}`}
                  >
                    <div className={`chat-bubble ${msg.role === 'user' ? 'chat-bubble-user' : 'chat-bubble-assistant'}`}>
                      <div className="whitespace-pre-wrap">{msg.message}</div>
                    </div>
                  </div>
                ))}
                
                {loading && (
                  <div className="chat-message chat-message-assistant">
                    <div className="chat-bubble chat-bubble-assistant">
                      <div className="loading-dots">
                        <div className="loading-dot"></div>
                        <div className="loading-dot"></div>
                        <div className="loading-dot"></div>
                      </div>
                    </div>
                  </div>
                )}
              </div>
              <div ref={messagesEndRef} />
            </div>
          </div>

          {/* Input Area */}
          <div className="chat-input-container flex-shrink-0">
            <div className="max-w-3xl mx-auto">
              <div className="flex items-end gap-3">
                <textarea
                  ref={textareaRef}
                  value={input}
                  onChange={handleTextareaChange}
                  onKeyPress={handleKeyPress}
                  placeholder="Type your message..."
                  className="chat-textarea flex-1"
                  rows={1}
                />
                <button
                  onClick={handleSend}
                  disabled={loading || !input.trim()}
                  className="chat-send-btn"
                >
                  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8" />
                  </svg>
                </button>
              </div>
              <p className="text-xs text-gray-400 mt-2 text-center">Press Enter to send, Shift+Enter for new line</p>
            </div>
          </div>
        </div>

        {/* Psychiatrist Sidebar */}
        {advisorType === 'psychiatrist' && (
          <div className="hidden lg:flex lg:flex-col w-80 bg-white flex-shrink-0 overflow-hidden">
            <div className="p-6 border-b border-gray-100">
              <h3 className="text-lg font-semibold text-gray-900">Mental Health Assessment</h3>
              <p className="text-sm text-gray-500 mt-1">Real-time analysis of your messages</p>
            </div>
            
            <div className="flex-1 overflow-y-auto p-6">
              {classification ? (
                <div className="space-y-5">
                  {/* Classification Card */}
                  <div className="stats-card">
                    <div className="text-sm text-gray-500 mb-2">Current Classification</div>
                    <div className={`text-2xl font-bold ${
                      classification.classification === 'severe' ? 'text-red-600' :
                      classification.classification === 'moderate' ? 'text-amber-600' :
                      classification.classification === 'mild' ? 'text-yellow-600' :
                      'text-emerald-600'
                    }`}>
                      {classification.classification.charAt(0).toUpperCase() + classification.classification.slice(1)}
                    </div>
                    <div className="text-sm text-gray-500 mt-1">
                      Confidence: {(classification.confidence * 100).toFixed(0)}%
                    </div>
                  </div>

                  {/* Detailed Scores */}
                  <div className="card">
                    <div className="text-sm font-medium text-gray-900 mb-4">Detailed Scores</div>
                    <div className="space-y-4">
                      {Object.entries(classification.all_scores).map(([level, score]: [string, any]) => (
                        <div key={level}>
                          <div className="flex justify-between text-sm mb-2">
                            <span className="text-gray-600 capitalize">{level}</span>
                            <span className="font-medium text-gray-900">{(score * 100).toFixed(0)}%</span>
                          </div>
                          <div className="progress-bar">
                            <div
                              className="progress-fill"
                              style={{ width: `${score * 100}%` }}
                            />
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>

                  {/* Info Notice */}
                  <div className="bg-blue-50 rounded-xl p-4">
                    <div className="flex gap-3">
                      <svg className="w-5 h-5 text-blue-600 flex-shrink-0 mt-0.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                      </svg>
                      <p className="text-sm text-blue-800">
                        This assessment is based on your latest message. Continue the conversation for ongoing support.
                      </p>
                    </div>
                  </div>
                </div>
              ) : (
                <div className="text-center py-12">
                  <div className="w-16 h-16 mx-auto mb-4 bg-gray-100 rounded-2xl flex items-center justify-center">
                    <svg className="w-8 h-8 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                    </svg>
                  </div>
                  <p className="text-gray-500 text-sm">Send a message to receive a mental health assessment</p>
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
