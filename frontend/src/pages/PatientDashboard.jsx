import React, { useState, useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { 
  Activity, 
  Calendar, 
  FileText, 
  MessageSquare, 
  AlertTriangle, 
  ArrowRight, 
  User, 
  Clock,
  LogOut,
  Settings
} from 'lucide-react';
import { getPatientDashboard, logout, getStoredUser } from '../services/api';
import { SUPPORTED_LANGUAGES } from '../i18n/config';

export default function PatientDashboard() {
  const { t, i18n } = useTranslation();
  const navigate = useNavigate();
  const currentLang = SUPPORTED_LANGUAGES[i18n.language] || SUPPORTED_LANGUAGES.eng;

  useEffect(() => {
    const user = getStoredUser();
    if (!user || user.role !== 'patient') {
      navigate('/');
    }
  }, [navigate]);

  const [dashboardData, setDashboardData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchDashboard = async () => {
      try {
        setLoading(true);
        const data = await getPatientDashboard();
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

  const { user, upcoming_appointments, recent_reports_count } = dashboardData;
  const greeting = i18n.language === 'tel' 
    ? `నమస్కారం, ${user.full_name}!` 
    : i18n.language === 'hin' 
    ? `नमस्ते, ${user.full_name}!` 
    : i18n.language === 'mar'
    ? `नमस्कार, ${user.full_name}!`
    : i18n.language === 'kan'
    ? `ನಮಸ್ಕಾರ, ${user.full_name}!`
    : `Welcome, ${user.full_name}!`;

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
      {/* Welcome Banner */}
      <div className="bg-gradient-to-r from-blue-600 to-indigo-700 rounded-3xl text-white p-6 sm:p-10 shadow-xl">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-6">
          <div>
            <span className="text-xs uppercase tracking-wider font-bold bg-white/20 px-3 py-1 rounded-full">
              {t('nav.patientDashboard')}
            </span>
            <h1 className="text-2xl sm:text-4xl font-bold mt-4">
              {greeting}
            </h1>
            <p className="text-white/80 mt-2 text-sm sm:text-base">
              {t('common.appTagline')}
            </p>
          </div>

          <div className="flex flex-col sm:flex-row gap-3">
            <Link
              to="/symptoms"
              className="flex items-center justify-center gap-2 px-6 py-3.5 rounded-2xl bg-white text-blue-700 font-bold text-sm shadow-lg hover:bg-blue-50 transition-all"
            >
              <Activity className="w-5 h-5 text-blue-600" />
              <span>{t('symptoms.analyzeButton')}</span>
            </Link>
            <button
              onClick={handleLogout}
              className="flex items-center justify-center gap-2 px-6 py-3.5 rounded-2xl bg-white/10 text-white font-bold text-sm hover:bg-white/20 transition-all border border-white/20"
            >
              <LogOut className="w-5 h-5" />
              <span>{t('nav.logout')}</span>
            </button>
          </div>
        </div>
      </div>

      {/* Quick Action Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
        <Link
          to="/symptoms"
          className="p-6 bg-white rounded-2xl border border-slate-200 hover:border-blue-400 hover:shadow-md transition-all group"
        >
          <div className="w-12 h-12 rounded-xl bg-blue-50 text-blue-600 flex items-center justify-center mb-4 group-hover:scale-110 transition-transform">
            <Activity className="w-6 h-6" />
          </div>
          <h3 className="font-bold text-slate-900 text-base">{t('nav.symptomChecker')}</h3>
          <p className="text-xs text-slate-500 mt-1">{t('symptoms.subtitle')}</p>
        </Link>

        <Link
          to="/chat"
          className="p-6 bg-white rounded-2xl border border-slate-200 hover:border-indigo-400 hover:shadow-md transition-all group"
        >
          <div className="w-12 h-12 rounded-xl bg-indigo-50 text-indigo-600 flex items-center justify-center mb-4 group-hover:scale-110 transition-transform">
            <MessageSquare className="w-6 h-6" />
          </div>
          <h3 className="font-bold text-slate-900 text-base">{t('nav.chatbot')}</h3>
          <p className="text-xs text-slate-500 mt-1">{t('chat.subtitle')}</p>
        </Link>

        <Link
          to="/appointments"
          className="p-6 bg-white rounded-2xl border border-slate-200 hover:border-emerald-400 hover:shadow-md transition-all group"
        >
          <div className="w-12 h-12 rounded-xl bg-emerald-50 text-emerald-600 flex items-center justify-center mb-4 group-hover:scale-110 transition-transform">
            <Calendar className="w-6 h-6" />
          </div>
          <h3 className="font-bold text-slate-900 text-base">{t('nav.appointments')}</h3>
          <p className="text-xs text-slate-500 mt-1">{t('appointments.subtitle')}</p>
        </Link>
        
        <Link
          to="/book-specialist"
          className="p-6 bg-white rounded-2xl border border-slate-200 hover:border-teal-400 hover:shadow-md transition-all group"
        >
          <div className="w-12 h-12 rounded-xl bg-teal-50 text-teal-600 flex items-center justify-center mb-4 group-hover:scale-110 transition-transform">
            <User className="w-6 h-6" />
          </div>
          <h3 className="font-bold text-slate-900 text-base">Find Doctors</h3>
          <p className="text-xs text-slate-500 mt-1">Book recommended specialists</p>
        </Link>

        <Link
          to="/reports"
          className="p-6 bg-white rounded-2xl border border-slate-200 hover:border-amber-400 hover:shadow-md transition-all group relative"
        >
          {recent_reports_count > 0 && (
            <span className="absolute top-4 right-4 bg-red-500 text-white text-xs font-bold w-5 h-5 flex items-center justify-center rounded-full">
              {recent_reports_count}
            </span>
          )}
          <div className="w-12 h-12 rounded-xl bg-amber-50 text-amber-600 flex items-center justify-center mb-4 group-hover:scale-110 transition-transform">
            <FileText className="w-6 h-6" />
          </div>
          <h3 className="font-bold text-slate-900 text-base">{t('nav.reports')}</h3>
          <p className="text-xs text-slate-500 mt-1">{t('reports.subtitle')}</p>
        </Link>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Upcoming Appointments Section */}
        <div className="lg:col-span-2 space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-bold text-slate-900 flex items-center gap-2">
              <Calendar className="w-5 h-5 text-blue-600" />
              {t('appointments.upcoming') || "Upcoming Appointments"}
            </h2>
            <Link to="/appointments" className="text-sm font-semibold text-blue-600 hover:text-blue-700 flex items-center">
              View All <ArrowRight className="w-4 h-4 ml-1" />
            </Link>
          </div>

          {upcoming_appointments.length === 0 ? (
            <div className="bg-white rounded-2xl border border-slate-200 p-8 text-center">
              <Calendar className="w-12 h-12 text-slate-300 mx-auto mb-3" />
              <p className="text-slate-500 font-medium">No upcoming appointments.</p>
              <Link to="/appointments" className="text-blue-600 text-sm font-semibold hover:underline mt-2 inline-block">
                Book a consultation
              </Link>
            </div>
          ) : (
            <div className="space-y-4">
              {upcoming_appointments.map(app => (
                <div key={app.id} className="bg-white rounded-2xl border border-slate-200 p-5 flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 hover:border-blue-200 transition-colors">
                  <div>
                    <h3 className="font-bold text-slate-900">{app.doctor_name}</h3>
                    <p className="text-sm text-slate-500 flex items-center gap-1 mt-1">
                      <Clock className="w-4 h-4" />
                      {new Date(app.appointment_time).toLocaleString(i18n.language, { dateStyle: 'medium', timeStyle: 'short' })}
                    </p>
                  </div>
                  <span className="px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider bg-emerald-100 text-emerald-800">
                    {app.status}
                  </span>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Profile Sidebar */}
        <div className="space-y-6">
          <div className="bg-white rounded-2xl border border-slate-200 p-6">
            <h2 className="text-lg font-bold text-slate-900 mb-4 flex items-center gap-2">
              <User className="w-5 h-5 text-blue-600" />
              {t('nav.profile') || "Profile"}
            </h2>
            <div className="space-y-3 text-sm">
              <div className="flex justify-between border-b border-slate-100 pb-2">
                <span className="text-slate-500">Name</span>
                <span className="font-semibold text-slate-900">{user.full_name}</span>
              </div>
              <div className="flex justify-between border-b border-slate-100 pb-2">
                <span className="text-slate-500">Language</span>
                <span className="font-semibold text-slate-900 uppercase">{user.preferred_language}</span>
              </div>
              {user.patient_profile?.date_of_birth && (
                <div className="flex justify-between border-b border-slate-100 pb-2">
                  <span className="text-slate-500">DOB</span>
                  <span className="font-semibold text-slate-900">{user.patient_profile.date_of_birth}</span>
                </div>
              )}
              {user.patient_profile?.gender && (
                <div className="flex justify-between border-b border-slate-100 pb-2">
                  <span className="text-slate-500">Gender</span>
                  <span className="font-semibold text-slate-900">{user.patient_profile.gender}</span>
                </div>
              )}
              {(user.patient_profile?.height_cm || user.patient_profile?.weight_kg) && (
                <div className="flex justify-between border-b border-slate-100 pb-2">
                  <span className="text-slate-500">Metrics</span>
                  <span className="font-semibold text-slate-900">
                    {user.patient_profile.height_cm ? `${user.patient_profile.height_cm}cm ` : ''}
                    {user.patient_profile.weight_kg ? `${user.patient_profile.weight_kg}kg` : ''}
                  </span>
                </div>
              )}
              {user.patient_profile?.blood_group && (
                <div className="flex justify-between border-b border-slate-100 pb-2">
                  <span className="text-slate-500">Blood</span>
                  <span className="font-semibold text-red-600">{user.patient_profile.blood_group}</span>
                </div>
              )}
              {user.patient_profile?.medical_history_notes && (
                <div className="flex justify-between border-b border-slate-100 pb-2">
                  <span className="text-slate-500">History</span>
                  <span className="font-semibold text-slate-900 text-right max-w-[150px] truncate" title={user.patient_profile.medical_history_notes}>
                    {user.patient_profile.medical_history_notes}
                  </span>
                </div>
              )}
              {user.patient_profile?.allergies?.length > 0 && (
                <div className="flex justify-between pb-2">
                  <span className="text-slate-500">Allergies</span>
                  <span className="font-semibold text-red-500 text-right">
                    {user.patient_profile.allergies.join(", ")}
                  </span>
                </div>
              )}
            </div>
            <Link to="/profile" className="w-full mt-4 flex items-center justify-center gap-2 px-4 py-2 bg-slate-50 hover:bg-slate-100 border border-slate-200 rounded-xl text-slate-700 font-semibold transition-colors">
              <Settings className="w-4 h-4" />
              Edit Profile
            </Link>
          </div>

          <div className="bg-red-50 rounded-2xl border border-red-200 p-6">
            <h2 className="text-lg font-bold text-red-700 mb-2 flex items-center gap-2">
              <AlertTriangle className="w-5 h-5" />
              Emergency
            </h2>
            <p className="text-sm text-red-600 mb-4">
              {t('emergency.bannerDesc') || "If you are experiencing severe symptoms, please seek immediate medical care."}
            </p>
            <Link to="/emergency" className="block w-full text-center px-4 py-2 bg-red-600 hover:bg-red-700 text-white rounded-xl font-bold transition-colors">
              {t('common.callEmergency') || "Emergency Guidance"}
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
}
