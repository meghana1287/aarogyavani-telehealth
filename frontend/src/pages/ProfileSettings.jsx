import React, { useState, useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import { 
  User, 
  Languages, 
  Check, 
  Save, 
  Shield, 
  Phone, 
  Mail, 
  Globe,
  Loader2,
  AlertTriangle
} from 'lucide-react';
import { SUPPORTED_LANGUAGES } from '../i18n/config';
import api, { getMe, STORAGE_KEYS } from '../services/api';

export default function ProfileSettings() {
  const { t, i18n } = useTranslation();
  const [selectedLang, setSelectedLang] = useState(i18n.language || 'eng');
  const [savedSuccess, setSavedSuccess] = useState(false);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');

  const [form, setForm] = useState({
    full_name: '',
    email: '',
    phone: '',
    date_of_birth: '',
    gender: '',
    height_cm: '',
    weight_kg: '',
    blood_group: '',
    medical_history_notes: '',
    allergies: '',
    emergency_contact_name: '',
    emergency_contact_phone: ''
  });

  useEffect(() => {
    const loadProfile = async () => {
      try {
        const user = await getMe();
        const profile = user.patient_profile || {};
        setForm({
          full_name: user.full_name || '',
          email: user.email || '',
          phone: user.phone || '',
          date_of_birth: profile.date_of_birth || '',
          gender: profile.gender || '',
          height_cm: profile.height_cm || '',
          weight_kg: profile.weight_kg || '',
          blood_group: profile.blood_group || '',
          medical_history_notes: profile.medical_history_notes || '',
          allergies: (profile.allergies || []).join(', '),
          emergency_contact_name: profile.emergency_contact_name || '',
          emergency_contact_phone: profile.emergency_contact_phone || ''
        });
        setSelectedLang(user.preferred_language || i18n.language);
      } catch (err) {
        console.error('Could not load profile:', err);
        setError('Failed to load profile.');
      } finally {
        setLoading(false);
      }
    };
    loadProfile();
  }, [i18n.language]);

  const handleChange = (field, value) => {
    setForm(prev => ({ ...prev, [field]: value }));
  };

  const handleSave = async (e) => {
    e.preventDefault();
    setError('');
    setSaving(true);
    try {
      const payload = {
        full_name: form.full_name,
        phone: form.phone || null,
        preferred_language: selectedLang,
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
      
      if (selectedLang !== i18n.language) {
        i18n.changeLanguage(selectedLang);
      }
      
      setSavedSuccess(true);
      setTimeout(() => setSavedSuccess(false), 3000);
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to save profile. Please try again.');
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-[50vh] flex items-center justify-center">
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
    <div className="max-w-4xl mx-auto px-4 py-8">
      <div className="mb-8">
        <h1 className="text-2xl sm:text-3xl font-bold text-slate-900 tracking-tight">
          {t('profile.title', 'Profile Settings')}
        </h1>
        <p className="text-slate-600 mt-1 text-sm sm:text-base">
          {t('profile.subtitle', 'Manage your account and clinical profile')}
        </p>
      </div>

      {savedSuccess && (
        <div className="mb-6 p-4 rounded-2xl bg-emerald-50 border border-emerald-200 text-emerald-800 text-sm font-semibold flex items-center gap-2 animate-in fade-in">
          <Check className="w-5 h-5 text-emerald-600" />
          <span>{t('profile.updateSuccess', 'Profile updated successfully!')}</span>
        </div>
      )}

      {error && (
        <div className="mb-6 flex items-start gap-2 p-4 bg-red-50 border border-red-200 rounded-xl text-sm text-red-700">
          <AlertTriangle className="w-4 h-4 mt-0.5 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      <form onSubmit={handleSave} className="space-y-6">
        {/* Multilingual Preferences Card */}
        <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-6 sm:p-8">
          <div className="flex items-center gap-3 pb-4 border-b border-slate-100 mb-6">
            <div className="w-10 h-10 rounded-xl bg-blue-50 text-blue-600 flex items-center justify-center">
              <Globe className="w-5 h-5" />
            </div>
            <div>
              <h2 className="text-lg font-bold text-slate-900">
                {t('profile.languageSettings', 'Language Settings')}
              </h2>
              <p className="text-xs text-slate-500">
                {t('profile.languageHelp', 'Select your preferred language for the interface and AI interactions.')}
              </p>
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            {Object.values(SUPPORTED_LANGUAGES).map((lang) => {
              const isSelected = selectedLang === lang.code;
              return (
                <button
                  type="button"
                  key={lang.code}
                  onClick={() => setSelectedLang(lang.code)}
                  className={`p-4 rounded-xl border text-left transition-all ${
                    isSelected
                      ? 'border-blue-600 bg-blue-50/60 ring-2 ring-blue-500/20 shadow-sm'
                      : 'border-slate-200 hover:border-slate-300 hover:bg-slate-50'
                  }`}
                >
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-xs font-bold uppercase tracking-wider text-slate-400">
                      {lang.code}
                    </span>
                    {isSelected && <Check className="w-4 h-4 text-blue-600" />}
                  </div>
                  <div className="text-base font-bold text-slate-900">
                    {lang.nativeLabel}
                  </div>
                  <div className="text-xs text-slate-500 mt-0.5">
                    {lang.label} ({lang.bcp47})
                  </div>
                </button>
              );
            })}
          </div>
        </div>

        {/* Personal & Clinical Details Card */}
        <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-6 sm:p-8">
          <div className="flex items-center gap-3 pb-4 border-b border-slate-100 mb-6">
            <div className="w-10 h-10 rounded-xl bg-slate-100 text-slate-600 flex items-center justify-center">
              <User className="w-5 h-5" />
            </div>
            <div>
              <h2 className="text-lg font-bold text-slate-900">
                {t('profile.personalInfo', 'Personal & Clinical Details')}
              </h2>
              <p className="text-xs text-slate-500">
                Manage your clinical profile for accurate symptom analysis.
              </p>
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div className="sm:col-span-2">
              <label className="block text-sm font-semibold text-slate-700 mb-1">{t('auth.fullName', 'Full Name')} *</label>
              <input type="text" required value={form.full_name} onChange={e => handleChange('full_name', e.target.value)}
                className="w-full px-4 py-2.5 rounded-xl border border-slate-300 focus:ring-2 focus:ring-blue-500 text-sm outline-none" />
            </div>

            <div>
              <label className="block text-sm font-semibold text-slate-700 mb-1">{t('auth.email', 'Email Address')}</label>
              <input type="email" disabled value={form.email}
                className="w-full px-4 py-2.5 rounded-xl border border-slate-300 bg-slate-50 text-slate-500 text-sm outline-none" />
            </div>

            <div>
              <label className="block text-sm font-semibold text-slate-700 mb-1">{t('auth.phone', 'Phone Number')}</label>
              <input type="tel" value={form.phone} onChange={e => handleChange('phone', e.target.value)}
                className="w-full px-4 py-2.5 rounded-xl border border-slate-300 focus:ring-2 focus:ring-blue-500 text-sm outline-none" />
            </div>

            <div>
              <label className="block text-sm font-semibold text-slate-700 mb-1">{t('profile.dob', 'Date of Birth')}</label>
              <input type="date" value={form.date_of_birth} onChange={e => handleChange('date_of_birth', e.target.value)}
                className="w-full px-4 py-2.5 rounded-xl border border-slate-300 focus:ring-2 focus:ring-blue-500 text-sm outline-none" />
            </div>

            <div>
              <label className="block text-sm font-semibold text-slate-700 mb-1">{t('profile.gender', 'Gender')}</label>
              <select value={form.gender} onChange={e => handleChange('gender', e.target.value)}
                className="w-full px-4 py-2.5 rounded-xl border border-slate-300 focus:ring-2 focus:ring-blue-500 text-sm outline-none bg-white">
                <option value="">{t('profile.selectGender', 'Select gender')}</option>
                {genderOptions.map(opt => (
                  <option key={opt.value} value={opt.value}>{opt.label}</option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-sm font-semibold text-slate-700 mb-1">{t('profile.height', 'Height (cm)')}</label>
              <input type="number" min="0" step="0.1" value={form.height_cm} onChange={e => handleChange('height_cm', e.target.value)} placeholder="170"
                className="w-full px-4 py-2.5 rounded-xl border border-slate-300 focus:ring-2 focus:ring-blue-500 text-sm outline-none" />
            </div>

            <div>
              <label className="block text-sm font-semibold text-slate-700 mb-1">{t('profile.weight', 'Weight (kg)')}</label>
              <input type="number" min="0" step="0.1" value={form.weight_kg} onChange={e => handleChange('weight_kg', e.target.value)} placeholder="70"
                className="w-full px-4 py-2.5 rounded-xl border border-slate-300 focus:ring-2 focus:ring-blue-500 text-sm outline-none" />
            </div>

            <div className="sm:col-span-2">
              <label className="block text-sm font-semibold text-slate-700 mb-1">{t('profile.bloodGroup', 'Blood Group')}</label>
              <div className="flex flex-wrap gap-2">
                {bloodGroups.map(bg => (
                  <button type="button" key={bg} onClick={() => handleChange('blood_group', bg)}
                    className={`px-4 py-2 rounded-lg text-sm font-bold transition-all border ${
                      form.blood_group === bg ? 'border-red-600 bg-red-50 text-red-700' : 'border-slate-200 text-slate-600 hover:bg-slate-50'
                    }`}>
                    {bg}
                  </button>
                ))}
                <button type="button" onClick={() => handleChange('blood_group', '')}
                    className={`px-4 py-2 rounded-lg text-sm font-medium transition-all border ${
                      form.blood_group === '' ? 'border-slate-400 bg-slate-100 text-slate-700' : 'border-slate-200 text-slate-500 hover:bg-slate-50'
                    }`}>
                    Clear
                </button>
              </div>
            </div>

            <div className="sm:col-span-2 mt-4 pt-4 border-t border-slate-100">
              <h3 className="text-sm font-bold text-slate-900 mb-3">{t('profile.clinicalHistory', 'Clinical History')}</h3>
              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-semibold text-slate-700 mb-1">{t('profile.medicalHistory', 'Previous Health Issues')}</label>
                  <textarea rows="3" value={form.medical_history_notes} onChange={e => handleChange('medical_history_notes', e.target.value)} placeholder="E.g., Asthma, Diabetes, Hypertension..."
                    className="w-full px-4 py-3 rounded-xl border border-slate-300 focus:ring-2 focus:ring-blue-500 text-sm outline-none resize-y"></textarea>
                </div>
                <div>
                  <label className="block text-sm font-semibold text-slate-700 mb-1">{t('profile.allergies', 'Allergies (comma-separated)')}</label>
                  <input type="text" value={form.allergies} onChange={e => handleChange('allergies', e.target.value)} placeholder="Peanuts, Penicillin..."
                    className="w-full px-4 py-2.5 rounded-xl border border-slate-300 focus:ring-2 focus:ring-blue-500 text-sm outline-none" />
                </div>
              </div>
            </div>

            <div className="sm:col-span-2 mt-4 pt-4 border-t border-slate-100">
              <h3 className="text-sm font-bold text-slate-900 mb-3 flex items-center gap-2">
                <Shield className="w-4 h-4 text-emerald-600" />
                {t('profile.emergencyContact', 'Emergency Contact')}
              </h3>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-semibold text-slate-700 mb-1">{t('profile.contactName', 'Contact Name')}</label>
                  <input type="text" value={form.emergency_contact_name} onChange={e => handleChange('emergency_contact_name', e.target.value)}
                    className="w-full px-4 py-2.5 rounded-xl border border-slate-300 focus:ring-2 focus:ring-emerald-500 focus:border-emerald-500 text-sm outline-none" />
                </div>
                <div>
                  <label className="block text-sm font-semibold text-slate-700 mb-1">{t('profile.contactPhone', 'Contact Phone')}</label>
                  <input type="tel" value={form.emergency_contact_phone} onChange={e => handleChange('emergency_contact_phone', e.target.value)}
                    className="w-full px-4 py-2.5 rounded-xl border border-slate-300 focus:ring-2 focus:ring-emerald-500 focus:border-emerald-500 text-sm outline-none" />
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Action Button */}
        <div className="flex justify-end pt-2">
          <button
            type="submit"
            disabled={saving}
            className="flex items-center justify-center gap-2 px-8 py-3.5 rounded-xl bg-blue-600 hover:bg-blue-700 text-white font-bold shadow-lg shadow-blue-500/25 transition-all disabled:opacity-70 w-full sm:w-auto"
          >
            {saving ? <Loader2 className="w-5 h-5 animate-spin" /> : <Save className="w-5 h-5" />}
            <span>{t('profile.saveChanges', 'Save Changes')}</span>
          </button>
        </div>
      </form>
    </div>
  );
}
