import React from 'react';
import { Link } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { 
  Activity, 
  Mic, 
  MessageSquare, 
  Calendar, 
  ShieldAlert, 
  Languages, 
  CheckCircle2, 
  ArrowRight,
  Heart,
  Stethoscope
} from 'lucide-react';
import { SUPPORTED_LANGUAGES } from '../i18n/config';

export default function Home() {
  const { t, i18n } = useTranslation();
  const currentLang = SUPPORTED_LANGUAGES[i18n.language] || SUPPORTED_LANGUAGES.eng;

  return (
    <div className="space-y-16 py-8">
      {/* Hero Section */}
      <section className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 text-center pt-8">
        <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-blue-50 text-blue-700 text-xs font-semibold mb-6 border border-blue-200 shadow-sm">
          <Languages className="w-4 h-4 text-blue-600" />
          <span>{currentLang.nativeLabel} • {t('common.appTagline')}</span>
        </div>

        <h1 className="text-3xl sm:text-5xl lg:text-6xl font-extrabold text-slate-900 tracking-tight leading-tight max-w-4xl mx-auto">
          {i18n.language === 'tel' ? (
            <>మీ భాషలో <span className="bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent">వాయిస్ AI టెలిహెల్త్</span> మరియు ఆరోగ్య సంరక్షణ</>
          ) : i18n.language === 'hin' ? (
            <>आपकी अपनी भाषा में <span className="bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent">वॉयस AI टेलीहेल्थ</span> और स्वास्थ्य सेवा</>
          ) : i18n.language === 'mar' ? (
            <>तुमच्या स्वतःच्या भाषेत <span className="bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent">व्हॉइस AI टेलिहेल्थ</span> आणि आरोग्य सेवा</>
          ) : i18n.language === 'kan' ? (
            <>ನಿಮ್ಮದೇ ಭಾಷೆಯಲ್ಲಿ <span className="bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent">ವಾಯ್ಸ್ AI ಟೆಲಿಹೆಲ್ತ್</span> ಮತ್ತು ಆರೋಗ್ಯ ಸೇವೆ</>
          ) : (
            <>Voice-Enabled <span className="bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent">AI Telehealth</span> in Your Native Language</>
          )}
        </h1>

        <p className="mt-6 text-base sm:text-lg text-slate-600 max-w-2xl mx-auto leading-relaxed">
          {t('symptoms.subtitle')}
        </p>

        <div className="mt-8 flex flex-wrap items-center justify-center gap-4">
          <Link
            to="/symptoms"
            className="flex items-center gap-2 px-8 py-3.5 rounded-2xl bg-blue-600 hover:bg-blue-700 text-white font-bold text-base shadow-lg shadow-blue-500/25 transition-all hover:scale-105 active:scale-95"
          >
            <Mic className="w-5 h-5" />
            <span>{t('symptoms.analyzeButton')}</span>
          </Link>

          <Link
            to="/chat"
            className="flex items-center gap-2 px-8 py-3.5 rounded-2xl bg-white hover:bg-slate-50 text-slate-700 font-semibold text-base border border-slate-200 shadow-sm transition-all"
          >
            <MessageSquare className="w-5 h-5 text-indigo-600" />
            <span>{t('nav.chatbot')}</span>
          </Link>
        </div>

        {/* Clinical Disclaimer Notice */}
        <div className="mt-8 inline-block text-xs text-slate-500 bg-slate-100/80 px-4 py-2 rounded-full border border-slate-200">
          {t('common.disclaimer')}
        </div>
      </section>

      {/* Feature Highlights Grid */}
      <section className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
          {/* Feature 1 */}
          <div className="p-8 rounded-3xl bg-white border border-slate-200 shadow-sm hover:shadow-md transition-all">
            <div className="w-14 h-14 rounded-2xl bg-blue-50 text-blue-600 flex items-center justify-center mb-6">
              <Mic className="w-7 h-7" />
            </div>
            <h3 className="text-lg font-bold text-slate-900 mb-2">
              {i18n.language === 'tel' ? 'వాయిస్ ఇన్‌పుట్ & ఎడిటింగ్' : i18n.language === 'hin' ? 'वॉयस इनपुट और संपादन' : '7-Step Voice Workflow'}
            </h3>
            <p className="text-sm text-slate-600 leading-relaxed">
              {i18n.language === 'tel'
                ? 'మీరు మాట్లాడిన తర్వాత ట్రాన్స్‌క్రిప్ట్‌ను సమీక్షించి సరిచేసుకోవచ్చు. Scikit-learn AI సరైన ట్రయాజ్ చేస్తుంది.'
                : i18n.language === 'hin'
                ? 'बोलने के बाद अपनी ट्रांसक्रिप्ट की समीक्षा करें और सुधारें। Scikit-learn AI सटीक ट्राइएज प्रदान करता है।'
                : 'Speak symptoms in English, Telugu, or Hindi. Review, edit your transcript, and receive instant triage.'}
            </p>
          </div>

          {/* Feature 2 */}
          <div className="p-8 rounded-3xl bg-white border border-slate-200 shadow-sm hover:shadow-md transition-all">
            <div className="w-14 h-14 rounded-2xl bg-red-50 text-red-600 flex items-center justify-center mb-6">
              <ShieldAlert className="w-7 h-7" />
            </div>
            <h3 className="text-lg font-bold text-slate-900 mb-2">
              {t('nav.emergency')} (Sub-50ms)
            </h3>
            <p className="text-sm text-slate-600 leading-relaxed">
              {i18n.language === 'tel'
                ? 'గుండె నొప్పి, శ్వాస ఆడకపోవడం వంటి అత్యవసర లక్షణాలను గుర్తించి తక్షణమే 108/112 కాల్ సదుపాయాన్ని అందిస్తుంది.'
                : i18n.language === 'hin'
                ? 'सीने में दर्द या सांस की तकलीफ जैसे गंभीर संकेतों को पहचानकर तुरंत 108/112 कॉल सुविधा देता है।'
                : 'Deterministic tripwires catch red-flag indicators instantly, opening emergency SOS calling.'}
            </p>
          </div>

          {/* Feature 3 */}
          <div className="p-8 rounded-3xl bg-white border border-slate-200 shadow-sm hover:shadow-md transition-all">
            <div className="w-14 h-14 rounded-2xl bg-indigo-50 text-indigo-600 flex items-center justify-center mb-6">
              <Stethoscope className="w-7 h-7" />
            </div>
            <h3 className="text-lg font-bold text-slate-900 mb-2">
              {t('nav.doctorDashboard')}
            </h3>
            <p className="text-sm text-slate-600 leading-relaxed">
              {i18n.language === 'tel'
                ? 'వైద్యులు మీ అసలు తెలుగు ట్రాన్స్‌క్రిప్ట్‌ను మరియు ప్రామాణిక మెడికల్ సారాంశాన్ని ఒకే చోట చూడగలరు.'
                : i18n.language === 'hin'
                ? 'डॉक्टर आपकी मूल हिंदी ट्रांसक्रिप्ट और मानकीकृत अंग्रेजी सारांश दोनों एक साथ देख सकते हैं।'
                : 'Doctors see verbatim native transcripts alongside canonical clinical summaries side-by-side.'}
            </p>
          </div>
        </div>
      </section>
    </div>
  );
}
