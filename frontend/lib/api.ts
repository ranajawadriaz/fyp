const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export async function apiRequest(endpoint: string, options: RequestInit = {}) {
  const token = localStorage.getItem('token');
  
  const headers: Record<string, string> = {
    ...(options.headers as Record<string, string>),
  };
  
  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }
  
  if (!(options.body instanceof FormData)) {
    headers['Content-Type'] = 'application/json';
  }
  
  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    ...options,
    headers,
  });
  
  if (response.status === 401) {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    window.location.href = '/';
    throw new Error('Unauthorized');
  }
  
  const data = await response.json();
  
  if (!response.ok) {
    throw new Error(data.detail || 'Request failed');
  }
  
  return data;
}

export const auth = {
  register: (email: string, password: string, userType: string, fullName: string) =>
    apiRequest('/api/auth/register', {
      method: 'POST',
      body: JSON.stringify({ email, password, user_type: userType, full_name: fullName }),
    }),
  
  login: (email: string, password: string, userType: string) =>
    apiRequest('/api/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password, user_type: userType }),
    }),
  
  getMe: () => apiRequest('/api/auth/me'),
};

export const student = {
  uploadTranscript: (file: File, cgpa?: number, semester?: number) => {
    const formData = new FormData();
    formData.append('file', file);
    if (cgpa) formData.append('cgpa', cgpa.toString());
    if (semester) formData.append('semester', semester.toString());
    
    return apiRequest('/api/student/transcript', {
      method: 'POST',
      body: formData,
    });
  },
  
  getTranscripts: () => apiRequest('/api/student/transcripts'),
  
  getProfile: () => apiRequest('/api/student/profile'),
};

export const admin = {
  uploadDocument: (file: File, documentType: string) => {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('document_type', documentType);
    
    return apiRequest('/api/admin/document', {
      method: 'POST',
      body: formData,
    });
  },
  
  getDocuments: () => apiRequest('/api/admin/documents'),
  
  deleteDocument: (docId: number) =>
    apiRequest(`/api/admin/document/${docId}`, {
      method: 'DELETE',
    }),
  
  indexDocuments: () =>
    apiRequest('/api/admin/index-documents', {
      method: 'POST',
    }),
  
  getAnalytics: () => apiRequest('/api/admin/analytics'),
};

export const chat = {
  sendMessage: (message: string, advisorType: string, context?: string) =>
    apiRequest('/api/chat', {
      method: 'POST',
      body: JSON.stringify({ message, advisor_type: advisorType, context: context || '' }),
    }),
  
  getHistory: (advisorType: string) =>
    apiRequest(`/api/chat/history/${advisorType}`),
  
  classifyMessage: (message: string) =>
    apiRequest('/api/psychiatrist/classify', {
      method: 'POST',
      body: JSON.stringify({ message, advisor_type: 'psychiatrist' }),
    }),
  
  getClassifications: () => apiRequest('/api/psychiatrist/classifications'),
};
