import React from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { fetchRiskAssessmentThunk } from '../store/complaintSlice';
import { Bot, ShieldAlert, AlertTriangle, CheckCircle, Info, RefreshCw, ListChecks, HelpCircle } from 'lucide-react';

export default function CopilotPanel() {
  const dispatch = useDispatch();
  const { riskAssessment, copilotLoading } = useSelector((state) => state.complaint);

  const handleRunCopilot = () => {
    dispatch(fetchRiskAssessmentThunk());
  };

  const getRiskBadgeClass = (level) => {
    switch (level?.toUpperCase()) {
      case 'HIGH':
        return 'risk-badge-high';
      case 'MEDIUM':
        return 'risk-badge-medium';
      case 'LOW':
        return 'risk-badge-low';
      default:
        return 'risk-badge-neutral';
    }
  };

  return (
    <div className="card copilot-panel">
      <div className="card-header justify-between">
        <div className="card-title-group">
          <div className="icon-badge icon-badge-purple">
            <Bot className="w-5 h-5 text-purple-400" />
          </div>
          <div>
            <h3 className="card-title">AI Copilot Risk Assessment</h3>
            <p className="card-subtitle">Automated pharma QMS triage & risk classification</p>
          </div>
        </div>

        <button
          type="button"
          className="btn-secondary btn-sm"
          onClick={handleRunCopilot}
          disabled={copilotLoading}
        >
          {copilotLoading ? (
            <span className="spinner spinner-sm mr-1" />
          ) : (
            <RefreshCw className="w-3.5 h-3.5 mr-1" />
          )}
          Re-Analyze
        </button>
      </div>

      <div className="card-body space-y-4">
        {!riskAssessment ? (
          <div className="copilot-empty-state">
            <Bot className="w-10 h-10 text-purple-400/50 mb-3" />
            <h4 className="text-sm font-semibold text-slate-200">No Assessment Generated Yet</h4>
            <p className="text-xs text-slate-400 text-center max-w-xs mb-4">
              Click below to run the AI Copilot risk evaluation graph on the current complaint draft.
            </p>
            <button
              type="button"
              className="btn-purple"
              onClick={handleRunCopilot}
              disabled={copilotLoading}
            >
              {copilotLoading ? 'Analyzing Risk...' : 'Run Copilot Risk Assessment'}
            </button>
          </div>
        ) : (
          <>
            {/* Risk Header Badge & Confidence */}
            <div className="risk-summary-card">
              <div className="flex items-center justify-between mb-2">
                <span className={`risk-badge ${getRiskBadgeClass(riskAssessment.risk_level)}`}>
                  <ShieldAlert className="w-4 h-4 mr-1 inline" />
                  {riskAssessment.risk_level || 'MEDIUM'} RISK
                </span>
                <span className="text-xs font-mono font-medium text-slate-400">
                  Confidence: {Math.round((riskAssessment.confidence || 0.85) * 100)}%
                </span>
              </div>
              <p className="text-xs text-slate-300 leading-relaxed">
                {riskAssessment.summary}
              </p>
            </div>

            {/* Key Risk Factors */}
            {riskAssessment.risk_factors?.length > 0 && (
              <div className="copilot-section">
                <h4 className="copilot-section-title text-amber-400">
                  <AlertTriangle className="w-3.5 h-3.5 mr-1 inline" />
                  Key Risk Factors
                </h4>
                <ul className="copilot-list">
                  {riskAssessment.risk_factors.map((factor, i) => (
                    <li key={i} className="copilot-list-item text-amber-200/90">
                      • {factor}
                    </li>
                  ))}
                </ul>
              </div>
            )}

            {/* Missing Information */}
            {riskAssessment.missing_information?.length > 0 && (
              <div className="copilot-section">
                <h4 className="copilot-section-title text-sky-400">
                  <HelpCircle className="w-3.5 h-3.5 mr-1 inline" />
                  Missing Information / Gaps
                </h4>
                <ul className="copilot-list">
                  {riskAssessment.missing_information.map((item, i) => (
                    <li key={i} className="copilot-list-item text-sky-200/90">
                      ? {item}
                    </li>
                  ))}
                </ul>
              </div>
            )}

            {/* Recommended Next Actions */}
            {riskAssessment.recommended_actions?.length > 0 && (
              <div className="copilot-section">
                <h4 className="copilot-section-title text-emerald-400">
                  <ListChecks className="w-3.5 h-3.5 mr-1 inline" />
                  Recommended Next Actions
                </h4>
                <ul className="copilot-list">
                  {riskAssessment.recommended_actions.map((action, i) => (
                    <li key={i} className="copilot-list-item text-emerald-200/90">
                      ✓ {action}
                    </li>
                  ))}
                </ul>
              </div>
            )}

            {/* AI Human Regulatory Advisory Disclaimer */}
            <div className="advisory-disclaimer">
              <Info className="w-4 h-4 text-purple-400 shrink-0 mr-2" />
              <span>
                <strong>Advisory Note:</strong> AI Copilot assessments are decision-support outputs and do NOT constitute an official regulatory determination. Must be reviewed by qualified QA team.
              </span>
            </div>
          </>
        )}
      </div>
    </div>
  );
}
