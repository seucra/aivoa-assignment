import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000/api';

const client = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const analyzeTextApi = async (text) => {
  const res = await client.post('/complaints/analyze', { text });
  return res.data;
};

export const analyzeDocumentApi = async (file) => {
  const formData = new FormData();
  formData.append('file', file);
  const res = await client.post('/documents/analyze', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  return res.data;
};

export const createComplaintApi = async (complaintData) => {
  const res = await client.post('/complaints', complaintData);
  return res.data;
};

export const fetchComplaintsApi = async () => {
  const res = await client.get('/complaints');
  return res.data;
};

export const fetchComplaintDetailApi = async (complaintId) => {
  const res = await client.get(`/complaints/${complaintId}`);
  return res.data;
};

export const updateComplaintConversationallyApi = async (complaintId, userInstruction) => {
  const res = await client.post(`/complaints/${complaintId}/update`, {
    user_instruction: userInstruction,
  });
  return res.data;
};

export const fetchRiskAssessmentApi = async (complaintId) => {
  const res = await client.post(`/complaints/${complaintId}/risk-assessment`);
  return res.data;
};
