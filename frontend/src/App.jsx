import React from 'react';
import { BrowserRouter, Routes, Route, useLocation } from 'react-router-dom';
import { ThemeProvider } from './context/ThemeContext';
import Navbar from './components/common/Navbar';
import LandingPage from './pages/LandingPage';
import Login from './pages/Login';
import Registration from './pages/Registration';
import PatientDashboard from './pages/PatientDashboard';
import DoctorDashboard from './pages/DoctorDashboard';
import AdminDashboard from './pages/AdminDashboard';
import PatientProfileSetup from './pages/PatientProfileSetup';
import SymptomAnalysis from './pages/SymptomAnalysis';
import DoctorRecommendation from './pages/DoctorRecommendation';
import Chatbot from './pages/Chatbot';
import Appointments from './pages/Appointments';
import MedicalReports from './pages/MedicalReports';
import EmergencyAlerts from './pages/EmergencyAlerts';
import ProfileSettings from './pages/ProfileSettings';
import VideoConsultation from './pages/VideoConsultation';

function Layout({ children }) {
  const location = useLocation();
  const isLanding = location.pathname === '/';
  const isProfileSetup = location.pathname === '/profile-setup';
  const isConsultation = location.pathname.startsWith('/consultation');

  if (isLanding || isConsultation) {
    return children;
  }

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-slate-100 flex flex-col font-sans transition-colors duration-200">
      {!isProfileSetup && <Navbar />}
      <main className="flex-1">
        {children}
      </main>
      
      {/* Footer with Non-diagnostic Disclaimer */}
      {!isProfileSetup && (
        <footer className="bg-white dark:bg-slate-900 border-t border-slate-200 dark:border-slate-800 py-6 text-center text-xs text-slate-500 dark:text-slate-400">
          <div className="max-w-7xl mx-auto px-4 space-y-1">
            <p className="font-semibold text-slate-700 dark:text-slate-200">
              AarogyaVani Multilingual Telehealth Decision-Support System
            </p>
            <p>
              Non-Diagnostic AI Notice: Designed for informational symptom triage and clinical decision-support only. In an emergency, dial 108 or 112 immediately.
            </p>
            <p className="text-[11px] text-slate-400 dark:text-slate-500">
              Supported Languages: English (eng), Telugu (tel), Hindi (hin), Marathi (mar), Kannada (kan)
            </p>
          </div>
        </footer>
      )}
    </div>
  );
}

export default function App() {
  return (
    <ThemeProvider>
      <BrowserRouter>
        <Layout>
        <Routes>
          <Route path="/" element={<LandingPage />} />
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Registration />} />
          <Route path="/profile-setup" element={<PatientProfileSetup />} />
          
          <Route path="/dashboard" element={<PatientDashboard />} />
          <Route path="/doctor" element={<DoctorDashboard />} />
          <Route path="/admin" element={<AdminDashboard />} />
          
          <Route path="/symptoms" element={<SymptomAnalysis />} />
          <Route path="/book-specialist" element={<DoctorRecommendation />} />
          <Route path="/chat" element={<Chatbot />} />
          <Route path="/appointments" element={<Appointments />} />
          <Route path="/consultation/:appointmentId" element={<VideoConsultation />} />
          <Route path="/reports" element={<MedicalReports />} />
          <Route path="/emergency" element={<EmergencyAlerts />} />
          <Route path="/profile" element={<ProfileSettings />} />
        </Routes>
      </Layout>
    </BrowserRouter>
  </ThemeProvider>
  );
}
