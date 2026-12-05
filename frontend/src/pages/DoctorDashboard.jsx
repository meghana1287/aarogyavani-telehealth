import React, { useState, useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import { Link, useNavigate } from 'react-router-dom';
import { 
  Stethoscope, 
  Users, 
  AlertTriangle, 
  Clock, 
  CheckCircle, 
  FileText, 
  Languages, 
  Activity,
  Calendar,
  LogOut,
  User,
  Settings,
  Video
} from 'lucide-react';
import { getDoctorDashboard, logout, getClinicalSummary, getStoredUser } from '../services/api';
import { X } from 'lucide-react';
import { SUPPORTED_LANGUAGES } from '../i18n/config';

export default function DoctorDashboard() {
  const { t, i18n } = useTranslation();
  const navigate = useNavigate();
  const currentLang = SUPPORTED_LANGUAGES[i18n.language] || SUPPORTED_LANGUAGES.eng;

  useEffect(() => {
    const user = getStoredUser();
    if (!user || user.role !== 'doctor') {
      navigate('/');
    }
  }, [navigate]);

  const [dashboardData, setDashboardData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [selectedSummary, setSelectedSummary] = useState(null);
  const [isSummaryLoading, setIsSummaryLoading] = useState(false);
  
  const handleViewSummary = async (appId) => {
    try {
      setIsSummaryLoading(true);
      const data = await getClinicalSummary(appId);
      setSelectedSummary(data);
    } catch (err) {
      alert('Failed to load clinical summary.');
    } finally {
      setIsSummaryLoading(false);
    }
  };

  useEffect(() => {
    const fetchDashboard = async () => {
      try {
        setLoading(true);
        const data = await getDoctorDashboard();
        setDashboardData(data);
      } catch (err) {
        setError(t('common.errorFetchingData') || "Failed to load dashboard data. Please try again.");
      } finally {
        setLoading(false);
      }
    };
    fetchDashboard();
  }, [t]);

  const handleLogout = async () => {
    await logout();
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="max-w-7xl mx-auto px-4 py-8">
        <div className="bg-red-50 text-red-600 p-4 rounded-xl border border-red-200">
          <AlertTriangle className="w-6 h-6 inline mr-2" />
          {error}
        </div>
      </div>
    );
  }

  const { user, triage_queue, upcoming_appointments } = dashboardData;

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-4 bg-white p-6 rounded-2xl border border-slate-200 shadow-sm">
        <div>
          <span className="text-xs uppercase tracking-wider font-bold text-blue-600 bg-blue-50 px-3 py-1 rounded-full border border-blue-200">
            {t('nav.doctorDashboard') || "Doctor Dashboard"}
          </span>
          <h1 className="text-2xl sm:text-3xl font-bold text-slate-900 mt-4">
            {user.full_name}
          </h1>
          <div className="text-slate-500 text-sm mt-1 flex flex-wrap items-center gap-4">
             <span className="flex items-center gap-1">
               <Stethoscope className="w-4 h-4" />
               {user.doctor_profile?.specialization || "General Medicine"}
             </span>
             <span className="flex items-center gap-1">
               <Languages className="w-4 h-4" />
               {(user.doctor_profile?.languages_spoken || []).map(l => t(`languages.${l}`)).join(', ') || t(`languages.${user.preferred_language}`)}
             </span>
          </div>
        </div>

        <div className="flex flex-col items-end gap-3">
          <span className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-emerald-50 text-emerald-700 text-xs font-bold border border-emerald-200">
            <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></span>
            Available for Consultations
          </span>
          <button
            onClick={handleLogout}
            className="flex items-center gap-2 px-4 py-2 rounded-xl bg-slate-100 text-slate-700 font-bold text-sm hover:bg-slate-200 transition-all border border-slate-200"
          >
            <LogOut className="w-4 h-4" />
            <span>{t('nav.logout')}</span>
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        
        {/* Main Content Area */}
        <div className="lg:col-span-2 space-y-8">
          
          {/* Patient Triage Queue */}
          <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-6">
            <div className="flex items-center justify-between pb-4 border-b border-slate-100 mb-6">
              <div className="flex items-center gap-2">
                <Users className="w-5 h-5 text-blue-600" />
                <h2 className="text-lg font-bold text-slate-900">
                  Live Patient Symptom Triage Queue
                </h2>
              </div>
              <span className="text-xs font-semibold text-slate-500 bg-slate-100 px-2.5 py-1 rounded-full">
                {triage_queue.length} Active Patients
              </span>
            </div>

            {triage_queue.length === 0 ? (
              <div className="text-center py-8">
                <CheckCircle className="w-12 h-12 text-emerald-300 mx-auto mb-3" />
                <p className="text-slate-500 font-medium">Triage queue is empty.</p>
              </div>
            ) : (
              <div className="space-y-4">
                {triage_queue.map((patient) => {
                  const isEmergency = patient.triage_level === 'emergency';
                  const isModerate = patient.triage_level === 'moderate';

                  return (
                    <div
                      key={patient.id}
                      className={`p-5 rounded-2xl border transition-all ${
                        isEmergency
                          ? 'bg-red-50/70 border-red-300 shadow-sm'
                          : isModerate
                          ? 'bg-amber-50/50 border-amber-200'
                          : 'bg-slate-50 border-slate-200'
                      }`}
                    >
                      <div className="flex flex-wrap items-center justify-between gap-3 pb-3 border-b border-slate-200/60">
                        <div className="flex flex-col gap-1">
                          <div className="flex items-center gap-3">
                            <span className="font-bold text-slate-900 text-base">
                              {patient.patient_name} <span className="text-sm text-slate-500 font-normal">({patient.age === 'N/A' ? 'DOB Unknown' : `DOB: ${patient.age}`})</span>
                            </span>
                            <span className="text-xs text-slate-500 flex items-center gap-1">
                              <Clock className="w-3.5 h-3.5" />
                              {(() => { const d = new Date(patient.time_ago); return isNaN(d) ? patient.time_ago : d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }); })()}
                            </span>
                          </div>
                          <div className="flex gap-2 text-[11px] font-medium text-slate-500 uppercase tracking-wider">
                            {patient.height_cm && <span>Height: {patient.height_cm}cm</span>}
                            {patient.height_cm && patient.weight_kg && <span>&bull;</span>}
                            {patient.weight_kg && <span>Weight: {patient.weight_kg}kg</span>}
                            {patient.blood_group && <span>&bull;</span>}
                            {patient.blood_group && <span>Blood: {patient.blood_group}</span>}
                          </div>
                        </div>

                        <span className={`px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider ${
                          isEmergency
                            ? 'bg-red-600 text-white animate-pulse'
                            : isModerate
                            ? 'bg-amber-100 text-amber-800'
                            : 'bg-emerald-100 text-emerald-800'
                        }`}>
                          {patient.triage_level}
                        </span>
                      </div>

                      {/* Medical History */}
                      {(patient.medical_history_notes || (patient.allergies && patient.allergies.length > 0)) && (
                        <div className="mt-3 p-3 bg-white/50 rounded-lg border border-slate-200/50">
                          <span className="text-[11px] font-bold uppercase tracking-wider text-slate-400 block mb-1">
                            Medical Profile & Allergies
                          </span>
                          <p className="text-sm text-slate-700">
                            {patient.medical_history_notes || 'No history provided.'}
                          </p>
                          {patient.allergies && patient.allergies.length > 0 && (
                            <div className="flex flex-wrap gap-1 mt-2">
                              {patient.allergies.map((allergy, idx) => (
                                <span key={idx} className="px-2 py-0.5 rounded bg-red-50 text-red-700 text-[10px] font-bold uppercase border border-red-100">
                                  {allergy}
                                </span>
                              ))}
                            </div>
                          )}
                        </div>
                      )}

                      {/* Dual Presentation */}
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mt-4">
                        <div className="p-3 bg-white rounded-xl border border-slate-200">
                          <span className="text-[11px] font-bold uppercase tracking-wider text-slate-400 block mb-1">
                            Patient Spoken Narrative ({patient.input_language})
                          </span>
                          <p className="text-sm text-slate-800 italic">
                            "{patient.native_transcript}"
                          </p>
                        </div>

                        <div className="p-3 bg-white rounded-xl border border-slate-200">
                          <span className="text-[11px] font-bold uppercase tracking-wider text-slate-400 block mb-1">
                            Preliminary AI Analysis
                          </span>
                          <div className="flex flex-wrap gap-1.5 mt-1">
                            <span className="px-2 py-0.5 rounded bg-blue-50 text-blue-700 text-sm font-bold">
                              {patient.canonical_symptoms[0]}
                            </span>
                          </div>
                        </div>
                      </div>

                      <div className="flex items-center justify-between mt-4 pt-3 border-t border-slate-200/60">
                        <div className="text-sm font-medium text-slate-600">
                          Status: <span className="uppercase text-emerald-600 font-bold tracking-wider text-xs">Pending</span>
                        </div>
                        <button
                          type="button"
                          onClick={() => navigate(`/consultation/${patient.id}`)}
                          className="px-4 py-2 rounded-xl bg-blue-600 hover:bg-blue-700 text-white text-xs font-semibold shadow-sm transition-all flex items-center gap-1.5"
                        >
                          <Video className="w-3.5 h-3.5" />
                          Start Consultation
                        </button>
                      </div>
                    </div>
                  );
                })}
              </div>
            )}
          </div>
        </div>

        {/* Sidebar */}
        <div className="space-y-6">
          
          {/* Upcoming Appointments */}
          <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-bold text-slate-900 flex items-center gap-2">
                <Calendar className="w-5 h-5 text-blue-600" />
                Scheduled Consultations
              </h2>
            </div>
            
            {upcoming_appointments.length === 0 ? (
              <p className="text-sm text-slate-500 text-center py-4">No appointments scheduled today.</p>
            ) : (
              <div className="space-y-3">
                {upcoming_appointments.map(app => (
                  <div key={app.id} className="p-3 rounded-xl border border-slate-100 bg-slate-50 hover:bg-slate-100 transition-colors">
                    <div className="flex justify-between items-start mb-1">
                      <span className="font-semibold text-slate-900 text-sm">{app.patient_name}</span>
                      <span className="text-xs bg-emerald-100 text-emerald-800 px-2 py-0.5 rounded-full uppercase font-bold tracking-wider">{app.status}</span>
                    </div>
                    <div className="flex items-center justify-between mt-2 pt-2 border-t border-slate-200/50">
                      <div className="text-xs text-slate-500 flex items-center gap-1">
                        <Clock className="w-3.5 h-3.5" />
                        {new Date(app.appointment_time).toLocaleTimeString(i18n.language, { hour: '2-digit', minute: '2-digit' })}
                      </div>
                      {app.status === 'scheduled' && (
                        <button
                          onClick={() => navigate(`/consultation/${app.id}`)}
                          className="px-2.5 py-1 rounded-lg bg-blue-600 hover:bg-blue-700 text-white text-[11px] font-semibold transition-all flex items-center gap-1"
                        >
                          <Video className="w-3 h-3" />
                          Join Call
                        </button>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            )}
            
            <Link to="/appointments" className="block text-center text-sm font-semibold text-blue-600 hover:text-blue-700 mt-4 pt-4 border-t border-slate-100">
              Manage Appointments
            </Link>
          </div>
          
        </div>
      </div>

      {selectedSummary && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/50 backdrop-blur-sm animate-in fade-in">
          <div className="bg-white rounded-2xl w-full max-w-2xl max-h-[90vh] overflow-y-auto shadow-2xl flex flex-col">
            <div className="sticky top-0 bg-white border-b border-slate-200 px-6 py-4 flex items-center justify-between z-10">
              <h2 className="text-xl font-bold text-slate-900 flex items-center gap-2">
                <FileText className="w-5 h-5 text-blue-600" />
                Clinical AI Summary
              </h2>
              <button onClick={() => setSelectedSummary(null)} className="p-2 hover:bg-slate-100 rounded-full transition-colors">
                <X className="w-5 h-5 text-slate-500" />
              </button>
            </div>
            
            <div className="p-6 space-y-6">
              {/* Disclaimer */}
              <div className="bg-amber-50 border border-amber-200 p-4 rounded-xl flex gap-3 text-amber-800">
                <AlertTriangle className="w-5 h-5 shrink-0 mt-0.5" />
                <div className="text-sm">
                  <strong>Preliminary AI Prediction:</strong> This information is generated by the AarogyaVani AI system and is not a confirmed medical diagnosis.
                </div>
              </div>

              {/* Patient Information */}
              <div>
                <h3 className="text-sm font-bold text-slate-400 uppercase tracking-wider mb-3">Patient Information</h3>
                <div className="grid grid-cols-2 gap-4 text-sm bg-slate-50 p-4 rounded-xl border border-slate-100">
                  <div><span className="text-slate-500 block text-xs">Name</span><span className="font-semibold">{selectedSummary.patient.name}</span></div>
                  <div><span className="text-slate-500 block text-xs">Age / Gender</span><span className="font-semibold">{selectedSummary.patient.age || '-'} / {selectedSummary.patient.gender || '-'}</span></div>
                  <div><span className="text-slate-500 block text-xs">Height / Weight</span><span className="font-semibold">{selectedSummary.patient.height_cm ? `${selectedSummary.patient.height_cm} cm` : '-'} / {selectedSummary.patient.weight_kg ? `${selectedSummary.patient.weight_kg} kg` : '-'}</span></div>
                  <div><span className="text-slate-500 block text-xs">Preferred Language</span><span className="font-semibold">{selectedSummary.patient.preferred_language}</span></div>
                  <div className="col-span-2"><span className="text-slate-500 block text-xs">Previous Health Conditions</span><span className="font-semibold">{selectedSummary.patient.previous_health_conditions || 'None reported'}</span></div>
                  <div className="col-span-2"><span className="text-slate-500 block text-xs">Allergies</span><span className="font-semibold">{selectedSummary.patient.allergies?.length ? selectedSummary.patient.allergies.join(', ') : 'None reported'}</span></div>
                </div>
              </div>

              {/* Symptom Information */}
              {selectedSummary.symptoms && (
                <div>
                  <h3 className="text-sm font-bold text-slate-400 uppercase tracking-wider mb-3">Symptom Information</h3>
                  <div className="bg-slate-50 p-4 rounded-xl border border-slate-100 text-sm space-y-3">
                    <div><span className="text-slate-500 block text-xs">Original Input ({selectedSummary.symptoms.language})</span><p className="font-medium mt-1">"{selectedSummary.symptoms.original_input}"</p></div>
                    {selectedSummary.symptoms.normalized_symptoms?.length > 0 && (
                      <div><span className="text-slate-500 block text-xs">Normalized Symptoms</span>
                      <div className="flex flex-wrap gap-1 mt-1">
                        {selectedSummary.symptoms.normalized_symptoms.map((s, i) => <span key={i} className="bg-blue-100 text-blue-800 text-[10px] uppercase font-bold px-2 py-0.5 rounded">{s}</span>)}
                      </div></div>
                    )}
                    <div><span className="text-slate-500 block text-xs">Analysis Timestamp</span><span className="font-mono text-xs">{new Date(selectedSummary.symptoms.timestamp).toLocaleString()}</span></div>
                  </div>
                </div>
              )}

              {/* AI Analysis */}
              {selectedSummary.ai_analysis && (
                <div>
                  <h3 className="text-sm font-bold text-slate-400 uppercase tracking-wider mb-3">AI Analysis Result</h3>
                  <div className={`p-4 rounded-xl border text-sm ${selectedSummary.ai_analysis.urgency === 'emergency' ? 'bg-red-50 border-red-200' : 'bg-blue-50 border-blue-100'}`}>
                    <div className="grid grid-cols-2 gap-4">
                      <div className="col-span-2"><span className="text-slate-500 block text-xs">Predicted Condition</span><span className="font-bold text-lg text-slate-900">{selectedSummary.ai_analysis.predicted_condition}</span></div>
                      <div><span className="text-slate-500 block text-xs">Confidence</span><span className="font-semibold">{(selectedSummary.ai_analysis.confidence * 100).toFixed(1)}%</span></div>
                      <div><span className="text-slate-500 block text-xs">Recommended Specialization</span><span className="font-semibold">{selectedSummary.ai_analysis.recommended_specialization || '-'}</span></div>
                      <div>
                        <span className="text-slate-500 block text-xs">Urgency Level</span>
                        <span className={`font-bold uppercase text-[10px] px-2 py-0.5 rounded ${selectedSummary.ai_analysis.urgency === 'emergency' ? 'bg-red-200 text-red-900' : 'bg-blue-200 text-blue-900'}`}>
                          {selectedSummary.ai_analysis.urgency || 'routine'}
                        </span>
                      </div>
                      {selectedSummary.ai_analysis.urgency_reason && (
                        <div className="col-span-2"><span className="text-slate-500 block text-xs">Urgency Reason</span><span className="font-semibold text-red-800">{selectedSummary.ai_analysis.urgency_reason}</span></div>
                      )}
                    </div>
                  </div>
                </div>
              )}

            </div>
          </div>
        </div>
      )}
    </div>
  );

}
