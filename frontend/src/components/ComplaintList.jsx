import React, { useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { fetchComplaintsThunk, loadComplaintIntoState } from '../store/complaintSlice';
import { Database, Clock, Building2, Package, Tag, ArrowRight, RefreshCw } from 'lucide-react';

export default function ComplaintList({ onClose }) {
  const dispatch = useDispatch();
  const { savedComplaints } = useSelector((state) => state.complaint);

  useEffect(() => {
    dispatch(fetchComplaintsThunk());
  }, [dispatch]);

  const handleSelectComplaint = (complaint) => {
    dispatch(loadComplaintIntoState(complaint));
    if (onClose) onClose();
  };

  return (
    <div className="card h-full flex flex-col">
      <div className="card-header justify-between">
        <div className="card-title-group">
          <div className="icon-badge icon-badge-sky">
            <Database className="w-5 h-5 text-sky-400" />
          </div>
          <div>
            <h3 className="card-title">Saved Complaints Log</h3>
            <p className="card-subtitle">Persisted PostgreSQL records</p>
          </div>
        </div>

        <button
          type="button"
          className="btn-secondary btn-sm"
          onClick={() => dispatch(fetchComplaintsThunk())}
        >
          <RefreshCw className="w-3.5 h-3.5 mr-1" />
          Refresh
        </button>
      </div>

      <div className="card-body overflow-y-auto space-y-3 flex-1">
        {savedComplaints.length === 0 ? (
          <div className="text-center py-8 text-slate-400 text-sm">
            No saved complaints found in database.
          </div>
        ) : (
          savedComplaints.map((item) => (
            <div
              key={item.id}
              className="saved-complaint-item cursor-pointer hover:border-teal-500/50 transition-colors"
              onClick={() => handleSelectComplaint(item)}
            >
              <div className="flex items-center justify-between mb-1.5">
                <span className="font-mono text-xs font-bold text-teal-300">
                  {item.id}
                </span>
                <span className="badge badge-success text-[10px]">
                  {item.status || 'LOGGED'}
                </span>
              </div>

              <div className="text-sm font-semibold text-slate-100 flex items-center mb-1">
                <Building2 className="w-3.5 h-3.5 mr-1 text-slate-400" />
                {item.customer_name || 'Unspecified Customer'}
              </div>

              <div className="text-xs text-slate-300 flex items-center space-x-3 mb-2">
                <span>📦 {item.product_name || 'N/A'}</span>
                <span>🏷️ Batch: {item.batch_number || 'N/A'}</span>
                <span>⚖️ Qty: {item.quantity || 'N/A'}</span>
              </div>

              <p className="text-xs text-slate-400 line-clamp-2 italic">
                "{item.complaint_description}"
              </p>

              <div className="mt-2 pt-2 border-t border-slate-700/50 flex items-center justify-between text-[11px] text-slate-500">
                <span>Received: {item.complaint_received_date || 'N/A'}</span>
                <span className="text-teal-400 hover:underline flex items-center">
                  Load into Editor <ArrowRight className="w-3 h-3 ml-1" />
                </span>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
