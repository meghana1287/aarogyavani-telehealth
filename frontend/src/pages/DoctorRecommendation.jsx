import React, { useState, useEffect } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { User, Calendar, Clock, ArrowRight, Activity, ShieldAlert, CheckCircle2, ChevronRight } from 'lucide-react';
import { getAvailableDoctors, bookAppointment } from '../services/api';

export default function DoctorRecommendation() {
  const { t } = useTranslation();
  const location = useLocation();
  const navigate = useNavigate();
  
  const [doctors, setDoctors] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  
  // Get data passed from SymptomAnalysis
  const stateData = location.state || {};
  const mlData = stateData.analysisResult || null;
  
  const recommendedSpecialty = stateData.specialty || mlData?.recommendedSpecialization || "General Physician";
  const recommendedCondition = stateData.condition || mlData?.conditions?.[0]?.name || "";
  const originalInput = stateData.originalInput || mlData?.originalInput || "";
  
  const [bookingForm, setBookingForm] = useState({
    doctorId: '',
    date: '',
    time: '',
    reason: recommendedCondition ? `Checking for: ${recommendedCondition}` : '',
  });
  
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [bookingError, setBookingError] = useState('');

  useEffect(() => {
    fetchDoctors();
  }, []);

  const fetchDoctors = async () => {
    try {
      const data = await getAvailableDoctors();
      setDoctors(data);
      
      // Auto-select a doctor matching the specialty if any
      const matching = data.filter(d => d.specialization === recommendedSpecialty);
      if (matching.length > 0) {
        setBookingForm(prev => ({ ...prev, doctorId: matching[0].id }));
      }
    } catch (err) {
      console.error("Failed to load doctors", err);
    } finally {
      setIsLoading(false);
    }
  };

  const handleBook = async (e) => {
    e.preventDefault();
    setBookingError('');
    setIsSubmitting(true);
    
    try {
      const appointmentTime = `${bookingForm.date}T${bookingForm.time}:00`;
      
      await bookAppointment({
        doctor_id: parseInt(bookingForm.doctorId),
        appointment_time: new Date(appointmentTime).toISOString(),
        reason: bookingForm.reason,
        symptoms_summary: originalInput || null,
        predicted_condition: recommendedCondition || null,
        // symptom_analysis_id could be added if we returned it from the API
      });
      
      alert("Appointment successfully booked!");
      navigate('/dashboard');
      
    } catch (err) {
      setBookingError(err.response?.data?.detail || "Failed to book appointment.");
    } finally {
      setIsSubmitting(false);
    }
  };

  // Filter matched doctors
  const matchedDoctors = doctors.filter(d => d.specialization === recommendedSpecialty);

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 animate-in fade-in">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-slate-900 flex items-center gap-2">
          <Activity className="w-6 h-6 text-blue-600" />
          Doctor Recommendation
        </h1>
        <p className="text-slate-600 mt-2 text-sm sm:text-base">
          Based on the symptoms entered, the demo system identified a possible condition. A qualified doctor should evaluate the patient.
        </p>
      </div>
      
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Left Column: Symptom Summary & Doctors */}
        <div className="lg:col-span-2 space-y-6">
          
          {mlData && (
            <div className={`p-5 rounded-2xl border shadow-sm ${mlData.isEmergency ? 'bg-red-50 border-red-300' : 'bg-blue-50 border-blue-200'}`}>
              <div className="flex items-center gap-2 mb-2">
                {mlData.isEmergency ? <ShieldAlert className="w-5 h-5 text-red-600" /> : <CheckCircle2 className="w-5 h-5 text-blue-600" />}
                <h3 className={`font-bold ${mlData.isEmergency ? 'text-red-900' : 'text-blue-900'}`}>
                  Analysis Result: {mlData.conditions[0]?.name}
                </h3>
              </div>
              <p className="text-sm text-slate-700">
                Confidence: <span className="font-semibold">{mlData.conditions[0]?.prob}</span>
              </p>
              <p className="text-xs text-slate-500 mt-2 italic">
                {mlData.disclaimer}
              </p>
            </div>
          )}

          <div className="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm">
            <h2 className="text-lg font-bold text-slate-900 mb-1">
              Recommended Specialization
            </h2>
            <div className="inline-block mt-2 px-4 py-2 bg-emerald-100 text-emerald-800 rounded-xl font-bold tracking-wide">
              {recommendedSpecialty}
            </div>
            
            <h3 className="mt-8 mb-4 font-bold text-slate-900 text-base">
              Available Specialists ({matchedDoctors.length})
            </h3>
            
            {isLoading ? (
              <div className="animate-pulse flex space-x-4">
                <div className="flex-1 space-y-4 py-1">
                  <div className="h-4 bg-slate-200 rounded w-3/4"></div>
                  <div className="space-y-2">
                    <div className="h-4 bg-slate-200 rounded"></div>
                    <div className="h-4 bg-slate-200 rounded w-5/6"></div>
                  </div>
                </div>
              </div>
            ) : (
              <div className="space-y-4">
                {matchedDoctors.length > 0 ? (
                  matchedDoctors.map(doc => (
                    <div key={doc.id} 
                         className={`relative p-4 rounded-xl border-2 transition-all cursor-pointer ${bookingForm.doctorId == doc.id ? 'border-blue-600 bg-blue-50' : 'border-slate-100 hover:border-blue-300'}`}
                         onClick={() => setBookingForm({...bookingForm, doctorId: doc.id})}>
                      <div className="absolute top-3 right-3">
                        <span className="text-[10px] font-bold tracking-widest text-slate-400 uppercase border border-slate-200 px-1.5 py-0.5 rounded bg-white">
                          Demo Profile
                        </span>
                      </div>
                      <div className="flex justify-between items-start">
                        <div className="pr-16">
                          <h4 className="font-bold text-slate-900">{doc.full_name}</h4>
                          <p className="text-sm font-medium text-blue-700">{doc.specialization} &bull; {doc.experience_years} yrs exp &bull; ⭐ {doc.rating}</p>
                          <p className="text-xs text-slate-600 mt-1 font-medium">🏥 {doc.hospital_clinic}, {doc.city}</p>
                          <p className="text-xs text-slate-500 mt-1">Available: {doc.available_days?.join(", ")} | {doc.consultation_type}</p>
                          <p className="text-xs text-slate-500 mt-1 line-clamp-1">{doc.bio}</p>
                        </div>
                        <span className="bg-blue-100 text-blue-800 text-xs font-bold px-2 py-1 rounded self-end mb-1">
                          ₹{doc.consultation_fee}
                        </span>
                      </div>
                    </div>
                  ))
                ) : (
                  <div className="p-4 bg-amber-50 rounded-xl border border-amber-200 text-amber-800 text-sm">
                    No available demo doctors in this specialty right now.
                  </div>
                )}
              </div>
            )}
          </div>
        </div>

        {/* Right Column: Booking Form */}
        <div className="lg:col-span-1">
          <div className="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm sticky top-6">
            <h2 className="text-lg font-bold text-slate-900 mb-4">Book Appointment</h2>
            
            <form onSubmit={handleBook} className="space-y-4">
              {bookingError && (
                 <div className="bg-red-50 text-red-600 p-3 rounded-lg text-sm border border-red-200">
                   {bookingError}
                 </div>
              )}
              
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">
                  Doctor
                </label>
                <select
                  required
                  value={bookingForm.doctorId}
                  onChange={(e) => setBookingForm({ ...bookingForm, doctorId: e.target.value })}
                  className="w-full px-3 py-2.5 rounded-xl border border-slate-300 text-sm outline-none focus:ring-2 focus:ring-blue-500"
                >
                  <option value="" disabled>Select a doctor...</option>
                  {matchedDoctors.map(doc => (
                    <option key={doc.id} value={doc.id}>
                      {doc.full_name} ({doc.specialization})
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">Date</label>
                <input
                  type="date"
                  required
                  min={new Date().toISOString().split('T')[0]}
                  value={bookingForm.date}
                  onChange={(e) => setBookingForm({ ...bookingForm, date: e.target.value })}
                  className="w-full px-3 py-2 rounded-xl border border-slate-300 text-sm outline-none"
                />
              </div>
              
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">Time</label>
                <input
                  type="time"
                  required
                  value={bookingForm.time}
                  onChange={(e) => setBookingForm({ ...bookingForm, time: e.target.value })}
                  className="w-full px-3 py-2 rounded-xl border border-slate-300 text-sm outline-none"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">
                  Reason / Symptoms
                </label>
                <textarea
                  rows={3}
                  required
                  value={bookingForm.reason}
                  onChange={(e) => setBookingForm({ ...bookingForm, reason: e.target.value })}
                  className="w-full p-3 rounded-xl border border-slate-300 text-sm outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>

              <button
                type="submit"
                disabled={isSubmitting || !bookingForm.doctorId}
                className="w-full flex items-center justify-center gap-2 py-3 rounded-xl bg-blue-600 hover:bg-blue-700 text-white font-semibold shadow-md disabled:opacity-50 transition-all"
              >
                {isSubmitting ? "Booking..." : "Confirm Booking"}
                <ArrowRight className="w-4 h-4" />
              </button>
            </form>
          </div>
        </div>
      </div>
    </div>
  );
}
