import React, { useState, useEffect, useRef } from 'react';
import { useTranslation } from 'react-i18next';
import { 
  FileText, 
  Download, 
  AlertTriangle,
  Calendar,
  ShieldCheck,
  Upload,
  Share2,
  Trash2,
  User,
  X,
  File
} from 'lucide-react';
import { SUPPORTED_LANGUAGES } from '../i18n/config';
import { 
  getReports, 
  uploadReport, 
  downloadReport, 
  shareReport, 
  revokeReportShare,
  getAvailableDoctors,
  getStoredUser
} from '../services/api';

export default function MedicalReports() {
  const { t, i18n } = useTranslation();
  const user = getStoredUser();
  const isPatient = user?.role === 'patient';

  const [reports, setReports] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [doctors, setDoctors] = useState([]);

  // Upload state
  const fileInputRef = useRef(null);
  const [uploading, setUploading] = useState(false);
  const [uploadError, setUploadError] = useState(null);

  // Sharing state
  const [shareModalOpen, setShareModalOpen] = useState(false);
  const [activeReportId, setActiveReportId] = useState(null);
  const [selectedDoctorId, setSelectedDoctorId] = useState('');

  const MAX_FILE_SIZE = 5 * 1024 * 1024; // 5MB
  const ALLOWED_TYPES = ['application/pdf', 'image/jpeg', 'image/png'];

  const fetchData = async () => {
    try {
      setLoading(true);
      const data = await getReports();
      setReports(data);
      if (isPatient) {
        const docs = await getAvailableDoctors();
        setDoctors(docs);
        if (docs.length > 0) setSelectedDoctorId(docs[0].id.toString());
      }
    } catch (err) {
      setError(t('common.errorFetchingData') || 'Failed to load reports.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const handleFileChange = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    setUploadError(null);

    // Frontend validation
    if (!ALLOWED_TYPES.includes(file.type)) {
      setUploadError(t('reports.errorInvalidType') || "Only PDF, JPEG, and PNG files are allowed.");
      fileInputRef.current.value = null;
      return;
    }
    if (file.size > MAX_FILE_SIZE) {
      setUploadError(t('reports.errorSizeLimit') || "File exceeds the 5MB size limit.");
      fileInputRef.current.value = null;
      return;
    }

    try {
      setUploading(true);
      const newReport = await uploadReport(file);
      setReports([newReport, ...reports]);
      alert(t('reports.uploadSuccess') || "Report uploaded successfully.");
    } catch (err) {
      setUploadError(err.response?.data?.detail || "Upload failed.");
    } finally {
      setUploading(false);
      fileInputRef.current.value = null;
    }
  };

  const handleShare = async (e) => {
    e.preventDefault();
    if (!selectedDoctorId) return;
    try {
      const shareResp = await shareReport(activeReportId, parseInt(selectedDoctorId));
      // Update local state
      setReports(reports.map(r => {
        if (r.id === activeReportId) {
          const exists = r.shares?.find(s => s.doctor_id === shareResp.doctor_id);
          if (!exists) {
            return { ...r, shares: [...(r.shares || []), shareResp] };
          }
        }
        return r;
      }));
      setShareModalOpen(false);
    } catch (err) {
      alert("Failed to share report.");
    }
  };

  const handleRevoke = async (reportId, doctorId) => {
    if (!window.confirm("Are you sure you want to revoke access?")) return;
    try {
      await revokeReportShare(reportId, doctorId);
      setReports(reports.map(r => {
        if (r.id === reportId) {
          return { ...r, shares: r.shares.filter(s => s.doctor_id !== doctorId) };
        }
        return r;
      }));
    } catch (err) {
      alert("Failed to revoke share.");
    }
  };

  const formatBytes = (bytes) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  return (
    <div className="max-w-5xl mx-auto px-4 py-8">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-8">
        <div>
          <h1 className="text-2xl sm:text-3xl font-bold text-slate-900">
            {t('reports.title') || "Medical Reports"}
          </h1>
          <p className="text-slate-600 mt-1 text-sm sm:text-base">
            {t('reports.subtitle') || "Securely manage and share your health records"}
          </p>
        </div>
        
        {isPatient && (
          <div>
            <input 
              type="file" 
              ref={fileInputRef} 
              className="hidden" 
              accept=".pdf,.jpg,.jpeg,.png"
              onChange={handleFileChange}
            />
            <button
              type="button"
              disabled={uploading}
              onClick={() => fileInputRef.current?.click()}
              className="flex items-center gap-2 px-5 py-2.5 rounded-xl bg-blue-600 hover:bg-blue-700 disabled:bg-blue-400 text-white font-semibold text-sm shadow-md transition-all"
            >
              <Upload className="w-4 h-4" />
              <span>{uploading ? (t('common.uploading') || "Uploading...") : (t('reports.upload') || "Upload Report")}</span>
            </button>
          </div>
        )}
      </div>

      {uploadError && (
        <div className="bg-red-50 text-red-600 p-4 rounded-xl border border-red-200 mb-6 flex items-center">
          <AlertTriangle className="w-5 h-5 mr-2" />
          {uploadError}
        </div>
      )}
      
      {error && (
        <div className="bg-red-50 text-red-600 p-4 rounded-xl border border-red-200 mb-6">
          {error}
        </div>
      )}

      {/* Reports List */}
      <div className="space-y-4">
        {reports.length === 0 ? (
          <div className="bg-white rounded-2xl border border-slate-200 p-8 text-center shadow-sm">
            <File className="w-12 h-12 text-slate-300 mx-auto mb-3" />
            <p className="text-slate-500 font-medium">
              {isPatient ? "You haven't uploaded any reports yet." : "No reports have been shared with you."}
            </p>
          </div>
        ) : reports.map((report) => (
          <div key={report.id} className="bg-white rounded-2xl border border-slate-200 shadow-sm p-5 sm:p-6 flex flex-col sm:flex-row justify-between gap-6 hover:border-blue-300 transition-colors">
            <div className="flex items-start gap-4 flex-1">
              <div className="w-12 h-12 rounded-xl bg-indigo-50 text-indigo-700 flex items-center justify-center font-bold shrink-0">
                <FileText className="w-6 h-6" />
              </div>
              <div className="flex-1">
                <h3 className="font-bold text-slate-900 break-all">{report.original_filename}</h3>
                
                {/* Metadata */}
                <div className="flex flex-wrap items-center gap-3 text-xs text-slate-500 mt-2">
                  {!isPatient && (
                    <span className="flex items-center gap-1 font-semibold text-slate-700">
                      <User className="w-3.5 h-3.5" />
                      {report.patient_name}
                    </span>
                  )}
                  <span className="flex items-center gap-1">
                    <Calendar className="w-3.5 h-3.5" />
                    {new Date(report.uploaded_at).toLocaleDateString()}
                  </span>
                  <span className="bg-slate-100 px-2 py-0.5 rounded font-mono">
                    {formatBytes(report.file_size_bytes)}
                  </span>
                  <span className="bg-slate-100 px-2 py-0.5 rounded font-mono">
                    {report.mime_type.split('/')[1]?.toUpperCase()}
                  </span>
                </div>

                {/* Shares Info (Patient Only) */}
                {isPatient && report.shares && report.shares.length > 0 && (
                  <div className="mt-4 pt-3 border-t border-slate-100">
                    <h4 className="text-xs font-semibold text-slate-500 mb-2 uppercase tracking-wide">Shared With</h4>
                    <div className="flex flex-wrap gap-2">
                      {report.shares.map(share => (
                        <div key={share.doctor_id} className="flex items-center gap-2 bg-emerald-50 border border-emerald-200 text-emerald-800 text-xs px-3 py-1.5 rounded-lg">
                          <ShieldCheck className="w-3 h-3 text-emerald-600" />
                          <span className="font-medium">{share.doctor_name}</span>
                          <button 
                            onClick={() => handleRevoke(report.id, share.doctor_id)}
                            className="text-emerald-600 hover:text-red-600 hover:bg-red-50 p-0.5 rounded transition-colors ml-1"
                            title="Revoke Access"
                          >
                            <Trash2 className="w-3.5 h-3.5" />
                          </button>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </div>

            {/* Actions */}
            <div className="flex sm:flex-col items-center sm:items-end justify-start sm:justify-center gap-3 border-t sm:border-t-0 border-slate-100 pt-4 sm:pt-0">
              <button
                onClick={() => downloadReport(report.id, report.original_filename)}
                className="flex items-center justify-center gap-2 px-4 py-2 rounded-xl bg-blue-50 hover:bg-blue-100 text-blue-700 font-semibold text-sm transition-colors w-full sm:w-auto"
              >
                <Download className="w-4 h-4" />
                <span>Download</span>
              </button>
              
              {isPatient && (
                <button
                  onClick={() => {
                    setActiveReportId(report.id);
                    setShareModalOpen(true);
                  }}
                  className="flex items-center justify-center gap-2 px-4 py-2 rounded-xl bg-slate-50 hover:bg-slate-100 border border-slate-200 text-slate-700 font-semibold text-sm transition-colors w-full sm:w-auto"
                >
                  <Share2 className="w-4 h-4" />
                  <span>Share</span>
                </button>
              )}
            </div>
          </div>
        ))}
      </div>

      {/* Share Modal */}
      {shareModalOpen && (
        <div className="fixed inset-0 z-50 bg-black/50 backdrop-blur-sm flex items-center justify-center p-4 animate-in fade-in">
          <div className="bg-white rounded-2xl max-w-md w-full p-6 shadow-2xl border border-slate-200">
            <div className="flex items-center justify-between pb-4 border-b border-slate-100">
              <h3 className="text-lg font-bold text-slate-900">Share Report</h3>
              <button onClick={() => setShareModalOpen(false)} className="text-slate-400 hover:text-slate-600">
                <X className="w-5 h-5" />
              </button>
            </div>

            <form onSubmit={handleShare} className="mt-4 space-y-4">
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">
                  Select Doctor to grant access:
                </label>
                {doctors.length === 0 ? (
                  <p className="text-sm text-red-600">No doctors available to share with.</p>
                ) : (
                  <select
                    required
                    value={selectedDoctorId}
                    onChange={(e) => setSelectedDoctorId(e.target.value)}
                    className="w-full px-3 py-2.5 rounded-xl border border-slate-300 text-sm outline-none focus:ring-2 focus:ring-blue-500"
                  >
                    {doctors.map(doc => (
                      <option key={doc.id} value={doc.id}>
                        {doc.full_name} ({doc.specialization})
                      </option>
                    ))}
                  </select>
                )}
              </div>
              
              <div className="p-3 bg-blue-50 border border-blue-200 rounded-lg text-xs text-blue-800">
                <ShieldCheck className="w-4 h-4 inline mr-1 mb-0.5" />
                This doctor will be able to download and view this specific report. You can revoke this access at any time.
              </div>

              <div className="flex justify-end gap-3 pt-2">
                <button
                  type="button"
                  onClick={() => setShareModalOpen(false)}
                  className="px-4 py-2 rounded-xl text-slate-600 hover:bg-slate-100 text-sm font-medium"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={doctors.length === 0}
                  className="px-5 py-2 rounded-xl bg-blue-600 hover:bg-blue-700 disabled:bg-blue-400 text-white font-semibold text-sm shadow-md"
                >
                  Confirm Share
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
