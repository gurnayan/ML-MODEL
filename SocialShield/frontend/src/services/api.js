const API_BASE_URL = (
  import.meta.env.VITE_API_URL ||
  (import.meta.env.DEV ? 'http://localhost:8000' : 'https://ml-model-ot38.onrender.com')
).replace(/\/$/, '');

function authHeader() {
  const token = typeof localStorage !== 'undefined' ? localStorage.getItem('ss_token') : null;
  return token ? { Authorization: `Bearer ${token}` } : {};
}

// ── Image & Sample Analysis ─────────────────────────────────────
export async function analyzeImage(file) {
  const formData = new FormData();
  formData.append('file', file);

  // NOTE: Do NOT set Content-Type header. Browser automatically populates
  // multipart/form-data with boundary parameter.
  const response = await fetch(`${API_BASE_URL}/api/analyze`, {
    method: 'POST',
    headers: {
      ...authHeader(),
    },
    body: formData,
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.detail || `Server responded with status ${response.status}`);
  }

  return response.json();
}

export async function analyzeSample(sampleId) {
  const formData = new FormData();
  formData.append('sample_id', sampleId);

  // NOTE: Do NOT set Content-Type header. Browser automatically populates
  // multipart/form-data with boundary parameter.
  const response = await fetch(`${API_BASE_URL}/api/analyze`, {
    method: 'POST',
    headers: {
      ...authHeader(),
    },
    body: formData,
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.detail || `Server responded with status ${response.status}`);
  }

  return response.json();
}

// ── Sample Advertisements ──────────────────────────────────────
export async function getSamples() {
  const response = await fetch(`${API_BASE_URL}/api/samples`);
  if (!response.ok) {
    throw new Error('Failed to fetch sample advertisements');
  }
  return response.json();
}

// ── System Health & Model Info ─────────────────────────────────
export async function getHealth() {
  const response = await fetch(`${API_BASE_URL}/api/health`);
  if (!response.ok) {
    throw new Error('Health check failed');
  }
  return response.json();
}

export async function getModelInfo() {
  const response = await fetch(`${API_BASE_URL}/api/model-info`);
  if (!response.ok) {
    throw new Error('Failed to fetch model info');
  }
  return response.json();
}

export async function trainModel() {
  const response = await fetch(`${API_BASE_URL}/api/train`, {
    method: 'POST',
    headers: {
      ...authHeader(),
    },
  });
  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.detail || 'Training failed');
  }
  return response.json();
}

// ── History & Past Analyses ────────────────────────────────────
export async function getAnalysesHistory() {
  const response = await fetch(`${API_BASE_URL}/api/analyses?limit=15`, {
    headers: {
      ...authHeader(),
    },
  });
  if (!response.ok) {
    throw new Error('Failed to fetch analyses history');
  }
  return response.json();
}

export const getHistory = getAnalysesHistory;

export async function getAnalysisDetail(analysisId) {
  const response = await fetch(`${API_BASE_URL}/api/analyses/${analysisId}`, {
    headers: {
      ...authHeader(),
    },
  });
  if (!response.ok) {
    throw new Error(`Failed to fetch analysis #${analysisId}`);
  }
  return response.json();
}

// ── Optional Auth (Register & Login) ───────────────────────────
export async function registerUser({ name, email, password }) {
  const response = await fetch(`${API_BASE_URL}/auth/register`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ name, email, password }),
  });
  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.detail || 'Registration failed.');
  }
  return response.json();
}

export async function loginUser({ email, password }) {
  const response = await fetch(`${API_BASE_URL}/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, password }),
  });
  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.detail || 'Login failed.');
  }
  return response.json();
}
