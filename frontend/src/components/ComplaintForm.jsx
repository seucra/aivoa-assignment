import React from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { updateField, saveComplaintThunk } from '../store/complaintSlice';
import { Save, CheckCircle2, FileCheck, Layers, Hash, Calendar, Building2, Package, Tag, AlertTriangle } from 'lucide-react';

export default function ComplaintForm() {
  const dispatch = useDispatch();
  const { currentComplaint, lastPatch, saveLoading } = useSelector((state) => state.complaint);

  const handleChange = (field, value) => {
    dispatch(updateField({ field, value }));
  };

  const handleSave = (e) => {
    e.preventDefault();
    dispatch(saveComplaintThunk());
  };

  const isPatched = (field) => {
    return lastPatch && Object.prototype.hasOwnProperty.call(lastPatch, field);
  };

  return (
    <div className="card complaint-form-panel">
      <div className="card-header justify-between">
        <div className="card-title-group">
          <div className="icon-badge icon-badge-emerald">
            <FileCheck className="w-5 h-5 text-emerald-400" />
          </div>
          <div>
            <h3 className="card-title">Log Customer Complaint</h3>
            <p className="card-subtitle">
              {currentComplaint.id ? `ID: ${currentComplaint.id}` : 'Draft Form — AI Populated'}
            </p>
          </div>
        </div>

        <div className="flex items-center space-x-2">
          {currentComplaint.source_filename && (
            <span className="badge badge-subtle">
              📄 {currentComplaint.source_filename}
            </span>
          )}
          <span className={`badge ${currentComplaint.status === 'LOGGED' ? 'badge-success' : 'badge-neutral'}`}>
            {currentComplaint.status || 'DRAFT'}
          </span>
        </div>
      </div>

      <div className="card-body">
        <form onSubmit={handleSave} className="space-y-4">

          {/* Row 1: Customer Name & Contact */}
          <div className="grid grid-cols-2 gap-4">
            <div className={`form-group ${isPatched('customer_name') ? 'patched-highlight' : ''}`}>
              <label className="form-label">
                <Building2 className="w-3.5 h-3.5 inline mr-1 text-slate-400" />
                Customer Name
              </label>
              <input
                type="text"
                className="form-input"
                placeholder="e.g. ABC Pharmaceuticals"
                value={currentComplaint.customer_name || ''}
                onChange={(e) => handleChange('customer_name', e.target.value)}
              />
            </div>

            <div className={`form-group ${isPatched('customer_contact') ? 'patched-highlight' : ''}`}>
              <label className="form-label">Customer Contact</label>
              <input
                type="text"
                className="form-input"
                placeholder="e.g. qa@abcpharma.com"
                value={currentComplaint.customer_contact || ''}
                onChange={(e) => handleChange('customer_contact', e.target.value)}
              />
            </div>
          </div>

          {/* Row 2: Product Name & Type */}
          <div className="grid grid-cols-2 gap-4">
            <div className={`form-group ${isPatched('product_name') ? 'patched-highlight' : ''}`}>
              <label className="form-label">
                <Package className="w-3.5 h-3.5 inline mr-1 text-slate-400" />
                Product Name
              </label>
              <input
                type="text"
                className="form-input"
                placeholder="e.g. Paracetamol API"
                value={currentComplaint.product_name || ''}
                onChange={(e) => handleChange('product_name', e.target.value)}
              />
            </div>

            <div className={`form-group ${isPatched('product_type') ? 'patched-highlight' : ''}`}>
              <label className="form-label">Product Type</label>
              <select
                className="form-select"
                value={currentComplaint.product_type || ''}
                onChange={(e) => handleChange('product_type', e.target.value)}
              >
                <option value="">-- Select Product Type --</option>
                <option value="API">Active Pharmaceutical Ingredient (API)</option>
                <option value="Finished Dosage Form (FDF)">Finished Dosage Form (FDF)</option>
                <option value="Excipient">Excipient</option>
                <option value="Packaging / Container">Packaging / Container</option>
              </select>
            </div>
          </div>

          {/* Row 3: Batch Number & Manufacturing Date */}
          <div className="grid grid-cols-2 gap-4">
            <div className={`form-group ${isPatched('batch_number') ? 'patched-highlight' : ''}`}>
              <label className="form-label">
                <Hash className="w-3.5 h-3.5 inline mr-1 text-slate-400" />
                Batch Number (Exact)
              </label>
              <input
                type="text"
                className="form-input font-mono font-bold text-teal-300"
                placeholder="e.g. PCM-2026-081"
                value={currentComplaint.batch_number || ''}
                onChange={(e) => handleChange('batch_number', e.target.value)}
              />
            </div>

            <div className={`form-group ${isPatched('manufacturing_date') ? 'patched-highlight' : ''}`}>
              <label className="form-label">
                <Calendar className="w-3.5 h-3.5 inline mr-1 text-slate-400" />
                Manufacturing Date
              </label>
              <input
                type="text"
                className="form-input"
                placeholder="e.g. 2025-11-15"
                value={currentComplaint.manufacturing_date || ''}
                onChange={(e) => handleChange('manufacturing_date', e.target.value)}
              />
            </div>
          </div>

          {/* Row 4: Total Quantity & Affected Quantity */}
          <div className="grid grid-cols-2 gap-4">
            <div className={`form-group ${isPatched('quantity') ? 'patched-highlight' : ''}`}>
              <label className="form-label">Total Quantity Delivered</label>
              <input
                type="text"
                className="form-input"
                placeholder="e.g. 5000 kg"
                value={currentComplaint.quantity || ''}
                onChange={(e) => handleChange('quantity', e.target.value)}
              />
            </div>

            <div className={`form-group ${isPatched('affected_quantity') ? 'patched-highlight' : ''}`}>
              <label className="form-label text-amber-400 font-medium">Affected Quantity</label>
              <input
                type="text"
                className="form-input text-amber-300 font-semibold"
                placeholder="e.g. 500 kg"
                value={currentComplaint.affected_quantity || ''}
                onChange={(e) => handleChange('affected_quantity', e.target.value)}
              />
            </div>
          </div>

          {/* Row 5: Complaint Category & Date Received */}
          <div className="grid grid-cols-2 gap-4">
            <div className={`form-group ${isPatched('complaint_category') ? 'patched-highlight' : ''}`}>
              <label className="form-label">
                <Tag className="w-3.5 h-3.5 inline mr-1 text-slate-400" />
                Complaint Category
              </label>
              <select
                className="form-select"
                value={currentComplaint.complaint_category || ''}
                onChange={(e) => handleChange('complaint_category', e.target.value)}
              >
                <option value="">-- Select Category --</option>
                <option value="Particulate / Physical Contamination">Particulate / Physical Contamination</option>
                <option value="Packaging / Physical Damage">Packaging / Physical Damage</option>
                <option value="Labeling Issue">Labeling Issue</option>
                <option value="Chemical Specification (OOS)">Chemical Specification (OOS)</option>
                <option value="Dissolution / Physical Defect">Dissolution / Physical Defect</option>
              </select>
            </div>

            <div className={`form-group ${isPatched('complaint_received_date') ? 'patched-highlight' : ''}`}>
              <label className="form-label">Complaint Received Date</label>
              <input
                type="text"
                className="form-input"
                placeholder="e.g. 2026-08-10"
                value={currentComplaint.complaint_received_date || ''}
                onChange={(e) => handleChange('complaint_received_date', e.target.value)}
              />
            </div>
          </div>

          {/* Row 6: Detailed Description */}
          <div className={`form-group ${isPatched('complaint_description') ? 'patched-highlight' : ''}`}>
            <label className="form-label">Factual Complaint Description</label>
            <textarea
              className="form-textarea"
              rows={3}
              placeholder="Describe the quality observation, physical defect, or complaint detail..."
              value={currentComplaint.complaint_description || ''}
              onChange={(e) => handleChange('complaint_description', e.target.value)}
            />
          </div>

          {/* Save Action Bar */}
          <div className="pt-2 flex items-center justify-between border-t border-slate-700">
            <div className="text-xs text-slate-400">
              {lastPatch ? (
                <span className="text-teal-400 font-medium">
                  ✓ Applied patch update to: {Object.keys(lastPatch).join(', ')}
                </span>
              ) : (
                'Fields are editable manually or via conversational chat correction.'
              )}
            </div>

            <button
              type="submit"
              className="btn-success"
              disabled={saveLoading}
            >
              {saveLoading ? (
                <>
                  <span className="spinner mr-2" />
                  Saving...
                </>
              ) : (
                <>
                  <Save className="w-4 h-4 mr-2" />
                  Save Complaint Record
                </>
              )}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
