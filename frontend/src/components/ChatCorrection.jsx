import React, { useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { conversationalUpdateThunk } from '../store/complaintSlice';
import { MessageSquare, Send, CheckCircle2, AlertTriangle, ShieldCheck, CornerDownLeft } from 'lucide-react';

export default function ChatCorrection() {
  const dispatch = useDispatch();
  const { updateLoading, chatHistory, lastPatch, clarificationPrompt } = useSelector(
    (state) => state.complaint
  );

  const [inputInstruction, setInputInstruction] = useState('');

  const handleSend = (e) => {
    e.preventDefault();
    if (!inputInstruction.trim()) return;
    dispatch(conversationalUpdateThunk(inputInstruction));
    setInputInstruction('');
  };

  const handleQuickPrompt = (promptText) => {
    dispatch(conversationalUpdateThunk(promptText));
  };

  return (
    <div className="card chat-correction-panel">
      <div className="card-header">
        <div className="card-title-group">
          <div className="icon-badge icon-badge-indigo">
            <MessageSquare className="w-5 h-5 text-indigo-400" />
          </div>
          <div>
            <h3 className="card-title">Conversational Field Correction</h3>
            <p className="card-subtitle">Partial patch engine — updates ONLY requested fields</p>
          </div>
        </div>
      </div>

      <div className="chat-history-container">
        {chatHistory.length === 0 ? (
          <div className="chat-empty-state">
            <ShieldCheck className="w-8 h-8 text-slate-500 mb-2" />
            <p className="text-sm font-medium text-slate-300">Try a conversational correction:</p>
            <div className="quick-prompts">
              <button
                type="button"
                className="quick-prompt-chip"
                onClick={() => handleQuickPrompt('Change the quantity to 3000 kg.')}
              >
                "Change the quantity to 3000 kg."
              </button>
              <button
                type="button"
                className="quick-prompt-chip"
                onClick={() => handleQuickPrompt('The batch number is PCM-2026-082.')}
              >
                "The batch number is PCM-2026-082."
              </button>
              <button
                type="button"
                className="quick-prompt-chip"
                onClick={() => handleQuickPrompt('Actually, the customer is Zenith Pharma.')}
              >
                "Actually, the customer is Zenith Pharma."
              </button>
            </div>
          </div>
        ) : (
          <div className="space-y-3">
            {chatHistory.map((msg, index) => (
              <div key={index} className={`chat-message ${msg.role === 'user' ? 'chat-user' : 'chat-assistant'}`}>
                {msg.role === 'user' ? (
                  <div className="chat-bubble chat-bubble-user">
                    <span className="font-semibold text-xs text-indigo-300 block mb-1">User Instruction</span>
                    {msg.text}
                  </div>
                ) : msg.type === 'warning' ? (
                  <div className="chat-bubble chat-bubble-warning">
                    <AlertTriangle className="w-4 h-4 text-amber-400 inline mr-1" />
                    <span className="font-semibold text-xs text-amber-300 block mb-1">Clarification Requested</span>
                    {msg.text}
                  </div>
                ) : (
                  <div className="chat-bubble chat-bubble-success">
                    <CheckCircle2 className="w-4 h-4 text-emerald-400 inline mr-1" />
                    <span className="font-semibold text-xs text-emerald-300 block mb-1">Deterministic Patch Applied</span>
                    <div>{msg.text}</div>
                    {msg.patch && (
                      <div className="mt-2 text-xs font-mono bg-slate-900/60 p-2 rounded border border-emerald-500/20 text-emerald-300">
                        {JSON.stringify(msg.patch, null, 2)}
                      </div>
                    )}
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </div>

      <form onSubmit={handleSend} className="card-footer border-t border-slate-700 p-3">
        <div className="relative flex items-center w-full">
          <input
            type="text"
            className="chat-input pr-10"
            placeholder="Type correction e.g., 'Change affected quantity to 300 kg'..."
            value={inputInstruction}
            onChange={(e) => setInputInstruction(e.target.value)}
            disabled={updateLoading}
          />
          <button
            type="submit"
            className="chat-send-btn"
            disabled={updateLoading || !inputInstruction.trim()}
          >
            {updateLoading ? (
              <span className="spinner spinner-sm" />
            ) : (
              <Send className="w-4 h-4" />
            )}
          </button>
        </div>
      </form>
    </div>
  );
}
