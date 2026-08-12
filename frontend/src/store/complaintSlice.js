import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import {
  analyzeTextApi,
  analyzeDocumentApi,
  createComplaintApi,
  fetchComplaintsApi,
  updateComplaintConversationallyApi,
  fetchRiskAssessmentApi,
} from '../services/api';

const defaultComplaintState = {
  id: null,
  customer_name: '',
  customer_contact: '',
  product_name: '',
  product_type: '',
  batch_number: '',
  manufacturing_date: '',
  complaint_received_date: '',
  quantity: '',
  affected_quantity: '',
  complaint_description: '',
  complaint_category: '',
  source: 'text_input',
  source_filename: null,
  status: 'DRAFT',
};

// Async Thunks
export const analyzeTextThunk = createAsyncThunk(
  'complaint/analyzeText',
  async (text, { rejectWithValue }) => {
    try {
      const data = await analyzeTextApi(text);
      return data;
    } catch (err) {
      return rejectWithValue(err.response?.data?.detail || 'Failed to analyze text.');
    }
  }
);

export const analyzeDocumentThunk = createAsyncThunk(
  'complaint/analyzeDocument',
  async (file, { rejectWithValue }) => {
    try {
      const data = await analyzeDocumentApi(file);
      return data;
    } catch (err) {
      return rejectWithValue(err.response?.data?.detail || 'Failed to analyze PDF document.');
    }
  }
);

export const saveComplaintThunk = createAsyncThunk(
  'complaint/saveComplaint',
  async (_, { getState, rejectWithValue }) => {
    try {
      const { currentComplaint } = getState().complaint;
      const data = await createComplaintApi({
        customer_name: currentComplaint.customer_name || null,
        customer_contact: currentComplaint.customer_contact || null,
        product_name: currentComplaint.product_name || null,
        product_type: currentComplaint.product_type || null,
        batch_number: currentComplaint.batch_number || null,
        manufacturing_date: currentComplaint.manufacturing_date || null,
        complaint_received_date: currentComplaint.complaint_received_date || null,
        quantity: currentComplaint.quantity || null,
        affected_quantity: currentComplaint.affected_quantity || null,
        complaint_description: currentComplaint.complaint_description || null,
        complaint_category: currentComplaint.complaint_category || null,
        source: currentComplaint.source || 'text_input',
        source_filename: currentComplaint.source_filename || null,
        status: 'LOGGED',
      });
      return data;
    } catch (err) {
      return rejectWithValue(err.response?.data?.detail || 'Failed to save complaint.');
    }
  }
);

export const fetchComplaintsThunk = createAsyncThunk(
  'complaint/fetchComplaints',
  async (_, { rejectWithValue }) => {
    try {
      const data = await fetchComplaintsApi();
      return data;
    } catch (err) {
      return rejectWithValue(err.response?.data?.detail || 'Failed to fetch complaints list.');
    }
  }
);

export const conversationalUpdateThunk = createAsyncThunk(
  'complaint/conversationalUpdate',
  async (userInstruction, { getState, dispatch, rejectWithValue }) => {
    try {
      const { currentComplaint } = getState().complaint;
      
      // If complaint is not saved yet, save it first so we have an ID for update endpoint
      let activeId = currentComplaint.id;
      if (!activeId) {
        const savedAction = await dispatch(saveComplaintThunk()).unwrap();
        activeId = savedAction.id;
      }

      const res = await updateComplaintConversationallyApi(activeId, userInstruction);
      return { ...res, userInstruction };
    } catch (err) {
      return rejectWithValue(err.response?.data?.detail || 'Failed to execute update instruction.');
    }
  }
);

export const fetchRiskAssessmentThunk = createAsyncThunk(
  'complaint/fetchRiskAssessment',
  async (_, { getState, dispatch, rejectWithValue }) => {
    try {
      const { currentComplaint } = getState().complaint;
      let activeId = currentComplaint.id;
      if (!activeId) {
        const savedAction = await dispatch(saveComplaintThunk()).unwrap();
        activeId = savedAction.id;
      }

      const res = await fetchRiskAssessmentApi(activeId);
      return res;
    } catch (err) {
      return rejectWithValue(err.response?.data?.detail || 'Failed to generate Risk Assessment.');
    }
  }
);

