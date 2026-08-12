import React, { useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { resetComplaintForm, clearError } from './store/complaintSlice';
import IntakePanel from './components/IntakePanel';
import ComplaintForm from './components/ComplaintForm';
import ChatCorrection from './components/ChatCorrection';
import CopilotPanel from './components/CopilotPanel';
import ComplaintList from './components/ComplaintList';
import { ShieldCheck, Plus, Database, AlertCircle, Sparkles } from 'lucide-react';

export default function App() {
  const dispatch = useDispatch();
  const { error } = useSelector((state) => state.complaint);
  const [showSavedList, setShowSavedList] = useState(false);

  const handleNewComplaint = () => {
    dispatch(resetComplaintForm());
  };

  return (
    <div className="app-container">
      {/* Top Header Navigation */}
      <header className="app-header">
        <div className="brand-logo">
          <span className="brand-badge">AIVOA.AI</span>
          <div>
            <h1 className="brand-title">Pharma Customer Complaint Copilot</h1>
            <p className="brand-subtitle">AI-Powered QMS Intake, Extraction & Partial Update Engine</p>
          </div>
        </div>

        <div className="flex items-center space-x-3">
          <div className="header-status-pill">
            <span className="status-dot" />
            <span>Groq / gemma2-9b-it</span>
          </div>

          <div className="header-status-pill">
            <span className="status-dot bg-teal-400" />
            <span>PostgreSQL QMS DB</span>
          </div>

          <button
            type="button"
            className="btn-secondary"
            onClick={() => setShowSavedList(!showSavedList)}
          >
            <Database className="w-3.5 h-3.5 mr-1" />
            {showSavedList ? 'Hide Saved Log' : 'Saved Complaints'}
          </button>

          <button
            type="button"
            className="btn-primary"
            onClick={handleNewComplaint}
          >
            <Plus className="w-3.5 h-3.5 mr-1" />
            New Complaint
          </button>
        </div>
      </header>

      {/* Global Error Banner */}
      {error && (
        <div className="bg-rose-950/80 border-b border-rose-800 text-rose-200 px-4 py-2 text-xs flex items-center justify-between">
          <div className="flex items-center">
            <AlertCircle className="w-4 h-4 text-rose-400 mr-2 shrink-0" />
            <span>{error}</span>
          </div>
          <button
            type="button"
            className="text-rose-400 hover:text-rose-200 font-bold ml-4"
            onClick={() => dispatch(clearError())}
          >
            ✕
          </button>
        </div>
      )}

      {/* Main Content Grid */}
      <main className="p-4 flex-1">
        {showSavedList ? (
          <div className="max-w-4xl mx-auto h-[calc(100vh-120px)]">
            <ComplaintList onClose={() => setShowSavedList(false)} />
          </div>
        ) : (
          <div className="grid grid-cols-12 gap-4">
            {/* Left Column: Intake & Conversational Correction */}
            <div className="col-span-12 lg:col-span-5 space-y-4">
              <IntakePanel />
              <ChatCorrection />
            </div>

            {/* Middle Column: Canonical Editable QMS Complaint Form */}
            <div className="col-span-12 lg:col-span-4">
              <ComplaintForm />
            </div>

            {/* Right Column: AI Copilot Risk Assessment */}
            <div className="col-span-12 lg:col-span-3">
              <CopilotPanel />
            </div>
          </div>
        )}
      </main>
    </div>
  );
}
