'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { student } from '@/lib/api';

export default function StudentDashboard() {
  const router = useRouter();
  const [user, setUser] = useState<any>(null);
  const [profile, setProfile] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = localStorage.getItem('token');
    const userData = localStorage.getItem('user');

    if (!token || !userData) {
      router.push('/student/login');
      return;
    }

    const parsedUser = JSON.parse(userData);
    if (parsedUser.user_type !== 'student') {
      router.push('/');
      return;
    }

    setUser(parsedUser);
    fetchProfile();
  }, [router]);

  const fetchProfile = async () => {
    try {
      const response = await student.getProfile();
      setProfile(response.profile);
    } catch (error) {
      console.error('Failed to fetch profile:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleLogout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    router.push('/student/login');
  };

  if (loading) {
    return (
      <div className="min-h-screen gradient-bg flex items-center justify-center">
        <div className="flex flex-col items-center gap-4">
          <div className="w-12 h-12 border-3 border-white/30 border-t-white rounded-full animate-spin" />
          <span className="text-white/80 text-sm font-medium">Loading your dashboard...</span>
        </div>
      </div>
    );
  }

  const advisors = [
    {
      id: 'batch',
      name: 'Batch Advisor',
      description: 'Career counseling, internship guidance, and academic planning support',
      icon: (
        <svg className="w-7 h-7" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M21 13.255A23.931 23.931 0 0112 15c-3.183 0-6.22-.62-9-1.745M16 6V4a2 2 0 00-2-2h-4a2 2 0 00-2 2v2m4 6h.01M5 20h14a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
        </svg>
      ),
      gradient: 'from-blue-500 to-cyan-400',
      bgLight: 'bg-blue-50',
      textColor: 'text-blue-600',
      available: true,
    },
    {
      id: 'psychiatrist',
      name: 'Psychiatrist',
      description: 'Mental wellness support and confidential therapeutic guidance',
      icon: (
        <svg className="w-7 h-7" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z" />
        </svg>
      ),
      gradient: 'from-rose-500 to-pink-400',
      bgLight: 'bg-rose-50',
      textColor: 'text-rose-600',
      available: true,
    },
    {
      id: 'warning',
      name: 'Warning Advisor',
      description: 'Specialized academic support for performance improvement',
      icon: (
        <svg className="w-7 h-7" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
        </svg>
      ),
      gradient: 'from-amber-500 to-orange-400',
      bgLight: 'bg-amber-50',
      textColor: 'text-amber-600',
      available: user?.warning_count > 0,
    },
  ];

  return (
    <div className="min-h-screen bg-[#fafbfc]">
      {/* Navigation */}
      <nav className="gradient-bg fixed top-0 left-0 right-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center gap-3">
              <div className="w-8 h-8 bg-white/20 rounded-lg flex items-center justify-center">
                <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" />
                </svg>
              </div>
              <span className="text-white font-semibold text-lg">AI University</span>
            </div>
            <div className="flex items-center gap-4">
              <div className="hidden sm:flex items-center gap-2 text-white/80 text-sm">
                <div className="w-8 h-8 bg-white/20 rounded-full flex items-center justify-center text-white font-medium">
                  {user?.full_name?.charAt(0)?.toUpperCase()}
                </div>
                <span>{user?.full_name}</span>
              </div>
              <button 
                onClick={handleLogout} 
                className="px-4 py-2 bg-white/10 hover:bg-white/20 text-white text-sm font-medium rounded-lg transition-colors"
              >
                Sign Out
              </button>
            </div>
          </div>
        </div>
      </nav>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 pt-24">
        {/* Header */}
        <div className="mb-8">
          <div className="flex items-center gap-2 text-sm text-gray-500 mb-2">
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6" />
            </svg>
            <span>Student Dashboard</span>
          </div>
          <h1 className="text-2xl font-semibold text-gray-900 mb-1">Welcome back, {user?.full_name?.split(' ')[0]}</h1>
          <p className="text-gray-500">Access your AI advisors and manage your academic profile</p>
        </div>

        {/* AI Advisors Section */}
        <div className="mb-8">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold text-gray-900">AI Advisors</h2>
            <span className="text-sm text-gray-500">{advisors.filter(a => a.available).length} available</span>
          </div>
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-5">
            {advisors.map((advisor) => (
              <Link
                key={advisor.id}
                href={advisor.available ? `/student/advisor/${advisor.id}` : '#'}
                className={`group ${!advisor.available ? 'pointer-events-none' : ''}`}
              >
                <div className={`card-interactive relative ${!advisor.available ? 'opacity-50' : ''}`}>
                  {!advisor.available && (
                    <div className="absolute top-4 right-4">
                      <span className="badge badge-warning">Unavailable</span>
                    </div>
                  )}
                  <div className={`w-12 h-12 rounded-xl bg-gradient-to-br ${advisor.gradient} flex items-center justify-center text-white mb-4 shadow-lg shadow-${advisor.textColor}/20 group-hover:scale-110 transition-transform duration-300`}>
                    {advisor.icon}
                  </div>
                  <h3 className="text-lg font-semibold text-gray-900 mb-1">{advisor.name}</h3>
                  <p className="text-gray-500 text-sm mb-4 leading-relaxed">{advisor.description}</p>
                  <div className={`flex items-center gap-2 ${advisor.textColor} text-sm font-medium group-hover:gap-3 transition-all`}>
                    <span>{advisor.available ? 'Start Chat' : 'Not Available'}</span>
                    {advisor.available && (
                      <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 8l4 4m0 0l-4 4m4-4H3" />
                      </svg>
                    )}
                  </div>
                </div>
              </Link>
            ))}
          </div>
        </div>

        {/* Profile and Transcript Section */}
        <div className="grid md:grid-cols-2 gap-5">
          {/* Profile Card */}
          <div className="card">
            <div className="flex items-center justify-between mb-5">
              <h3 className="text-lg font-semibold text-gray-900">Profile Information</h3>
              <div className="w-10 h-10 bg-blue-50 rounded-xl flex items-center justify-center">
                <svg className="w-5 h-5 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
                </svg>
              </div>
            </div>
            <div className="space-y-4">
              <div className="flex items-center justify-between py-2 border-b border-gray-100">
                <span className="text-sm text-gray-500">Full Name</span>
                <span className="text-sm font-medium text-gray-900">{user?.full_name}</span>
              </div>
              <div className="flex items-center justify-between py-2 border-b border-gray-100">
                <span className="text-sm text-gray-500">Email</span>
                <span className="text-sm font-medium text-gray-900">{user?.email}</span>
              </div>
              <div className="flex items-center justify-between py-2 border-b border-gray-100">
                <span className="text-sm text-gray-500">Warning Status</span>
                <span className={`badge ${user?.warning_count > 0 ? 'badge-warning' : 'badge-success'}`}>
                  {user?.warning_count || 0} warnings
                </span>
              </div>
              {profile?.latest_transcript && (
                <>
                  <div className="flex items-center justify-between py-2 border-b border-gray-100">
                    <span className="text-sm text-gray-500">CGPA</span>
                    <span className="text-sm font-medium text-gray-900">{profile.latest_transcript.cgpa || 'N/A'}</span>
                  </div>
                  <div className="flex items-center justify-between py-2">
                    <span className="text-sm text-gray-500">Semester</span>
                    <span className="text-sm font-medium text-gray-900">{profile.latest_transcript.semester || 'N/A'}</span>
                  </div>
                </>
              )}
            </div>
          </div>

          {/* Transcript Upload Card */}
          <div className="card">
            <div className="flex items-center justify-between mb-5">
              <h3 className="text-lg font-semibold text-gray-900">Academic Records</h3>
              <div className="w-10 h-10 bg-emerald-50 rounded-xl flex items-center justify-center">
                <svg className="w-5 h-5 text-emerald-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                </svg>
              </div>
            </div>
            <p className="text-gray-500 text-sm mb-6 leading-relaxed">
              Upload your latest transcript to get personalized recommendations from AI advisors based on your academic performance.
            </p>
            <Link href="/student/transcript">
              <button className="btn-primary w-full">
                <svg className="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-8l-4-4m0 0L8 8m4-4v12" />
                </svg>
                Upload Transcript
              </button>
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
}