const complaintSlice = createSlice({
  name: 'complaint',
  initialState: {
    currentComplaint: defaultComplaintState,
    riskAssessment: null,
    savedComplaints: [],

    intakeLoading: false,
    updateLoading: false,
    copilotLoading: false,
    saveLoading: false,

    lastPatch: null,
    clarificationPrompt: null,
    error: null,
    chatHistory: [],
  },
  reducers: {
    updateField: (state, action) => {
      const { field, value } = action.payload;
      state.currentComplaint[field] = value;
    },
    resetComplaintForm: (state) => {
      state.currentComplaint = defaultComplaintState;
      state.riskAssessment = null;
      state.lastPatch = null;
      state.clarificationPrompt = null;
      state.error = null;
      state.chatHistory = [];
    },
    loadComplaintIntoState: (state, action) => {
      state.currentComplaint = {
        ...defaultComplaintState,
        ...action.payload,
      };
      state.riskAssessment = action.payload.risk_assessment || null;
      state.lastPatch = null;
      state.clarificationPrompt = null;
      state.error = null;
    },
    clearError: (state) => {
      state.error = null;
    },
  },
  extraReducers: (builder) => {
    builder
      // analyzeTextThunk
      .addCase(analyzeTextThunk.pending, (state) => {
        state.intakeLoading = true;
        state.error = null;
      })
      .addCase(analyzeTextThunk.fulfilled, (state, action) => {
        state.intakeLoading = false;
        const fields = action.payload.extracted_fields || {};
        state.currentComplaint = {
          ...defaultComplaintState,
          ...fields,
          source: 'text_input',
        };
        if (action.payload.preliminary_risk_assessment) {
          state.riskAssessment = action.payload.preliminary_risk_assessment;
        }
      })
      .addCase(analyzeTextThunk.rejected, (state, action) => {
        state.intakeLoading = false;
        state.error = action.payload;
      })

      // analyzeDocumentThunk
      .addCase(analyzeDocumentThunk.pending, (state) => {
        state.intakeLoading = true;
        state.error = null;
      })
      .addCase(analyzeDocumentThunk.fulfilled, (state, action) => {
        state.intakeLoading = false;
        const fields = action.payload.extracted_fields || {};
        state.currentComplaint = {
          ...defaultComplaintState,
          ...fields,
          source: 'pdf_upload',
          source_filename: action.payload.filename,
        };
        if (action.payload.preliminary_risk_assessment) {
          state.riskAssessment = action.payload.preliminary_risk_assessment;
        }
      })
      .addCase(analyzeDocumentThunk.rejected, (state, action) => {
        state.intakeLoading = false;
        state.error = action.payload;
      })

      // saveComplaintThunk
      .addCase(saveComplaintThunk.pending, (state) => {
        state.saveLoading = true;
        state.error = null;
      })
      .addCase(saveComplaintThunk.fulfilled, (state, action) => {
        state.saveLoading = false;
        state.currentComplaint = {
          ...state.currentComplaint,
          ...action.payload,
        };
      })
      .addCase(saveComplaintThunk.rejected, (state, action) => {
        state.saveLoading = false;
        state.error = action.payload;
      })

      // fetchComplaintsThunk
      .addCase(fetchComplaintsThunk.fulfilled, (state, action) => {
        state.savedComplaints = action.payload;
      })

      // conversationalUpdateThunk
      .addCase(conversationalUpdateThunk.pending, (state) => {
        state.updateLoading = true;
        state.error = null;
        state.clarificationPrompt = null;
      })
      .addCase(conversationalUpdateThunk.fulfilled, (state, action) => {
        state.updateLoading = false;
        const { applied_patch, is_ambiguous, clarification_prompt, updated_complaint, userInstruction } = action.payload;

        if (is_ambiguous) {
          state.clarificationPrompt = clarification_prompt;
          state.chatHistory.push({
            role: 'user',
            text: userInstruction,
          });
          state.chatHistory.push({
            role: 'assistant',
            type: 'warning',
            text: clarification_prompt || 'Instruction was ambiguous. Please clarify.',
          });
        } else {
          state.lastPatch = applied_patch;
          state.clarificationPrompt = null;
          if (updated_complaint) {
            state.currentComplaint = {
              ...state.currentComplaint,
              ...updated_complaint,
            };
          }
          state.chatHistory.push({
            role: 'user',
            text: userInstruction,
          });
          state.chatHistory.push({
            role: 'assistant',
            type: 'success',
            text: `Applied patch to: ${Object.keys(applied_patch).join(', ')}`,
            patch: applied_patch,
          });
        }
      })
      .addCase(conversationalUpdateThunk.rejected, (state, action) => {
        state.updateLoading = false;
        state.error = action.payload;
      })

      // fetchRiskAssessmentThunk
      .addCase(fetchRiskAssessmentThunk.pending, (state) => {
        state.copilotLoading = true;
        state.error = null;
      })
      .addCase(fetchRiskAssessmentThunk.fulfilled, (state, action) => {
        state.copilotLoading = false;
        state.riskAssessment = action.payload;
      })
      .addCase(fetchRiskAssessmentThunk.rejected, (state, action) => {
        state.copilotLoading = false;
        state.error = action.payload;
      });
  },
});

export const { updateField, resetComplaintForm, loadComplaintIntoState, clearError } = complaintSlice.actions;
export default complaintSlice.reducer;
