'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { admin } from '@/lib/api';

export default function AdminDashboard() {
  const router = useRouter();
  const [user, setUser] = useState<any>(null);
  const [documents, setDocuments] = useState<any[]>([]);
  const [analytics, setAnalytics] = useState<any>(null);
  const [uploadFile, setUploadFile] = useState<File | null>(null);
  const [documentType, setDocumentType] = useState('handbook');
  const [loading, setLoading] = useState(false);
  const [indexing, setIndexing] = useState(false);
  const [activeTab, setActiveTab] = useState('documents');

  useEffect(() => {
    const token = localStorage.getItem('token');
    const userData = localStorage.getItem('user');

    if (!token || !userData) {
      router.push('/admin/login');
      return;
    }

    const parsedUser = JSON.parse(userData);
    if (parsedUser.user_type !== 'admin') {
      router.push('/');
      return;
    }

    setUser(parsedUser);
    fetchDocuments();
    fetchAnalytics();
  }, [router]);

  const fetchDocuments = async () => {
    try {
      const response = await admin.getDocuments();
      setDocuments(response.documents);
    } catch (error) {
      console.error('Failed to fetch documents:', error);
    }
  };

  const fetchAnalytics = async () => {
    try {
      const response = await admin.getAnalytics();
      setAnalytics(response);
    } catch (error) {
      console.error('Failed to fetch analytics:', error);
    }
  };

  const handleUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!uploadFile) return;

    setLoading(true);
    try {
      await admin.uploadDocument(uploadFile, documentType);
      setUploadFile(null);
      fetchDocuments();
      
      setIndexing(true);
      try {
        await admin.indexDocuments();
        alert('Document uploaded and indexed for AI successfully!');
      } catch (indexError) {
        alert('Document uploaded but indexing failed. Click "Index Documents" manually.');
      } finally {
        setIndexing(false);
      }
    } catch (error: any) {
      alert('Upload failed: ' + error.message);
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (docId: number) => {
    if (!confirm('Are you sure you want to delete this document?')) return;

    try {
      await admin.deleteDocument(docId);
      fetchDocuments();
      
      setIndexing(true);
      try {
        await admin.indexDocuments();
        alert('Document deleted and AI index updated!');
      } catch (indexError) {
        alert('Document deleted but re-indexing failed.');
      } finally {
        setIndexing(false);
      }
    } catch (error: any) {
      alert('Delete failed: ' + error.message);
    }
  };

  const handleIndexDocuments = async () => {
    setIndexing(true);
    try {
      const response = await admin.indexDocuments();
      if (response.success) {
        alert('Documents indexed successfully! AI will now use vector search for better responses.');
      } else {
        alert(response.message || 'Indexing failed');
      }
    } catch (error: any) {
      alert('Indexing failed: ' + error.message);
    } finally {
      setIndexing(false);
    }
  };

  const handleLogout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    router.push('/admin/login');
  };

  return (
    <div className="min-h-screen bg-[#fafbfc]">
      {/* Navigation */}
      <nav className="gradient-bg fixed top-0 left-0 right-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center gap-3">
              <div className="w-8 h-8 bg-white/20 rounded-lg flex items-center justify-center">
                <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z" />
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                </svg>
              </div>
              <span className="text-white font-semibold text-lg">Admin Portal</span>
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
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z" />
            </svg>
            <span>Administration</span>
          </div>
          <h1 className="text-2xl font-semibold text-gray-900 mb-1">Admin Dashboard</h1>
          <p className="text-gray-500">Manage documents and view student analytics</p>
        </div>

        {/* Tab Navigation */}
        <div className="mb-6">
          <div className="tab-nav inline-flex">
            <button
              onClick={() => setActiveTab('documents')}
              className={`tab-item ${activeTab === 'documents' ? 'tab-item-active' : ''}`}
            >
              <svg className="w-4 h-4 mr-2 inline-block" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
              </svg>
              Documents
            </button>
            <button
              onClick={() => setActiveTab('analytics')}
              className={`tab-item ${activeTab === 'analytics' ? 'tab-item-active' : ''}`}
            >
              <svg className="w-4 h-4 mr-2 inline-block" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
              </svg>
              Analytics
            </button>
          </div>
        </div>

        {activeTab === 'documents' && (
          <div className="space-y-6">
            {/* Upload Section */}
            <div className="card">
              <div className="flex items-center justify-between mb-5">
                <div>
                  <h3 className="text-lg font-semibold text-gray-900">Upload Document</h3>
                  <p className="text-sm text-gray-500 mt-1">Add new documents for AI knowledge base</p>
                </div>
                <div className="w-10 h-10 bg-blue-50 rounded-xl flex items-center justify-center">
                  <svg className="w-5 h-5 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-8l-4-4m0 0L8 8m4-4v12" />
                  </svg>
                </div>
              </div>
              <form onSubmit={handleUpload} className="space-y-4">
                <div className="grid md:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-gray-700 text-sm font-medium mb-2">Document Type</label>
                    <select
                      value={documentType}
                      onChange={(e) => setDocumentType(e.target.value)}
                      className="input-field"
                    >
                      <option value="handbook">Student Handbook</option>
                      <option value="prospectus">Prospectus</option>
                      <option value="rules">Rules & Regulations</option>
                    </select>
                  </div>

                  <div>
                    <label className="block text-gray-700 text-sm font-medium mb-2">Select File</label>
                    <input
                      type="file"
                      onChange={(e) => setUploadFile(e.target.files?.[0] || null)}
                      className="input-field file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:text-sm file:font-medium file:bg-blue-50 file:text-blue-600 hover:file:bg-blue-100"
                      accept=".pdf,.doc,.docx"
                    />
                  </div>
                </div>

                <button type="submit" disabled={!uploadFile || loading} className="btn-primary">
                  {loading ? (
                    <div className="flex items-center gap-2">
                      <div className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                      <span>Uploading...</span>
                    </div>
                  ) : (
                    <>
                      <svg className="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-8l-4-4m0 0L8 8m4-4v12" />
                      </svg>
                      Upload Document
                    </>
                  )}
                </button>
              </form>
            </div>

            {/* Documents List */}
            <div className="card">
              <div className="flex items-center justify-between mb-5">
                <div>
                  <h3 className="text-lg font-semibold text-gray-900">Uploaded Documents</h3>
                  <p className="text-sm text-gray-500 mt-1">{documents.length} documents in knowledge base</p>
                </div>
                <button
                  onClick={handleIndexDocuments}
                  disabled={indexing || documents.length === 0}
                  className="btn-secondary text-sm"
                  title="Index documents for vector RAG search"
                >
                  {indexing ? (
                    <div className="flex items-center gap-2">
                      <div className="w-4 h-4 border-2 border-blue-300 border-t-blue-600 rounded-full animate-spin" />
                      <span>Indexing...</span>
                    </div>
                  ) : (
                    <>
                      <svg className="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
                      </svg>
                      Index for AI
                    </>
                  )}
                </button>
              </div>
              <div className="space-y-3">
                {documents.length === 0 ? (
                  <div className="empty-state">
                    <svg className="empty-state-icon" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                    </svg>
                    <p className="font-medium text-gray-900">No documents uploaded</p>
                    <p className="text-sm">Upload your first document to get started</p>
                  </div>
                ) : (
                  documents.map((doc) => (
                    <div key={doc.id} className="flex items-center justify-between p-4 bg-gray-50 rounded-xl hover:bg-gray-100 transition-colors">
                      <div className="flex items-center gap-4">
                        <div className="w-10 h-10 bg-white rounded-lg border border-gray-200 flex items-center justify-center">
                          <svg className="w-5 h-5 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                          </svg>
                        </div>
                        <div>
                          <div className="font-medium text-gray-900">{doc.file_name}</div>
                          <div className="text-sm text-gray-500 flex items-center gap-2">
                            <span className="badge badge-info">{doc.document_type}</span>
                            <span>{new Date(doc.uploaded_at).toLocaleDateString()}</span>
                          </div>
                        </div>
                      </div>
                      <button
                        onClick={() => handleDelete(doc.id)}
                        className="icon-btn text-gray-400 hover:text-red-500"
                      >
                        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                        </svg>
                      </button>
                    </div>
                  ))
                )}
              </div>
            </div>
          </div>
        )}

        {activeTab === 'analytics' && analytics && (
          <div className="space-y-6">
            {/* Stats Cards */}
            <div className="grid md:grid-cols-3 gap-5">
              <div className="stats-card">
                <div className="flex items-center justify-between">
                  <div>
                    <div className="text-sm text-gray-500 mb-1">Total Students</div>
                    <div className="text-3xl font-bold text-gray-900">
                      {analytics.student_performance?.length || 0}
                    </div>
                  </div>
                  <div className="w-12 h-12 bg-blue-50 rounded-xl flex items-center justify-center">
                    <svg className="w-6 h-6 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M12 4.354a4 4 0 110 5.292M15 21H3v-1a6 6 0 0112 0v1zm0 0h6v-1a6 6 0 00-9-5.197M13 7a4 4 0 11-8 0 4 4 0 018 0z" />
                    </svg>
                  </div>
                </div>
              </div>

              <div className="stats-card">
                <div className="flex items-center justify-between">
                  <div>
                    <div className="text-sm text-gray-500 mb-1">Students with Warnings</div>
                    <div className="text-3xl font-bold text-amber-600">
                      {analytics.student_performance?.filter((s: any) => s.warning_count > 0).length || 0}
                    </div>
                  </div>
                  <div className="w-12 h-12 bg-amber-50 rounded-xl flex items-center justify-center">
                    <svg className="w-6 h-6 text-amber-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
                    </svg>
                  </div>
                </div>
              </div>

              <div className="stats-card">
                <div className="flex items-center justify-between">
                  <div>
                    <div className="text-sm text-gray-500 mb-1">Mental Health Assessments</div>
                    <div className="text-3xl font-bold text-rose-600">
                      {analytics.depression_stats?.length || 0}
                    </div>
                  </div>
                  <div className="w-12 h-12 bg-rose-50 rounded-xl flex items-center justify-center">
                    <svg className="w-6 h-6 text-rose-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z" />
                    </svg>
                  </div>
                </div>
              </div>
            </div>

            {/* Student Performance Table */}
            <div className="card">
              <div className="flex items-center justify-between mb-5">
                <div>
                  <h3 className="text-lg font-semibold text-gray-900">Student Performance</h3>
                  <p className="text-sm text-gray-500 mt-1">Academic records and warning status</p>
                </div>
              </div>
              <div className="overflow-x-auto">
                <table className="table-modern">
                  <thead>
                    <tr>
                      <th>Name</th>
                      <th>Email</th>
                      <th>CGPA</th>
                      <th>Status</th>
                    </tr>
                  </thead>
                  <tbody>
                    {analytics.student_performance?.length === 0 ? (
                      <tr>
                        <td colSpan={4} className="text-center py-8 text-gray-500">No student data available</td>
                      </tr>
                    ) : (
                      analytics.student_performance?.map((student: any) => (
                        <tr key={student.id}>
                          <td className="font-medium">{student.full_name}</td>
                          <td className="text-gray-500">{student.email}</td>
                          <td>{student.cgpa || 'N/A'}</td>
                          <td>
                            <span className={`badge ${student.warning_count > 0 ? 'badge-warning' : 'badge-success'}`}>
                              {student.warning_count > 0 ? `${student.warning_count} warnings` : 'Good Standing'}
                            </span>
                          </td>
                        </tr>
                      ))
                    )}
                  </tbody>
                </table>
              </div>
            </div>

            {/* Mental Health Statistics Table */}
            <div className="card">
              <div className="flex items-center justify-between mb-5">
                <div>
                  <h3 className="text-lg font-semibold text-gray-900">Mental Health Statistics</h3>
                  <p className="text-sm text-gray-500 mt-1">AI-powered assessment results</p>
                </div>
              </div>
              <div className="overflow-x-auto">
                <table className="table-modern">
                  <thead>
                    <tr>
                      <th>Student</th>
                      <th>Classification</th>
                      <th>Confidence</th>
                      <th>Date</th>
                    </tr>
                  </thead>
                  <tbody>
                    {analytics.depression_stats?.length === 0 ? (
                      <tr>
                        <td colSpan={4} className="text-center py-8 text-gray-500">No assessment data available</td>
                      </tr>
                    ) : (
                      analytics.depression_stats?.map((stat: any, index: number) => (
                        <tr key={index}>
                          <td className="font-medium">{stat.full_name}</td>
                          <td>
                            <span className={`badge ${
                              stat.classification === 'severe' ? 'badge-error' :
                              stat.classification === 'moderate' ? 'badge-warning' :
                              stat.classification === 'mild' ? 'badge-warning' :
                              'badge-success'
                            }`}>
                              {stat.classification.charAt(0).toUpperCase() + stat.classification.slice(1)}
                            </span>
                          </td>
                          <td>{(stat.confidence * 100).toFixed(0)}%</td>
                          <td className="text-gray-500">{new Date(stat.timestamp).toLocaleDateString()}</td>
                        </tr>
                      ))
                    )}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
