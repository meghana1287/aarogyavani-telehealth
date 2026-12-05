import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import {
  Activity, Lock, Mail, User, Phone, ArrowRight,
  Stethoscope, AlertCircle, CheckCircle, Loader2
} from 'lucide-react';
import { SUPPORTED_LANGUAGES } from '../i18n/config';
import { registerPatient, registerDoctor, registerAdmin, storeAuthTokens, STORAGE_KEYS } from '../services/api';

export default function Registration() {
  const { t, i18n } = useTranslation();
  const navigate = useNavigate();
  const [role, setRole] = useState('patient');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  const [formData, setFormData] = useState({
    fullName: '',
    email: '',
    phone: '',
    password: '',
    licenseNumber: '',
    specialization: '',
    qualification: '',
    yearsOfExperience: '',
    preferredLanguage: i18n.language || 'eng',
  });

  const handleChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
    setError('');
  };

  const handleRoleChange = (newRole) => {
    setRole(newRole);
    setError('');
    setSuccess('');
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setSuccess('');
    setLoading(true);

    try {
      let data;

      if (role === 'patient') {
        data = await registerPatient({
          full_name: formData.fullName,
          email: formData.email,
          phone: formData.phone || undefined,
          password: formData.password,
          preferred_language: formData.preferredLanguage,
        });
      } else if (role === 'admin') {
        data = await registerAdmin({
          email: formData.email,
          password: formData.password,
        });
      } else {
        if (!formData.licenseNumber || !formData.specialization || !formData.qualification) {
          setError(t('auth.errorDoctorFields', 'Please fill in all doctor-specific fields.'));
          setLoading(false);
          return;
        }
        data = await registerDoctor({
          full_name: formData.fullName,
          email: formData.email,
          phone: formData.phone || undefined,
          password: formData.password,
          preferred_language: formData.preferredLanguage,
          license_number: formData.licenseNumber,
          specialization: formData.specialization,
          qualification: formData.qualification,
          years_of_experience: formData.yearsOfExperience
            ? parseInt(formData.yearsOfExperience, 10)
            : undefined,
        });
      }

      // Store tokens
      localStorage.setItem(STORAGE_KEYS.ACCESS_TOKEN, data.access_token);
      if (data.refresh_token) {
        localStorage.setItem(STORAGE_KEYS.REFRESH_TOKEN, data.refresh_token);
      }

      // Apply preferred language from form
      if (formData.preferredLanguage !== i18n.language) {
        i18n.changeLanguage(formData.preferredLanguage);
      }

      setSuccess(t('auth.registerSuccess', 'Account created! Redirecting…'));

      // Brief delay so user sees the success message
      setTimeout(() => {
        if (data.role === 'admin') navigate('/admin');
        else if (data.role === 'doctor') navigate('/doctor');
        else navigate('/profile-setup');
      }, 1000);
    } catch (err) {
      const detail = err?.response?.data?.detail;
      if (typeof detail === 'string') {
        setError(detail);
      } else if (err?.response?.status === 400) {
        setError(t('auth.errorEmailTaken', 'An account with this email already exists.'));
      } else if (!err?.response) {
        setError(t('auth.errorNetwork', 'Unable to connect to server. Is the backend running?'));
      } else {
        setError(t('auth.errorGeneric', 'Registration failed. Please try again.'));
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-[calc(100vh-4rem)] flex items-center justify-center p-4 bg-gradient-to-b from-blue-50/50 to-slate-100">
      <div className="max-w-lg w-full bg-white rounded-2xl shadow-xl border border-slate-200 p-8 my-6">
        <div className="text-center mb-6">
          <div className="w-14 h-14 rounded-2xl bg-blue-600 text-white flex items-center justify-center mx-auto mb-3 shadow-lg shadow-blue-500/30">
            <Activity className="w-8 h-8" />
          </div>
          <h1 className="text-2xl font-bold text-slate-900">{t('auth.registerTitle')}</h1>
          <p className="text-sm text-slate-500 mt-1">{t('auth.registerSubtitle')}</p>
        </div>

        {/* Role Selection */}
        <div className="grid grid-cols-3 gap-1 p-1 bg-slate-100 rounded-xl mb-6">
          <button
            type="button"
            onClick={() => handleRoleChange('patient')}
            className={`py-2.5 rounded-lg text-sm font-semibold transition-all ${
              role === 'patient'
                ? 'bg-white text-blue-700 shadow-sm'
                : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            {t('auth.patientRole')}
          </button>
          <button
            type="button"
            onClick={() => handleRoleChange('doctor')}
            className={`py-2.5 rounded-lg text-sm font-semibold transition-all ${
              role === 'doctor'
                ? 'bg-white text-emerald-700 shadow-sm'
                : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            {t('auth.doctorRole')}
          </button>
          <button
            type="button"
            onClick={() => handleRoleChange('admin')}
            className={`py-2.5 rounded-lg text-sm font-semibold transition-all ${
              role === 'admin'
                ? 'bg-white text-violet-700 shadow-sm'
                : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            Admin
          </button>
        </div>

        {/* Error / Success Banners */}
        {error && (
          <div className="mb-4 flex items-start gap-2 p-3 bg-red-50 border border-red-200 rounded-xl text-sm text-red-700">
            <AlertCircle className="w-4 h-4 mt-0.5 shrink-0" />
            <span>{error}</span>
          </div>
        )}
        {success && (
          <div className="mb-4 flex items-start gap-2 p-3 bg-green-50 border border-green-200 rounded-xl text-sm text-green-700">
            <CheckCircle className="w-4 h-4 mt-0.5 shrink-0" />
            <span>{success}</span>
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          {/* Full Name */}
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">
              {t('auth.fullName')}
            </label>
            <div className="relative">
              <User className="w-5 h-5 text-slate-400 absolute left-3 top-3" />
              <input
                type="text"
                required
                name="fullName"
                value={formData.fullName}
                onChange={handleChange}
                placeholder="Ramesh Kumar"
                className="w-full pl-10 pr-4 py-2.5 rounded-xl border border-slate-300 focus:ring-2 focus:ring-blue-500 text-sm outline-none"
              />
            </div>
          </div>

          {/* Email + Phone */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">
                {t('auth.email')}
              </label>
              <div className="relative">
                <Mail className="w-5 h-5 text-slate-400 absolute left-3 top-3" />
                <input
                  type="email"
                  required
                  name="email"
                  value={formData.email}
                  onChange={handleChange}
                  placeholder="ramesh@example.com"
                  className="w-full pl-10 pr-4 py-2.5 rounded-xl border border-slate-300 focus:ring-2 focus:ring-blue-500 text-sm outline-none"
                />
              </div>
            </div>

            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">
                {t('auth.phone')}
              </label>
              <div className="relative">
                <Phone className="w-5 h-5 text-slate-400 absolute left-3 top-3" />
                <input
                  type="tel"
                  name="phone"
                  value={formData.phone}
                  onChange={handleChange}
                  placeholder="+91 98765 43210"
                  className="w-full pl-10 pr-4 py-2.5 rounded-xl border border-slate-300 focus:ring-2 focus:ring-blue-500 text-sm outline-none"
                />
              </div>
            </div>
          </div>

          {/* Doctor-specific fields */}
          {role === 'doctor' && (
            <div className="space-y-3 p-4 bg-blue-50/50 rounded-xl border border-blue-100">
              <p className="text-xs font-semibold text-blue-600 uppercase tracking-wide">
                Doctor Details
              </p>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <div>
                  <label className="block text-sm font-medium text-slate-700 mb-1">
                    {t('auth.licenseNumber')}
                  </label>
                  <div className="relative">
                    <Stethoscope className="w-5 h-5 text-slate-400 absolute left-3 top-3" />
                    <input
                      type="text"
                      required={role === 'doctor'}
                      name="licenseNumber"
                      value={formData.licenseNumber}
                      onChange={handleChange}
                      placeholder="MCI-123456"
                      className="w-full pl-10 pr-4 py-2.5 rounded-xl border border-slate-300 focus:ring-2 focus:ring-blue-500 text-sm outline-none bg-white"
                    />
                  </div>
                </div>

                <div>
                  <label className="block text-sm font-medium text-slate-700 mb-1">
                    {t('auth.specialization')}
                  </label>
                  <input
                    type="text"
                    required={role === 'doctor'}
                    name="specialization"
                    value={formData.specialization}
                    onChange={handleChange}
                    placeholder="General Medicine"
                    className="w-full px-4 py-2.5 rounded-xl border border-slate-300 focus:ring-2 focus:ring-blue-500 text-sm outline-none bg-white"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-slate-700 mb-1">
                    Qualification
                  </label>
                  <input
                    type="text"
                    required={role === 'doctor'}
                    name="qualification"
                    value={formData.qualification}
                    onChange={handleChange}
                    placeholder="MBBS, MD"
                    className="w-full px-4 py-2.5 rounded-xl border border-slate-300 focus:ring-2 focus:ring-blue-500 text-sm outline-none bg-white"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-slate-700 mb-1">
                    Years of Experience
                  </label>
                  <input
                    type="number"
                    min="0"
                    max="60"
                    name="yearsOfExperience"
                    value={formData.yearsOfExperience}
                    onChange={handleChange}
                    placeholder="5"
                    className="w-full px-4 py-2.5 rounded-xl border border-slate-300 focus:ring-2 focus:ring-blue-500 text-sm outline-none bg-white"
                  />
                </div>
              </div>
            </div>
          )}

          {/* Preferred Language */}
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">
              {t('auth.preferredLanguage')}
            </label>
            <select
              name="preferredLanguage"
              value={formData.preferredLanguage}
              onChange={handleChange}
              className="w-full px-4 py-2.5 rounded-xl border border-slate-300 focus:ring-2 focus:ring-blue-500 text-sm outline-none bg-white"
            >
              {Object.values(SUPPORTED_LANGUAGES).map((lang) => (
                <option key={lang.code} value={lang.code}>
                  {lang.nativeLabel} ({lang.label})
                </option>
              ))}
            </select>
          </div>

          {/* Password */}
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">
              {t('auth.password')}
            </label>
            <div className="relative">
              <Lock className="w-5 h-5 text-slate-400 absolute left-3 top-3" />
              <input
                type="password"
                required
                minLength={8}
                name="password"
                value={formData.password}
                onChange={handleChange}
                placeholder="••••••••"
                className="w-full pl-10 pr-4 py-2.5 rounded-xl border border-slate-300 focus:ring-2 focus:ring-blue-500 text-sm outline-none"
              />
            </div>
            <p className="text-xs text-slate-400 mt-1">Minimum 8 characters</p>
          </div>

          <button
            type="submit"
            disabled={loading || !!success}
            className="w-full mt-2 py-3 px-4 rounded-xl bg-blue-600 hover:bg-blue-700 disabled:bg-blue-400 disabled:cursor-not-allowed text-white font-semibold text-sm shadow-md shadow-blue-500/25 flex items-center justify-center gap-2 transition-transform active:scale-[0.99]"
          >
            {loading ? (
              <>
                <Loader2 className="w-4 h-4 animate-spin" />
                <span>{t('auth.registering', 'Creating account…')}</span>
              </>
            ) : (
              <>
                <span>{t('auth.registerButton')}</span>
                <ArrowRight className="w-4 h-4" />
              </>
            )}
          </button>
        </form>

        <div className="mt-6 text-center text-sm text-slate-500">
          <span>{t('auth.haveAccount')} </span>
          <Link to="/login" className="font-semibold text-blue-600 hover:text-blue-700">
            {t('auth.loginButton')}
          </Link>
        </div>
      </div>
    </div>
  );
}
