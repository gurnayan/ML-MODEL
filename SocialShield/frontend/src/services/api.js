const API_BASE_URL = import.meta.env.VITE_API_URL !== undefined 
  ? import.meta.env.VITE_API_URL 
  : (window.location.port === '3000' ? '' : 'http://localhost:8000');

export async function analyzeImage(file) {
  const formData = new FormData();
  formData.append('file', file);

  const response = await fetch(`${API_BASE_URL}/api/analyze`, {
    method: 'POST',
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

  const response = await fetch(`${API_BASE_URL}/api/analyze`, {
    method: 'POST',
    body: formData,
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.detail || `Server responded with status ${response.status}`);
  }

  return response.json();
}

export async function getSamples() {
  const response = await fetch(`${API_BASE_URL}/api/samples`);
  if (!response.ok) {
    throw new Error('Failed to fetch sample advertisements');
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
  });
  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.detail || 'Training failed');
  }
  return response.json();
}

export async function getHealth() {
  const response = await fetch(`${API_BASE_URL}/api/health`);
  if (!response.ok) {
    throw new Error('Health check failed');
  }
  return response.json();
}

export async function getAnalysesHistory() {
  const response = await fetch(`${API_BASE_URL}/api/analyses?limit=15`);
  if (!response.ok) {
    throw new Error('Failed to fetch analyses history');
  }
  return response.json();
}

export async function getAnalysisDetail(analysisId) {
  const response = await fetch(`${API_BASE_URL}/api/analyses/${analysisId}`);
  if (!response.ok) {
    throw new Error(`Failed to fetch analysis #${analysisId}`);
  }
  return response.json();
}
