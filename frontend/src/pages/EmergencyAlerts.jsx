import React, { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { 
  AlertTriangle, 
  PhoneCall, 
  Ambulance, 
  ShieldAlert, 
  Volume2, 
  VolumeX, 
  MapPin, 
  HeartHandshake,
  Activity
} from 'lucide-react';
import { SUPPORTED_LANGUAGES } from '../i18n/config';

export default function EmergencyAlerts() {
  const { t, i18n } = useTranslation();
  const currentLang = SUPPORTED_LANGUAGES[i18n.language] || SUPPORTED_LANGUAGES.eng;
  const [isPlayingAlert, setIsPlayingAlert] = useState(false);

  const playVoiceAlert = () => {
    if (!('speechSynthesis' in window)) return;
    if (isPlayingAlert) {
      window.speechSynthesis.cancel();
      setIsPlayingAlert(false);
      return;
    }

    const alertText = t('emergency.spokenAlert');
    const utterance = new SpeechSynthesisUtterance(alertText);
    utterance.lang = currentLang.bcp47;
    utterance.rate = 0.9;
    utterance.pitch = 1.05;

    utterance.onstart = () => setIsPlayingAlert(true);
    utterance.onend = () => setIsPlayingAlert(false);
    utterance.onerror = () => setIsPlayingAlert(false);

    window.speechSynthesis.speak(utterance);
  };

  return (
    <div className="max-w-4xl mx-auto px-4 py-8">
      {/* High-Impact Emergency Warning Card */}
      <div className="bg-gradient-to-br from-red-600 to-rose-700 rounded-3xl text-white p-6 sm:p-10 shadow-2xl shadow-red-500/30 mb-8 border border-red-500">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-6 pb-6 border-b border-white/20">
          <div className="flex items-center gap-4">
            <div className="w-16 h-16 rounded-2xl bg-white text-red-600 flex items-center justify-center shrink-0 shadow-lg animate-pulse">
              <ShieldAlert className="w-10 h-10" />
            </div>
            <div>
              <span className="text-xs uppercase tracking-widest font-bold bg-white/20 px-3 py-1 rounded-full">
                SOS Emergency Protocol
              </span>
              <h1 className="text-2xl sm:text-3xl font-black mt-2 tracking-tight">
                {t('emergency.bannerTitle')}
              </h1>
            </div>
          </div>

          <button
            type="button"
            onClick={playVoiceAlert}
            className="flex items-center gap-2 px-4 py-2.5 rounded-xl bg-white/10 hover:bg-white/20 border border-white/30 text-white font-semibold text-sm transition-all self-start sm:self-auto"
          >
            {isPlayingAlert ? <VolumeX className="w-4 h-4" /> : <Volume2 className="w-4 h-4" />}
            <span>{isPlayingAlert ? t('common.stopListening') : t('symptoms.readAloud')}</span>
          </button>
        </div>

        <p className="mt-6 text-base sm:text-lg text-white/95 leading-relaxed font-medium">
          {t('emergency.bannerDesc')}
        </p>

        {/* Quick Emergency Dial Buttons */}
        <div className="mt-8 grid grid-cols-1 sm:grid-cols-2 gap-4">
          <a
            href="tel:108"
            className="flex items-center justify-center gap-3 py-4 px-6 rounded-2xl bg-white text-red-700 font-bold text-lg shadow-lg hover:bg-red-50 transition-transform active:scale-[0.98]"
          >
            <Ambulance className="w-6 h-6 text-red-600" />
            <span>{t('emergency.dial108')}</span>
          </a>

          <a
            href="tel:112"
            className="flex items-center justify-center gap-3 py-4 px-6 rounded-2xl bg-red-950/40 hover:bg-red-950/60 border border-white/30 text-white font-bold text-lg shadow-lg transition-transform active:scale-[0.98]"
          >
            <PhoneCall className="w-6 h-6 text-white" />
            <span>{t('emergency.dial112')}</span>
          </a>
        </div>
      </div>

      {/* Red-Flag Symptoms & First-Aid Instructions */}
      <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-6 sm:p-8 space-y-6">
        <div>
          <h2 className="text-lg font-bold text-slate-900 mb-2">
            {t('emergency.emergencySymptoms')}
          </h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 mt-4">
            <div className="p-4 rounded-xl bg-red-50/60 border border-red-100 flex items-start gap-3">
              <Activity className="w-5 h-5 text-red-600 shrink-0 mt-0.5" />
              <div>
                <h3 className="text-sm font-bold text-slate-900">
                  {i18n.language === 'tel' ? 'తీవ్రమైన గుండె నొప్పి' : i18n.language === 'hin' ? 'सीने में असहनीय दर्द' : i18n.language === 'mar' ? 'छातीत तीव्र वेदना' : i18n.language === 'kan' ? 'ತೀವ್ರ ಎದೆ ನೋವು' : 'Crushing Chest Pain'}
                </h3>
                <p className="text-xs text-slate-600 mt-0.5">
                  {i18n.language === 'tel' ? 'ఎడమ చేతికి పాకే నొప్పి లేదా విపరీతమైన చెమటలు' : i18n.language === 'hin' ? 'बाएं हाथ में फैलता दर्द या पसीना' : i18n.language === 'mar' ? 'डाव्या हाताला वेदना पसरणे किंवा खूप घाम येणे' : i18n.language === 'kan' ? 'ಎಡಗೈಗೆ ನೋವು ಹರಡುವುದು ಅಥವಾ ಅತಿಯಾದ ಬೆವರು' : 'Pain radiating to left arm or excessive sweating.'}
                </p>
              </div>
            </div>

            <div className="p-4 rounded-xl bg-red-50/60 border border-red-100 flex items-start gap-3">
              <Activity className="w-5 h-5 text-red-600 shrink-0 mt-0.5" />
              <div>
                <h3 className="text-sm font-bold text-slate-900">
                  {i18n.language === 'tel' ? 'శ్వాస ఆడకపోవడం' : i18n.language === 'hin' ? 'सांस लेने में भारी कठिनाई' : i18n.language === 'mar' ? 'श्वास घेण्यास तीव्र अडचण' : i18n.language === 'kan' ? 'ತೀವ್ರ ಉಸಿರಾಟದ ತೊಂದರೆ' : 'Severe Shortness of Breath'}
                </h3>
                <p className="text-xs text-slate-600 mt-0.5">
                  {i18n.language === 'tel' ? 'మాట్లాడలేకపోవడం లేదా పెదవులు నీలం రంగులోకి మారడం' : i18n.language === 'hin' ? 'बोलने में असमर्थता या होठों का नीला पड़ना' : i18n.language === 'mar' ? 'बोलता न येणे किंवा ओठ निळे पडणे' : i18n.language === 'kan' ? 'ಮಾತನಾಡಲು ಸಾಧ್ಯವಾಗದಿರುವುದು ಅಥವಾ ತುಟಿಗಳು ನೀಲಿ ಬಣ್ಣಕ್ಕೆ ತಿರುಗುವುದು' : 'Inability to complete sentences or blue lips.'}
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
