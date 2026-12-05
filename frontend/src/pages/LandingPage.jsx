import React from 'react';
import { Link } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import {
  Activity,
  UserCheck,
  Stethoscope,
  ShieldCheck,
  Heart,
  Mic,
  Brain,
  ArrowRight,
  CheckCircle2,
  ShieldAlert,
  PhoneCall,
  Clock,
  Sparkles,
  Globe,
  Lock,
  ChevronRight,
  HeartPulse
} from 'lucide-react';
import LanguageSelector from '../components/common/LanguageSelector';
import ThemeToggle from '../components/common/ThemeToggle';

export default function LandingPage() {
  const { t, i18n } = useTranslation();

  // Native Script Brand Title based on selected language
  const brandTitle =
    i18n.language === 'tel'
      ? 'ఆరోగ్యవాణి'
      : i18n.language === 'hin' || i18n.language === 'mar'
      ? 'आरोग्यवाणी'
      : i18n.language === 'kan'
      ? 'ಆರೋಗ್ಯವಾಣಿ'
      : 'AarogyaVani';

  const portals = [
    {
      role: 'patient',
      icon: UserCheck,
      badge: t('landing.patientBadge', 'For Patients & Families'),
      title: t('landing.patientPortal', 'Patient Portal'),
      desc: t(
        'landing.patientDesc',
        'Speak or type symptoms in your native language. Get rapid clinical analysis, preliminary precautions, and book verified specialists.'
      ),
      features: [
        t('landing.patientF1', 'Multilingual voice & text analysis'),
        t('landing.patientF2', 'Immediate symptom precautions & urgency score'),
        t('landing.patientF3', 'Direct doctor appointment booking'),
        t('landing.patientF4', 'Personalized digital health records'),
      ],
      cta: t('landing.patientCta', 'Enter Patient Portal'),
    },
    {
      role: 'doctor',
      icon: Stethoscope,
      badge: t('landing.doctorBadge', 'For Healthcare Providers'),
      title: t('landing.doctorPortal', 'Doctor Portal'),
      desc: t(
        'landing.doctorDesc',
        'Review prioritized patient queues, AI-structured symptom summaries, and clinical triage flags for efficient virtual care.'
      ),
      features: [
        t('landing.doctorF1', 'AI-structured clinical case summaries'),
        t('landing.doctorF2', 'Symptom severity & red-flag alerts'),
        t('landing.doctorF3', 'Seamless tele-consultation scheduling'),
        t('landing.doctorF4', 'Verified clinical history & diagnostic logs'),
      ],
      cta: t('landing.doctorCta', 'Access Doctor Portal'),
    },
    {
      role: 'admin',
      icon: ShieldCheck,
      badge: t('landing.adminBadge', 'System Administration'),
      title: t('landing.adminPortal', 'Admin Portal'),
      desc: t(
        'landing.adminDesc',
        'Oversee healthcare operations, verify clinical credentials, audit triage safety logs, and configure regional emergency protocols.'
      ),
      features: [
        t('landing.adminF1', 'Doctor verification & credential control'),
        t('landing.adminF2', 'Clinical safety audit & audit logs'),
        t('landing.adminF3', 'Emergency helpline & escalation policies'),
        t('landing.adminF4', 'Demographic & platform usage metrics'),
      ],
      cta: t('landing.adminCta', 'Open Admin Console'),
    },
  ];

  const features = [
    {
      icon: Mic,
      title: t('landing.feat1Title', 'Voice-First Indic Understanding'),
      desc: t(
        'landing.feat1Desc',
        'Speak naturally in Marathi, Kannada, Telugu, Hindi, or English. Advanced speech processing understands colloquial phrases and regional medical descriptions.'
      ),
    },
    {
      icon: Brain,
      title: t('landing.feat2Title', 'Evidence-Grounded Clinical AI'),
      desc: t(
        'landing.feat2Desc',
        'Powered by Google Gemini and verified against clinical reference databases to provide accurate, evidence-based possible conditions.'
      ),
    },
    {
      icon: Stethoscope,
      title: t('landing.feat3Title', 'Automated Specialist Matching'),
      desc: t(
        'landing.feat3Desc',
        'Eliminates patient confusion by directly mapping symptoms to the appropriate specialist: Cardiology, Neurology, ENT, Dermatology, or General Practice.'
      ),
    },
    {
      icon: ShieldAlert,
      title: t('landing.feat4Title', 'Deterministic Emergency Screener'),
      desc: t(
        'landing.feat4Desc',
        'Instant rule-based detection for critical cardiovascular, respiratory, or neurological red flags with direct 108/112 emergency routing.'
      ),
    },
  ];

  const steps = [
    {
      num: '01',
      title: t('landing.step1Title', 'Share Your Symptoms'),
      desc: t(
        'landing.step1Desc',
        'Describe how you feel using your voice or keyboard in any of the 5 supported languages.'
      ),
    },
    {
      num: '02',
      title: t('landing.step2Title', 'Receive Clinical Analysis'),
      desc: t(
        'landing.step2Desc',
        'Get probable conditions, recommended urgency level, and safe home precautions to follow immediately.'
      ),
    },
    {
      num: '03',
      title: t('landing.step3Title', 'Consult Verified Doctors'),
      desc: t(
        'landing.step3Desc',
        'Connect directly with the recommended clinical specialist for professional treatment and prescriptions.'
      ),
    },
  ];

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-slate-100 flex flex-col font-sans selection:bg-blue-100 dark:selection:bg-blue-900 selection:text-blue-900 dark:selection:text-blue-200 transition-colors duration-200">
      {/* ── Top Navigation Bar ────────────────────────────────────────── */}
      <header className="sticky top-0 z-50 backdrop-blur-md bg-white/85 dark:bg-slate-950/85 border-b border-slate-200/80 dark:border-slate-800/80 transition-colors duration-200">
        <div className="w-full max-w-7xl mx-auto flex items-center justify-between px-4 sm:px-6 py-3.5">
          {/* Logo Brand */}
          <Link to="/" className="flex items-center gap-3 group">
            <div className="w-10 h-10 rounded-xl bg-blue-600 flex items-center justify-center text-white shadow-md shadow-blue-500/20 group-hover:bg-blue-700 transition-colors">
              <Activity className="w-5 h-5" />
            </div>
            <div className="flex flex-col">
              <span className="text-lg font-bold tracking-tight text-slate-900 dark:text-white">
                {brandTitle}
              </span>
              <span className="text-[11px] text-slate-500 dark:text-slate-400 font-medium hidden sm:inline">
                {t('common.appTagline', 'Technology Meets Compassionate Care')}
              </span>
            </div>
          </Link>

          {/* Right Header Navigation & Actions */}
          <div className="flex items-center gap-2 sm:gap-3.5">
            <a
              href="tel:108"
              className="hidden md:flex items-center gap-1.5 text-xs font-semibold text-slate-600 dark:text-slate-300 hover:text-red-600 dark:hover:text-red-400 bg-slate-100 dark:bg-slate-900 hover:bg-red-50 dark:hover:bg-red-950/40 border border-slate-200 dark:border-slate-800 hover:border-red-200 dark:hover:border-red-900/60 px-3 py-1.5 rounded-xl transition-all"
            >
              <PhoneCall className="w-3.5 h-3.5 text-red-500" />
              <span>Emergency 108 / 112</span>
            </a>

            {/* Theme Toggle (Light / Dark Mode) */}
            <ThemeToggle />

            {/* Clean Language Selector (Without Brackets) */}
            <LanguageSelector />

            <Link
              to="/login?role=patient"
              className="inline-flex items-center justify-center text-xs sm:text-sm font-semibold text-white bg-blue-600 hover:bg-blue-700 px-4 py-2 rounded-xl shadow-sm hover:shadow transition-all"
            >
              {t('nav.login', 'Sign In')}
            </Link>
          </div>
        </div>
      </header>

      {/* ── Hero Section ──────────────────────────────────────────────── */}
      <section className="relative overflow-hidden pt-12 pb-16 lg:pt-16 lg:pb-24 bg-gradient-to-b from-white via-slate-50/50 to-slate-50 dark:from-slate-950 dark:via-slate-900/40 dark:to-slate-950 transition-colors duration-200">
        {/* Subtle Ambient Radial Glow (Clean, Adaptive Medical Glow) */}
        <div className="absolute top-0 left-1/2 -translate-x-1/2 w-full max-w-5xl h-80 bg-blue-400/10 dark:bg-blue-500/15 blur-[100px] pointer-events-none rounded-full" />

        <div className="relative max-w-5xl mx-auto px-4 sm:px-6 text-center flex flex-col items-center">
          {/* Enhanced Visual Graphic: Modern Luminous Health-Tech Emblem */}
          <div className="relative mb-5 flex items-center justify-center">
            <div className="absolute w-24 h-24 bg-blue-500/20 dark:bg-blue-400/25 blur-2xl rounded-full pointer-events-none" />
            <div className="relative flex items-center justify-center w-16 h-16 sm:w-20 sm:h-20 rounded-2xl bg-gradient-to-tr from-blue-600 via-indigo-600 to-sky-400 text-white shadow-lg shadow-blue-500/25 ring-4 ring-white/80 dark:ring-slate-900 transition-all duration-300 hover:scale-105">
              <Activity className="w-8 h-8 sm:w-10 sm:h-10" />
            </div>
          </div>

          {/* Hero Main Headline */}
          <h1 className="text-4xl sm:text-6xl lg:text-7xl font-black tracking-tight leading-[1.08] max-w-4xl">
            <span className="bg-gradient-to-r from-blue-600 via-indigo-600 to-sky-500 dark:from-blue-400 dark:via-indigo-300 dark:to-cyan-400 bg-clip-text text-transparent pb-1">
              {brandTitle}
            </span>
          </h1>

          {/* Second Line Tagline */}
          <p className="mt-3 text-xl sm:text-2xl lg:text-3xl font-bold text-slate-800 dark:text-slate-100 tracking-tight">
            {t('landing.heroTagline', 'Where AI Meets Human Care.')}
          </p>

          {/* Subtitle Value Proposition */}
          <p className="mt-4 text-base sm:text-lg lg:text-xl text-slate-600 dark:text-slate-300 max-w-2xl font-normal leading-relaxed">
            {t(
              'landing.heroSubheadline',
              'Instant clinical symptom analysis, native voice interaction, and verified doctor appointments — spoken in your language, backed by medical evidence.'
            )}
          </p>

          {/* Quick CTA Actions */}
          <div className="mt-8 flex flex-wrap items-center justify-center gap-3.5">
            <Link
              to="/login?role=patient"
              className="inline-flex items-center gap-2 text-sm font-semibold text-white bg-blue-600 hover:bg-blue-700 px-6 py-3 rounded-xl shadow-md shadow-blue-600/20 hover:shadow-lg hover:shadow-blue-600/25 transition-all"
            >
              <span>{t('landing.patientCta', 'Start Patient Analysis')}</span>
              <ArrowRight className="w-4 h-4" />
            </Link>
            <Link
              to="/login?role=doctor"
              className="inline-flex items-center gap-2 text-sm font-semibold text-slate-700 dark:text-slate-200 hover:text-slate-900 dark:hover:text-white bg-white dark:bg-slate-900 hover:bg-slate-100 dark:hover:bg-slate-800 border border-slate-300 dark:border-slate-700 px-5 py-3 rounded-xl shadow-sm transition-all"
            >
              <Stethoscope className="w-4 h-4 text-blue-600 dark:text-blue-400" />
              <span>{t('landing.doctorAccess', 'Doctor Access')}</span>
            </Link>
          </div>

          {/* Enhanced Graphic: Live Clinical AI Telemetry Bar */}
          <div className="mt-8 inline-flex flex-wrap items-center justify-center gap-2.5 sm:gap-4 px-4 py-2 rounded-full bg-white/80 dark:bg-slate-900/80 border border-slate-200/80 dark:border-slate-800 shadow-sm backdrop-blur-md text-xs font-semibold text-slate-700 dark:text-slate-300">
            <div className="flex items-center gap-2">
              <span className="flex h-2 w-2 relative">
                <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
                <span className="relative inline-flex rounded-full h-2 w-2 bg-emerald-500"></span>
              </span>
              <span>Voice-First Indic AI</span>
            </div>
            <span className="text-slate-300 dark:text-slate-700">•</span>
            <div className="flex items-center gap-1.5">
              <Brain className="w-3.5 h-3.5 text-blue-600 dark:text-blue-400" />
              <span>Instant Symptom Analysis</span>
            </div>
            <span className="text-slate-300 dark:text-slate-700">•</span>
            <div className="flex items-center gap-1.5">
              <Stethoscope className="w-3.5 h-3.5 text-indigo-600 dark:text-indigo-400" />
              <span>Verified Specialist Connect</span>
            </div>
          </div>

          {/* Trust Metrics Bar (Balanced 3 Columns) */}
          <div className="mt-12 w-full max-w-3xl grid grid-cols-1 sm:grid-cols-3 gap-4 p-5 bg-white/90 dark:bg-slate-900/90 backdrop-blur-sm rounded-2xl border border-slate-200/90 dark:border-slate-800 shadow-sm transition-colors duration-200">
            <div className="flex flex-col items-center justify-center p-2 text-center sm:border-r border-slate-100 dark:border-slate-800">
              <span className="text-2xl lg:text-3xl font-extrabold text-blue-600 dark:text-blue-400">5</span>
              <span className="text-xs font-medium text-slate-500 dark:text-slate-400 mt-1">
                Supported Languages
              </span>
            </div>
            <div className="flex flex-col items-center justify-center p-2 text-center sm:border-r border-slate-100 dark:border-slate-800">
              <span className="text-2xl lg:text-3xl font-extrabold text-slate-900 dark:text-white">24 / 7</span>
              <span className="text-xs font-medium text-slate-500 dark:text-slate-400 mt-1">
                Real-Time Availability
              </span>
            </div>
            <div className="flex flex-col items-center justify-center p-2 text-center">
              <span className="text-2xl lg:text-3xl font-extrabold text-blue-600 dark:text-blue-400">100%</span>
              <span className="text-xs font-medium text-slate-500 dark:text-slate-400 mt-1">
                Encrypted & Private
              </span>
            </div>
          </div>
        </div>
      </section>

      {/* ── Section: Portals Entry Points ─────────────────────────────── */}
      <section className="py-12 lg:py-16 bg-slate-50 dark:bg-slate-950 border-t border-slate-200/70 dark:border-slate-800/70 transition-colors duration-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6">
          <div className="text-center max-w-2xl mx-auto mb-10">
            <h2 className="text-xs font-bold uppercase tracking-wider text-blue-600 dark:text-blue-400">
              {t('landing.portalsTag', 'Select Your Portal')}
            </h2>
            <p className="mt-1.5 text-2xl sm:text-3xl font-extrabold text-slate-900 dark:text-white tracking-tight">
              {t('landing.portalsTitle', 'Designed for Every Healthcare Role')}
            </p>
            <p className="mt-2 text-sm text-slate-600 dark:text-slate-400">
              {t(
                'landing.portalsSub',
                'Choose your role to sign in or get started with customized health tools.'
              )}
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {portals.map((portal) => {
              const Icon = portal.icon;
              return (
                <div
                  key={portal.role}
                  className="group relative bg-white dark:bg-slate-900 rounded-2xl border border-slate-200/90 dark:border-slate-800 shadow-sm hover:shadow-xl hover:border-blue-400 dark:hover:border-blue-500 transition-all duration-300 flex flex-col p-6 sm:p-7 hover:-translate-y-1"
                >
                  {/* Card Header & Badge */}
                  <div className="flex items-center justify-between mb-5">
                    <div className="w-12 h-12 rounded-xl bg-blue-50 dark:bg-blue-950/60 text-blue-600 dark:text-blue-400 flex items-center justify-center group-hover:bg-blue-600 group-hover:text-white dark:group-hover:bg-blue-600 dark:group-hover:text-white transition-colors duration-200">
                      <Icon className="w-6 h-6" />
                    </div>
                    <span className="text-[11px] font-semibold text-slate-500 dark:text-slate-400 bg-slate-100 dark:bg-slate-800 px-2.5 py-1 rounded-full">
                      {portal.badge}
                    </span>
                  </div>

                  {/* Title & Description */}
                  <h3 className="text-xl font-bold text-slate-900 dark:text-white mb-2">
                    {portal.title}
                  </h3>
                  <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-300 leading-relaxed mb-6">
                    {portal.desc}
                  </p>

                  {/* Key Features List */}
                  <div className="space-y-2 mb-8 flex-1">
                    {portal.features.map((feat, idx) => (
                      <div key={idx} className="flex items-start gap-2 text-xs text-slate-600 dark:text-slate-300">
                        <CheckCircle2 className="w-3.5 h-3.5 text-blue-600 dark:text-blue-400 mt-0.5 shrink-0" />
                        <span>{feat}</span>
                      </div>
                    ))}
                  </div>

                  {/* Primary CTA Button */}
                  <Link
                    to={`/login?role=${portal.role}`}
                    className="w-full inline-flex items-center justify-center gap-2 py-3 px-4 rounded-xl text-xs sm:text-sm font-semibold text-blue-600 dark:text-blue-400 bg-blue-50/80 dark:bg-slate-800/80 hover:bg-blue-600 hover:text-white dark:hover:bg-blue-600 dark:hover:text-white border border-blue-200/60 dark:border-slate-700 transition-all duration-200 group-hover:border-blue-600 dark:group-hover:border-blue-500"
                  >
                    <span>{portal.cta}</span>
                    <ArrowRight className="w-4 h-4 group-hover:translate-x-1 transition-transform" />
                  </Link>
                </div>
              );
            })}
          </div>
        </div>
      </section>

      {/* ── Section: Platform Capabilities Grid ──────────────────────── */}
      <section className="py-12 lg:py-16 bg-white dark:bg-slate-900 border-t border-slate-200/70 dark:border-slate-800/70 transition-colors duration-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6">
          <div className="text-center max-w-2xl mx-auto mb-12">
            <h2 className="text-xs font-bold uppercase tracking-wider text-blue-600 dark:text-blue-400">
              {t('landing.capabilitiesTag', 'Core Intelligence')}
            </h2>
            <p className="mt-1.5 text-2xl sm:text-3xl font-extrabold text-slate-900 dark:text-white tracking-tight">
              {t('landing.capabilitiesTitle', 'Clinical Precision & Accessibility')}
            </p>
            <p className="mt-2 text-sm text-slate-600 dark:text-slate-400">
              {t(
                'landing.capabilitiesSub',
                'Built from the ground up for multicultural, multilingual clinical symptom analysis.'
              )}
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            {features.map((feat, index) => {
              const Icon = feat.icon;
              return (
                <div
                  key={index}
                  className="bg-slate-50/80 dark:bg-slate-950/80 rounded-2xl border border-slate-200/80 dark:border-slate-800 p-6 flex flex-col hover:bg-white dark:hover:bg-slate-900 hover:shadow-md hover:border-slate-300 dark:hover:border-slate-700 transition-all"
                >
                  <div className="w-10 h-10 rounded-xl bg-blue-100/70 dark:bg-blue-950/70 text-blue-600 dark:text-blue-400 flex items-center justify-center mb-4">
                    <Icon className="w-5 h-5" />
                  </div>
                  <h3 className="text-base font-bold text-slate-900 dark:text-white mb-2">
                    {feat.title}
                  </h3>
                  <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-300 leading-relaxed">
                    {feat.desc}
                  </p>
                </div>
              );
            })}
          </div>
        </div>
      </section>

      {/* ── Section: How It Works ─────────────────────────────────────── */}
      <section className="py-12 lg:py-16 bg-slate-50 dark:bg-slate-950 border-t border-slate-200/70 dark:border-slate-800/70 transition-colors duration-200">
        <div className="max-w-5xl mx-auto px-4 sm:px-6">
          <div className="text-center max-w-2xl mx-auto mb-12">
            <h2 className="text-xs font-bold uppercase tracking-wider text-blue-600 dark:text-blue-400">
              {t('landing.stepsTag', 'Simple 3-Step Journey')}
            </h2>
            <p className="mt-1.5 text-2xl sm:text-3xl font-extrabold text-slate-900 dark:text-white tracking-tight">
              {t('landing.stepsTitle', 'From Symptoms to Verified Care')}
            </p>
            <p className="mt-2 text-sm text-slate-600 dark:text-slate-400">
              {t(
                'landing.stepsSub',
                'Straightforward, compassionate, and stress-free symptom analysis in minutes.'
              )}
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-8 relative">
            {steps.map((st, i) => (
              <div
                key={i}
                className="bg-white dark:bg-slate-900 rounded-2xl border border-slate-200 dark:border-slate-800 p-6 flex flex-col shadow-sm relative"
              >
                <div className="text-3xl font-black text-blue-600/30 dark:text-blue-400/30 mb-2 font-mono">
                  {st.num}
                </div>
                <h3 className="text-base font-bold text-slate-900 dark:text-white mb-2">
                  {st.title}
                </h3>
                <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-300 leading-relaxed">
                  {st.desc}
                </p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* ── Section: Safety & Clinical Quality Commitment ─────────────── */}
      <section className="py-12 bg-white dark:bg-slate-900 border-t border-slate-200/70 dark:border-slate-800/70 transition-colors duration-200">
        <div className="max-w-4xl mx-auto px-4 sm:px-6">
          <div className="rounded-2xl border border-blue-200/70 dark:border-blue-900/50 bg-gradient-to-r from-blue-50/50 via-white to-blue-50/30 dark:from-slate-950 dark:via-slate-900 dark:to-blue-950/30 p-6 sm:p-8 flex flex-col sm:flex-row items-center sm:items-start gap-5 shadow-sm">
            <div className="w-12 h-12 rounded-xl bg-blue-600 text-white flex items-center justify-center shrink-0 shadow-sm shadow-blue-500/20">
              <ShieldCheck className="w-6 h-6" />
            </div>
            <div className="flex-1 text-center sm:text-left">
              <h3 className="text-base sm:text-lg font-bold text-slate-900 dark:text-white">
                {t('landing.safetyTitle', 'Our Clinical Safety & Governance Standard')}
              </h3>
              <p className="mt-1.5 text-xs sm:text-sm text-slate-600 dark:text-slate-300 leading-relaxed">
                {t(
                  'landing.safetyDesc',
                  'AarogyaVani is engineered as a clinical decision-support and analysis platform. Every assessment is grounded in medical reference guidelines, verified against clinical protocols, and screened for urgent red flags. Your health information is completely confidential.'
                )}
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* ── Footer ────────────────────────────────────────────────────── */}
      <footer className="mt-auto bg-slate-900 dark:bg-black text-slate-400 dark:text-slate-400 text-xs border-t border-slate-800 dark:border-slate-900">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 py-10">
          <div className="flex flex-col md:flex-row items-center justify-between gap-6 pb-8 border-b border-slate-800 dark:border-slate-800/80">
            {/* Brand */}
            <div className="flex items-center gap-3">
              <div className="w-8 h-8 rounded-lg bg-blue-600 flex items-center justify-center text-white">
                <Activity className="w-4 h-4" />
              </div>
              <span className="text-base font-bold text-white tracking-tight">
                {brandTitle}
              </span>
              <span className="text-[11px] text-slate-500 dark:text-slate-400">
                — {t('landing.tagline', 'Technology Meets Compassionate Care')}
              </span>
            </div>

            {/* Quick Portal Links */}
            <div className="flex flex-wrap items-center justify-center gap-5 font-medium text-slate-300">
              <Link to="/login?role=patient" className="hover:text-white transition-colors">
                {t('landing.patientPortal', 'Patient Portal')}
              </Link>
              <Link to="/login?role=doctor" className="hover:text-white transition-colors">
                {t('landing.doctorPortal', 'Doctor Portal')}
              </Link>
              <Link to="/login?role=admin" className="hover:text-white transition-colors">
                {t('landing.adminPortal', 'Admin Portal')}
              </Link>
            </div>
          </div>

          {/* Languages supported list */}
          <div className="py-6 flex flex-wrap items-center justify-center md:justify-between gap-3 text-[11px] text-slate-500 dark:text-slate-400">
            <div className="flex items-center gap-2">
              <Globe className="w-3.5 h-3.5 text-slate-400" />
              <span>Supported Regional Languages:</span>
              <span className="text-slate-300 font-medium">English • తెలుగు • हिन्दी • मराठी • ಕನ್ನಡ</span>
            </div>
            <div className="text-slate-500 dark:text-slate-400">
              Emergency Helpline: <span className="text-red-400 font-semibold">108 / 112</span>
            </div>
          </div>

          {/* Bottom Copyright & Medical Disclaimer */}
          <div className="text-center pt-4 border-t border-slate-800/60 dark:border-slate-850 text-slate-500 dark:text-slate-500 text-[11px] leading-relaxed">
            <p className="mb-1">{t('common.disclaimer')}</p>
            <p>© {new Date().getFullYear()} AarogyaVani Healthcare Network. All rights reserved.</p>
          </div>
        </div>
      </footer>
    </div>
  );
}
