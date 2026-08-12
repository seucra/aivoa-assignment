import React, { useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { analyzeTextThunk, analyzeDocumentThunk } from '../store/complaintSlice';
import { FileText, Upload, Sparkles, AlertCircle, CheckCircle2 } from 'lucide-react';
import sampleData from '../../../sample-data/sample_complaints.json';

export default function IntakePanel() {
  const dispatch = useDispatch();
  const { intakeLoading } = useSelector((state) => state.complaint);
  
  const [activeTab, setActiveTab] = useState('text'); // 'text' | 'pdf'
  const [textInput, setTextInput] = useState('');
  const [selectedFile, setSelectedFile] = useState(null);

  const handleAnalyzeText = (e) => {
    e.preventDefault();
    if (!textInput.trim()) return;
    dispatch(analyzeTextThunk(textInput));
  };

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      setSelectedFile(e.target.files[0]);
    }
  };

  const handleAnalyzeFile = (e) => {
    e.preventDefault();
    if (!selectedFile) return;
    dispatch(analyzeDocumentThunk(selectedFile));
  };

  const loadSample = (sample) => {
    setTextInput(sample.content);
    setActiveTab('text');
    dispatch(analyzeTextThunk(sample.content));
  };

  return (
    <div className="card intake-panel">
      <div className="card-header">
        <div className="card-title-group">
          <div className="icon-badge icon-badge-teal">
            <Sparkles className="w-5 h-5 text-teal-400" />
          </div>
          <div>
            <h3 className="card-title">Complaint Intake & AI Analysis</h3>
            <p className="card-subtitle">Paste unstructured text or upload a PDF document</p>
          </div>
        </div>
      </div>

      <div className="tabs-bar">
        <button
          className={`tab-btn ${activeTab === 'text' ? 'active' : ''}`}
          onClick={() => setActiveTab('text')}
        >
          <FileText className="w-4 h-4 mr-2" />
          Conversational / Text Input
        </button>
        <button
          className={`tab-btn ${activeTab === 'pdf' ? 'active' : ''}`}
          onClick={() => setActiveTab('pdf')}
        >
          <Upload className="w-4 h-4 mr-2" />
          Upload PDF Document
        </button>
      </div>

      <div className="card-body">
        {activeTab === 'text' ? (
          <form onSubmit={handleAnalyzeText} className="space-y-4">
            <textarea
              className="form-textarea"
              rows={7}
              placeholder="Paste customer email, conversation, or unstructured complaint text here...&#10;Example: Customer ABC Pharma reported black particles in Paracetamol API batch PCM-2026-081. Total qty 5000kg, affected qty 500kg."
              value={textInput}
              onChange={(e) => setTextInput(e.target.value)}
            />

            <div className="flex items-center justify-between">
              <div className="sample-presets">
                <span className="text-xs text-slate-400 font-medium mr-2">Quick Samples:</span>
                {sampleData.map((sample) => (
                  <button
                    key={sample.id}
                    type="button"
                    className="btn-sample"
                    onClick={() => loadSample(sample)}
                  >
                    {sample.title}
                  </button>
                ))}
              </div>

              <button
                type="submit"
                className="btn-primary"
                disabled={intakeLoading || !textInput.trim()}
              >
                {intakeLoading ? (
                  <>
                    <span className="spinner mr-2" />
                    AI Analyzing...
                  </>
                ) : (
                  <>
                    <Sparkles className="w-4 h-4 mr-2" />
                    Analyze & Auto-Populate
                  </>
                )}
              </button>
            </div>
          </form>
        ) : (
          <form onSubmit={handleAnalyzeFile} className="space-y-4">
            <div className="file-dropzone">
              <input
                type="file"
                id="pdf-upload-input"
                accept=".pdf"
                className="hidden-file-input"
                onChange={handleFileChange}
              />
              <label htmlFor="pdf-upload-input" className="dropzone-label">
                <Upload className="w-8 h-8 text-teal-400 mb-2" />
                <span className="dropzone-title">
                  {selectedFile ? selectedFile.name : 'Click to upload complaint PDF'}
                </span>
                <span className="dropzone-hint">PDF format up to 10MB</span>
              </label>
            </div>

            <div className="flex justify-end">
              <button
                type="submit"
                className="btn-primary"
                disabled={intakeLoading || !selectedFile}
              >
                {intakeLoading ? (
                  <>
                    <span className="spinner mr-2" />
                    Parsing PDF & Analyzing...
                  </>
                ) : (
                  <>
                    <Sparkles className="w-4 h-4 mr-2" />
                    Extract PDF Complaint Data
                  </>
                )}
              </button>
            </div>
          </form>
        )}
      </div>
    </div>
  );
}
