import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import {
  User, Heart, Ruler, Weight, Calendar, Shield, Phone, AlertTriangle,
  Save, ArrowRight, Loader2, CheckCircle2
} from 'lucide-react';
import { getMe, STORAGE_KEYS } from '../services/api';
import api from '../services/api';

export default function PatientProfileSetup() {
  const { t } = useTranslation();
  const navigate = useNavigate();

  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState(false);
  const [form, setForm] = useState({
    full_name: '',
    date_of_birth: '',
    gender: '',
    height_cm: '',
    weight_kg: '',
    blood_group: '',
    medical_history_notes: '',
    allergies: '',
    phone: '',
    emergency_contact_name: '',
    emergency_contact_phone: '',
  });

  useEffect(() => {
    // Pre-populate with existing profile data
    const loadProfile = async () => {
      try {
        const user = await getMe();
        const profile = user.patient_profile || {};
        setForm({
          full_name: user.full_name || '',
          date_of_birth: profile.date_of_birth || '',
          gender: profile.gender || '',
          height_cm: profile.height_cm || '',
          weight_kg: profile.weight_kg || '',
          blood_group: profile.blood_group || '',
          medical_history_notes: profile.medical_history_notes || '',
          allergies: (profile.allergies || []).join(', '),
          phone: user.phone || '',
          emergency_contact_name: profile.emergency_contact_name || '',
          emergency_contact_phone: profile.emergency_contact_phone || '',
        });
      } catch (err) {
        console.error('Could not load profile:', err);
      } finally {
        setLoading(false);
      }
    };
    loadProfile();
  }, []);

  const handleChange = (field, value) => {
    setForm(prev => ({ ...prev, [field]: value }));
    setError('');
    setSuccess(false);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!form.full_name.trim()) {
      setError(t('profile.nameRequired', 'Full name is required'));
      return;
    }
    setSaving(true);
    setError('');
    try {
      const payload = {
        full_name: form.full_name,
        phone: form.phone || null,
        date_of_birth: form.date_of_birth || null,
        gender: form.gender || null,
        height_cm: form.height_cm ? parseFloat(form.height_cm) : null,
        weight_kg: form.weight_kg ? parseFloat(form.weight_kg) : null,
        blood_group: form.blood_group || null,
        medical_history_notes: form.medical_history_notes || null,
        allergies: form.allergies ? form.allergies.split(',').map(a => a.trim()).filter(Boolean) : null,
        emergency_contact_name: form.emergency_contact_name || null,
        emergency_contact_phone: form.emergency_contact_phone || null,
      };
      const updatedUser = await api.put('/auth/profile/patient', payload).then(r => r.data);
      localStorage.setItem(STORAGE_KEYS.USER, JSON.stringify(updatedUser));
      setSuccess(true);
      setTimeout(() => navigate('/dashboard'), 1000);
    } catch (err) {
      setError(err?.response?.data?.detail || t('profile.saveFailed', 'Failed to save profile. Please try again.'));
    } finally {
      setSaving(false);
    }
  };

  const handleSkip = () => {
    navigate('/dashboard');
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-slate-50">
        <Loader2 className="w-8 h-8 animate-spin text-blue-600" />
      </div>
    );
  }

  const genderOptions = [
    { value: 'Male', label: t('profile.male', 'Male') },
    { value: 'Female', label: t('profile.female', 'Female') },
    { value: 'Other', label: t('profile.other', 'Other') },
  ];

  const bloodGroups = ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-'];

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-slate-50 to-indigo-50/30 py-8 px-4">
      <div className="max-w-2xl mx-auto">
        {/* Header */}
        <div className="text-center mb-8">
          <div className="w-16 h-16 rounded-2xl bg-blue-600 text-white flex items-center justify-center mx-auto mb-4 shadow-lg shadow-blue-500/30">
            <User className="w-9 h-9" />
          </div>
          <h1 className="text-2xl font-bold text-slate-900">{t('profile.setupTitle', 'Complete Your Profile')}</h1>
          <p className="text-sm text-slate-500 mt-1">{t('profile.setupSubtitle', 'Help us personalize your healthcare experience')}</p>
        </div>

        {/* Form */}
        <form onSubmit={handleSubmit} className="bg-white rounded-2xl border border-slate-200 shadow-sm p-6 sm:p-8 space-y-6">
          {/* Error/Success Banners */}
          {error && (
            <div className="flex items-start gap-2 p-3 bg-red-50 border border-red-200 rounded-xl text-sm text-red-700">
              <AlertTriangle className="w-4 h-4 mt-0.5 shrink-0" />
              <span>{error}</span>
            </div>
          )}
          {success && (
            <div className="flex items-center gap-2 p-3 bg-emerald-50 border border-emerald-200 rounded-xl text-sm text-emerald-700">
              <CheckCircle2 className="w-4 h-4 shrink-0" />
              <span>{t('profile.savedSuccess', 'Profile saved! Redirecting to dashboard...')}</span>
            </div>
          )}

          {/* Basic Info */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div className="sm:col-span-2">
              <label className="block text-sm font-semibold text-slate-700 mb-1">{t('auth.fullName')} *</label>
              <input type="text" required value={form.full_name} onChange={e => handleChange('full_name', e.target.value)}
                className="w-full px-4 py-2.5 rounded-xl border border-slate-300 focus:ring-2 focus:ring-blue-500 focus:border-blue-500 text-sm outline-none" />
            </div>
            <div>
              <label className="block text-sm font-semibold text-slate-700 mb-1">{t('profile.dob', 'Date of Birth')}</label>
              <input type="date" value={form.date_of_birth} onChange={e => handleChange('date_of_birth', e.target.value)}
                className="w-full px-4 py-2.5 rounded-xl border border-slate-300 focus:ring-2 focus:ring-blue-500 focus:border-blue-500 text-sm outline-none" />
            </div>
            <div>
              <label className="block text-sm font-semibold text-slate-700 mb-1">{t('profile.gender', 'Gender')}</label>
              <select value={form.gender} onChange={e => handleChange('gender', e.target.value)}
                className="w-full px-4 py-2.5 rounded-xl border border-slate-300 focus:ring-2 focus:ring-blue-500 focus:border-blue-500 text-sm outline-none bg-white">
                <option value="">{t('profile.selectGender', 'Select gender')}</option>
                {genderOptions.map(g => <option key={g.value} value={g.value}>{g.label}</option>)}
              </select>
            </div>
          </div>

          {/* Physical Metrics */}
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <div>
              <label className="block text-sm font-semibold text-slate-700 mb-1 flex items-center gap-1">
                <Ruler className="w-3.5 h-3.5" />{t('profile.height', 'Height (cm)')}
              </label>
              <input type="number" min="0" max="300" step="0.1" value={form.height_cm} onChange={e => handleChange('height_cm', e.target.value)}
                placeholder="170" className="w-full px-4 py-2.5 rounded-xl border border-slate-300 focus:ring-2 focus:ring-blue-500 focus:border-blue-500 text-sm outline-none" />
            </div>
            <div>
              <label className="block text-sm font-semibold text-slate-700 mb-1 flex items-center gap-1">
                <Weight className="w-3.5 h-3.5" />{t('profile.weight', 'Weight (kg)')}
              </label>
              <input type="number" min="0" max="500" step="0.1" value={form.weight_kg} onChange={e => handleChange('weight_kg', e.target.value)}
                placeholder="70" className="w-full px-4 py-2.5 rounded-xl border border-slate-300 focus:ring-2 focus:ring-blue-500 focus:border-blue-500 text-sm outline-none" />
            </div>
            <div>
              <label className="block text-sm font-semibold text-slate-700 mb-1 flex items-center gap-1">
                <Heart className="w-3.5 h-3.5" />{t('profile.bloodGroup', 'Blood Group')}
              </label>
              <select value={form.blood_group} onChange={e => handleChange('blood_group', e.target.value)}
                className="w-full px-4 py-2.5 rounded-xl border border-slate-300 focus:ring-2 focus:ring-blue-500 focus:border-blue-500 text-sm outline-none bg-white">
                <option value="">{t('profile.selectBloodGroup', 'Select')}</option>
                {bloodGroups.map(bg => <option key={bg} value={bg}>{bg}</option>)}
              </select>
            </div>
          </div>

          {/* Medical History */}
          <div>
            <label className="block text-sm font-semibold text-slate-700 mb-1">{t('profile.medicalHistory', 'Previous Health Issues')}</label>
            <textarea rows={3} value={form.medical_history_notes} onChange={e => handleChange('medical_history_notes', e.target.value)}
              placeholder={t('profile.medicalHistoryPlaceholder', 'E.g., Diabetes, Hypertension, Previous surgeries...')}
              className="w-full px-4 py-2.5 rounded-xl border border-slate-300 focus:ring-2 focus:ring-blue-500 focus:border-blue-500 text-sm outline-none" />
          </div>

          <div>
            <label className="block text-sm font-semibold text-slate-700 mb-1 flex items-center gap-1">
              <Shield className="w-3.5 h-3.5" />{t('profile.allergies', 'Allergies')}
            </label>
            <input type="text" value={form.allergies} onChange={e => handleChange('allergies', e.target.value)}
              placeholder={t('profile.allergiesPlaceholder', 'E.g., Penicillin, Dust, Peanuts (comma separated)')}
              className="w-full px-4 py-2.5 rounded-xl border border-slate-300 focus:ring-2 focus:ring-blue-500 focus:border-blue-500 text-sm outline-none" />
          </div>

          {/* Contact */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-semibold text-slate-700 mb-1 flex items-center gap-1">
                <Phone className="w-3.5 h-3.5" />{t('auth.phone')}
              </label>
              <input type="tel" value={form.phone} onChange={e => handleChange('phone', e.target.value)}
                placeholder="9876543210" className="w-full px-4 py-2.5 rounded-xl border border-slate-300 focus:ring-2 focus:ring-blue-500 focus:border-blue-500 text-sm outline-none" />
            </div>
            <div>
              <label className="block text-sm font-semibold text-slate-700 mb-1">{t('profile.emergencyContact', 'Emergency Contact')}</label>
              <input type="tel" value={form.emergency_contact_phone} onChange={e => handleChange('emergency_contact_phone', e.target.value)}
                placeholder="108" className="w-full px-4 py-2.5 rounded-xl border border-slate-300 focus:ring-2 focus:ring-blue-500 focus:border-blue-500 text-sm outline-none" />
            </div>
          </div>

          {/* Actions */}
          <div className="flex items-center justify-between pt-4 border-t border-slate-100">
            <button type="button" onClick={handleSkip}
              className="text-sm text-slate-500 hover:text-slate-700 font-medium">
              {t('profile.skipForNow', 'Skip for now')}
            </button>
            <button type="submit" disabled={saving}
              className="flex items-center gap-2 px-6 py-2.5 rounded-xl bg-blue-600 hover:bg-blue-700 disabled:bg-blue-400 text-white font-semibold text-sm shadow-md shadow-blue-500/25 transition-all">
              {saving ? <Loader2 className="w-4 h-4 animate-spin" /> : <Save className="w-4 h-4" />}
              <span>{saving ? t('common.loading') : t('profile.saveAndContinue', 'Save & Continue')}</span>
              {!saving && <ArrowRight className="w-4 h-4" />}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
