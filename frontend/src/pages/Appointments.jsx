import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { 
  Calendar, 
  Clock, 
  Stethoscope, 
  Video, 
  Plus, 
  User, 
  CheckCircle,
  X,
  AlertTriangle
} from 'lucide-react';
import { SUPPORTED_LANGUAGES } from '../i18n/config';
import { getAppointments, getAvailableDoctors, bookAppointment, updateAppointmentStatus, getStoredUser } from '../services/api';

export default function Appointments() {
  const navigate = useNavigate();
  const { t, i18n } = useTranslation();
  const currentLang = SUPPORTED_LANGUAGES[i18n.language] || SUPPORTED_LANGUAGES.eng;
  const user = getStoredUser();
  const isDoctor = user?.role === 'doctor';

  const [appointments, setAppointments] = useState([]);
  const [availableDoctors, setAvailableDoctors] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  
  const [isBookingModalOpen, setIsBookingModalOpen] = useState(false);
  const [newBooking, setNewBooking] = useState({
    doctor_id: '',
    date: '',
    time: '09:00',
    reason: ''
  });
  const [bookingError, setBookingError] = useState(null);

  const fetchInitialData = async () => {
    try {
      setLoading(true);
      const apps = await getAppointments();
      setAppointments(apps);
      if (!isDoctor) {
        const docs = await getAvailableDoctors();
        setAvailableDoctors(docs);
        if (docs.length > 0) {
          setNewBooking(prev => ({ ...prev, doctor_id: docs[0].id }));
        }
      }
    } catch (err) {
      setError(t('common.errorFetchingData') || "Failed to load appointments.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchInitialData();
  }, []);

  const handleBook = async (e) => {
    e.preventDefault();
    setBookingError(null);
    try {
      // Create naive local datetime string for backend parsing
      const isoTime = `${newBooking.date}T${newBooking.time}:00`;
      
      const response = await bookAppointment({
        doctor_id: parseInt(newBooking.doctor_id),
        appointment_time: new Date(isoTime).toISOString(),
        reason: newBooking.reason
      });
      
      setAppointments([response, ...appointments]);
      setIsBookingModalOpen(false);
      setNewBooking(prev => ({ ...prev, reason: '', date: '', time: '09:00' }));
    } catch (err) {
      setBookingError(err.response?.data?.detail || "Failed to book appointment. Time might be conflicting.");
    }
  };

  const handleStatusUpdate = async (id, newStatus) => {
    try {
      const updated = await updateAppointmentStatus(id, newStatus);
      setAppointments(appointments.map(app => app.id === id ? updated : app));
    } catch (err) {
      alert(err.response?.data?.detail || "Failed to update appointment status.");
    }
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
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 mb-8">
        <div>
          <h1 className="text-2xl sm:text-3xl font-bold text-slate-900 tracking-tight">
            {t('appointments.title') || "Appointments"}
          </h1>
          <p className="text-slate-600 mt-1 text-sm sm:text-base">
            {t('appointments.subtitle') || "Manage your schedule and consultations"}
          </p>
        </div>
        {!isDoctor && (
          <button
            type="button"
            onClick={() => setIsBookingModalOpen(true)}
            className="flex items-center gap-2 px-5 py-2.5 rounded-xl bg-blue-600 hover:bg-blue-700 text-white font-semibold text-sm shadow-md transition-all self-start sm:self-auto"
          >
            <Plus className="w-4 h-4" />
            <span>{t('appointments.bookNew') || "Book New Appointment"}</span>
          </button>
        )}
      </div>

      {error && (
        <div className="bg-red-50 text-red-600 p-4 rounded-xl border border-red-200 mb-6">
          <AlertTriangle className="w-6 h-6 inline mr-2" />
          {error}
        </div>
      )}

      {/* Appointments Grid */}
      <div className="space-y-4">
        {appointments.length === 0 ? (
          <div className="bg-white rounded-2xl border border-slate-200 p-8 text-center">
            <Calendar className="w-12 h-12 text-slate-300 mx-auto mb-3" />
            <p className="text-slate-500 font-medium">{t('appointments.noAppointments') || "No appointments found."}</p>
          </div>
        ) : appointments.map((appt) => (
          <div
            key={appt.id}
            className="bg-white rounded-2xl border border-slate-200 shadow-sm p-6 flex flex-col sm:flex-row sm:items-center justify-between gap-4 hover:border-blue-300 transition-all"
          >
            <div className="flex items-start gap-4">
              <div className="w-12 h-12 rounded-xl bg-blue-50 text-blue-600 flex items-center justify-center shrink-0">
                {isDoctor ? <User className="w-6 h-6" /> : <Stethoscope className="w-6 h-6" />}
              </div>
              <div>
                <h3 className="text-base font-bold text-slate-900">
                  {isDoctor ? appt.patient_name : appt.doctor_name}
                </h3>
                {!isDoctor && <p className="text-xs text-slate-500">{appt.doctor_specialization}</p>}
                {appt.reason && <p className="text-sm text-slate-700 mt-2 font-medium">{appt.reason}</p>}
                <div className="flex items-center gap-4 mt-2 text-xs text-slate-500">
                  <span className="flex items-center gap-1 font-semibold text-slate-700">
                    <Calendar className="w-3.5 h-3.5" />
                    {new Date(appt.appointment_time).toLocaleDateString()}
                  </span>
                  <span className="flex items-center gap-1">
                    <Clock className="w-3.5 h-3.5" />
                    {new Date(appt.appointment_time).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                  </span>
                </div>
              </div>
            </div>

            <div className="flex flex-col items-end gap-3 pt-3 sm:pt-0 border-t sm:border-t-0 border-slate-100">
              <span className={`px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider ${
                appt.status === 'scheduled' ? 'bg-blue-100 text-blue-800' :
                appt.status === 'pending' ? 'bg-amber-100 text-amber-800' :
                appt.status === 'completed' ? 'bg-emerald-100 text-emerald-800' :
                'bg-slate-100 text-slate-800'
              }`}>
                {appt.status}
              </span>

              <div className="flex items-center gap-2">
                {appt.status === 'scheduled' && (
                  <button
                    type="button"
                    onClick={() => navigate(`/consultation/${appt.id}`)}
                    className="flex items-center gap-1.5 px-4 py-2 rounded-xl bg-blue-600 hover:bg-blue-700 text-white text-xs font-semibold shadow-sm transition-all"
                  >
                    <Video className="w-3.5 h-3.5" />
                    <span>{t('appointments.joinCall') || "Join Call"}</span>
                  </button>
                )}

                {/* Patient Actions */}
                {!isDoctor && ['pending', 'scheduled'].includes(appt.status) && (
                  <button
                    onClick={() => handleStatusUpdate(appt.id, 'cancelled')}
                    className="px-4 py-2 rounded-xl bg-slate-100 text-slate-700 hover:bg-red-50 hover:text-red-600 text-xs font-semibold transition-all"
                  >
                    Cancel
                  </button>
                )}

                {/* Doctor Actions */}
                {isDoctor && appt.status === 'pending' && (
                  <>
                    <button
                      onClick={() => handleStatusUpdate(appt.id, 'scheduled')}
                      className="px-4 py-2 rounded-xl bg-emerald-100 text-emerald-800 hover:bg-emerald-200 text-xs font-semibold transition-all"
                    >
                      Accept
                    </button>
                    <button
                      onClick={() => handleStatusUpdate(appt.id, 'rejected')}
                      className="px-4 py-2 rounded-xl bg-red-100 text-red-800 hover:bg-red-200 text-xs font-semibold transition-all"
                    >
                      Reject
                    </button>
                  </>
                )}
                
                {isDoctor && appt.status === 'scheduled' && (
                  <button
                    onClick={() => handleStatusUpdate(appt.id, 'completed')}
                    className="px-4 py-2 rounded-xl bg-slate-100 text-slate-700 hover:bg-emerald-50 hover:text-emerald-700 text-xs font-semibold transition-all"
                  >
                    Mark Completed
                  </button>
                )}
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Booking Modal (Patient Only) */}
      {!isDoctor && isBookingModalOpen && (
        <div className="fixed inset-0 z-50 bg-black/50 backdrop-blur-sm flex items-center justify-center p-4 animate-in fade-in">
          <div className="bg-white rounded-2xl max-w-md w-full p-6 shadow-2xl border border-slate-200">
            <div className="flex items-center justify-between pb-4 border-b border-slate-100">
              <h3 className="text-lg font-bold text-slate-900">{t('appointments.bookNew') || "Book New Appointment"}</h3>
              <button onClick={() => setIsBookingModalOpen(false)} className="text-slate-400 hover:text-slate-600">
                <X className="w-5 h-5" />
              </button>
            </div>

            <form onSubmit={handleBook} className="mt-4 space-y-4">
              {bookingError && (
                 <div className="bg-red-50 text-red-600 p-3 rounded-lg text-sm border border-red-200">
                   {bookingError}
                 </div>
              )}
              
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">
                  {t('appointments.selectDoctor') || "Select Doctor"}
                </label>
                <select
                  required
                  value={newBooking.doctor_id}
                  onChange={(e) => setNewBooking({ ...newBooking, doctor_id: e.target.value })}
                  className="w-full px-3 py-2.5 rounded-xl border border-slate-300 text-sm outline-none focus:ring-2 focus:ring-blue-500"
                >
                  {availableDoctors.map(doc => (
                    <option key={doc.id} value={doc.id}>
                      {doc.full_name} ({doc.specialization}) - ₹{doc.consultation_fee}
                    </option>
                  ))}
                </select>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-sm font-medium text-slate-700 mb-1">Date</label>
                  <input
                    type="date"
                    required
                    min={new Date().toISOString().split('T')[0]}
                    value={newBooking.date}
                    onChange={(e) => setNewBooking({ ...newBooking, date: e.target.value })}
                    className="w-full px-3 py-2 rounded-xl border border-slate-300 text-sm outline-none"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-slate-700 mb-1">Time</label>
                  <input
                    type="time"
                    required
                    value={newBooking.time}
                    onChange={(e) => setNewBooking({ ...newBooking, time: e.target.value })}
                    className="w-full px-3 py-2 rounded-xl border border-slate-300 text-sm outline-none"
                  />
                </div>
              </div>

              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">
                  {t('appointments.reasonLabel') || "Reason"}
                </label>
                <textarea
                  rows={3}
                  value={newBooking.reason}
                  onChange={(e) => setNewBooking({ ...newBooking, reason: e.target.value })}
                  placeholder={t('appointments.reasonPlaceholder') || "Briefly describe your symptoms..."}
                  className="w-full p-3 rounded-xl border border-slate-300 text-sm outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>

              <div className="flex justify-end gap-3 pt-2">
                <button
                  type="button"
                  onClick={() => setIsBookingModalOpen(false)}
                  className="px-4 py-2 rounded-xl text-slate-600 hover:bg-slate-100 text-sm font-medium"
                >
                  {t('common.cancel') || "Cancel"}
                </button>
                <button
                  type="submit"
                  className="px-5 py-2 rounded-xl bg-blue-600 hover:bg-blue-700 text-white font-semibold text-sm shadow-md"
                >
                  {t('common.confirm') || "Confirm Booking"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
