import React, { useState, useRef, useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import { useNavigate } from 'react-router-dom';
import {
  Send, Bot, User, Mic, MicOff, Volume2, VolumeX,
  Activity, ChevronRight, CheckCircle2, ShieldAlert,
  AlertTriangle, Stethoscope, Clock, Search
} from 'lucide-react';
import { SUPPORTED_LANGUAGES } from '../i18n/config';
import { synthesizeSpeech, sendChatMessage } from '../services/api';

// ── Urgency badge helper ─────────────────────────────────────────────
function UrgencyBadge({ urgency }) {
  const map = {
    routine:   { bg: 'bg-green-100',  text: 'text-green-800',  label: 'Routine' },
    urgent:    { bg: 'bg-amber-100',  text: 'text-amber-800',  label: 'Urgent' },
    emergency: { bg: 'bg-red-100',    text: 'text-red-800',    label: 'Emergency' },
  };
  const s = map[urgency] || map.routine;
  return (
    <span className={`inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-bold uppercase tracking-wide ${s.bg} ${s.text}`}>
      <Clock className="w-3 h-3" />
      {s.label}
    </span>
  );
}

// ── Inline Analysis Card ─────────────────────────────────────────────
function AnalysisCard({ analysis, onFindDoctor }) {
  if (!analysis || !analysis.possible_conditions?.length) return null;

  const isEmergency = analysis.overall_urgency === 'emergency';

  return (
    <div className={`w-full max-w-lg rounded-2xl border overflow-hidden shadow-md ${
      isEmergency ? 'bg-red-50 border-red-300' : 'bg-white border-blue-200'
    }`}>
      {/* Header */}
      <div className={`px-4 py-3 border-b flex items-center gap-2 ${
        isEmergency ? 'border-red-200 bg-red-100/60' : 'border-blue-100 bg-blue-50/60'
      }`}>
        <Activity className={`w-5 h-5 ${isEmergency ? 'text-red-600' : 'text-blue-600'}`} />
        <h3 className={`font-bold text-sm ${isEmergency ? 'text-red-900' : 'text-blue-900'}`}>
          Preliminary Health Analysis
        </h3>
        <div className="ml-auto">
          <UrgencyBadge urgency={analysis.overall_urgency} />
        </div>
      </div>

      <div className="p-4 space-y-3">
        {/* Detected symptoms */}
        {analysis.detected_symptoms?.length > 0 && (
          <div>
            <span className="text-[10px] font-bold uppercase tracking-wider text-slate-400 block mb-1">
              Detected Symptoms / Condition
            </span>
            <div className="flex flex-wrap gap-1">
              {analysis.detected_symptoms.map((s, i) => (
                <span key={i} className="px-2 py-0.5 bg-slate-100 text-slate-700 rounded-full text-xs font-medium">
                  {s}
                </span>
              ))}
            </div>
          </div>
        )}

        {/* Red flags */}
        {analysis.red_flags?.length > 0 && (
          <div className="p-2 bg-red-50 border border-red-200 rounded-xl flex items-start gap-2">
            <AlertTriangle className="w-4 h-4 text-red-600 shrink-0 mt-0.5" />
            <div className="text-xs text-red-800">
              {analysis.red_flags.map((f, i) => <p key={i}>{f}</p>)}
            </div>
          </div>
        )}

        {/* ── Precautions section ── */}
        {analysis.precautions?.length > 0 && (
          <div className="p-3 bg-emerald-50 border border-emerald-200 rounded-xl">
            <span className="text-[10px] font-bold uppercase tracking-wider text-emerald-700 block mb-1.5">
              🛡️ Immediate Precautions — Do This Now
            </span>
            <ul className="space-y-1.5">
              {analysis.precautions.slice(0, 6).map((step, i) => (
                <li key={i} className="flex items-start gap-2 text-xs text-emerald-900">
                  <span className="flex-shrink-0 w-4 h-4 rounded-full bg-emerald-200 text-emerald-800 flex items-center justify-center text-[10px] font-bold mt-0.5">
                    {i + 1}
                  </span>
                  <span>{step}</span>
                </li>
              ))}
            </ul>
          </div>
        )}

        {/* ── Guidance banner ── */}
        {analysis.guidance && (
          <div className="p-2 bg-blue-50 border border-blue-200 rounded-xl flex items-start gap-2">
            <Search className="w-4 h-4 text-blue-600 shrink-0 mt-0.5" />
            <div>
              <span className="text-[10px] font-bold uppercase text-blue-700 block mb-0.5">Clinical Guidance</span>
              <p className="text-xs text-blue-900">{analysis.guidance}</p>
            </div>
          </div>
        )}

        {/* Conditions */}
        <div className="space-y-2">
          {analysis.possible_conditions.map((cond, i) => (
            <div key={i} className="border border-slate-200 rounded-xl p-3 bg-slate-50/50">
              <div className="flex items-start justify-between gap-2 mb-1.5">
                <div className="flex items-center gap-1.5">
                  <CheckCircle2 className="w-4 h-4 text-blue-500 shrink-0" />
                  <span className="font-bold text-sm text-slate-900">{cond.condition}</span>
                </div>
                <UrgencyBadge urgency={cond.urgency} />
              </div>
              <p className="text-xs text-slate-600 mb-2 leading-relaxed">{cond.reason}</p>
              <div className="flex items-center justify-between">
                <span className="inline-flex items-center gap-1 px-2 py-0.5 bg-emerald-100 text-emerald-800 rounded-lg text-[10px] font-bold">
                  <Stethoscope className="w-3 h-3" />
                  {cond.recommended_specialist}
                </span>
                <button
                  onClick={() => onFindDoctor(cond)}
                  className="text-[10px] font-bold text-blue-600 hover:text-blue-800 flex items-center gap-0.5"
                >
                  Find Doctor <ChevronRight className="w-3 h-3" />
                </button>
              </div>
            </div>
          ))}
        </div>

        {/* Follow-up questions */}
        {analysis.follow_up_questions?.length > 0 && (
          <div>
            <span className="text-[10px] font-bold uppercase tracking-wider text-slate-400 block mb-1">
              Additional Information Needed
            </span>
            <ul className="text-xs text-slate-600 space-y-0.5">
              {analysis.follow_up_questions.slice(0, 4).map((q, i) => (
                <li key={i} className="flex items-start gap-1">
                  <span className="text-blue-400 mt-0.5">•</span>
                  {q}
                </li>
              ))}
            </ul>
          </div>
        )}

        {/* Disclaimer */}
        <p className="text-[10px] text-slate-400 italic pt-1 border-t border-slate-100">
          {analysis.disclaimer || "This is a preliminary AI analysis, not a confirmed diagnosis."}
        </p>
      </div>
    </div>
  );
}


// ══════════════════════════════════════════════════════════════════════
//  Chatbot Component
// ══════════════════════════════════════════════════════════════════════

export default function Chatbot() {
  const { t, i18n } = useTranslation();
  const currentLang = SUPPORTED_LANGUAGES[i18n.language] || SUPPORTED_LANGUAGES.eng;

  const [messages, setMessages] = useState([
    {
      id: 1,
      sender: 'assistant',
      text: i18n.language === 'tel'
        ? 'నమస్కారం! నేను మీ బహుభాషా AI ఆరోగ్య సహాయకుడిని. మీకు ఎలాంటి అసౌకర్యం లేదా లక్షణాలు ఉన్నాయి? తెలుగులో మాట్లాడవచ్చు లేదా టైప్ చేయవచ్చు.'
        : i18n.language === 'hin'
        ? 'नमस्ते! मैं आपका बहुभाषी AI स्वास्थ्य सहायक हूँ। आपको क्या परेशानी या लक्षण महसूस हो रहे हैं? आप हिंदी में बोल या लिख सकते हैं।'
        : i18n.language === 'mar'
        ? 'नमस्कार! मी तुमचा बहुभाषिक AI आरोग्य सहाय्यक आहे. तुम्हाला काय त्रास किंवा लक्षणे जाणवत आहेत? तुम्ही मराठीत बोलू किंवा टाइप करू शकता.'
        : i18n.language === 'kan'
        ? 'ನಮಸ್ಕಾರ! ನಾನು ನಿಮ್ಮ ಬಹುಭಾಷಾ AI ಆರೋಗ್ಯ ಸಹಾಯಕ. ನಿಮಗೆ ಯಾವ ರೀತಿಯ ತೊಂದರೆ ಅಥವಾ ರೋಗಲಕ್ಷಣಗಳು ಕಾಣಿಸಿಕೊಳ್ಳುತ್ತಿವೆ? ನೀವು ಕನ್ನಡದಲ್ಲಿ ಮಾತನಾಡಬಹುದು ಅಥವಾ ಟೈಪ್ ಮಾಡಬಹುದು.'
        : 'Hello! I am your multilingual AI health assistant. What discomfort or symptoms are you experiencing? Feel free to speak or type.',
      time: '10:00 AM',
    },
  ]);

  const [input, setInput] = useState('');
  const [isTyping, setIsTyping] = useState(false);

  // Voice Input State — uses browser SpeechRecognition API (like SymptomAnalysis)
  const [isListening, setIsListening] = useState(false);
  const recognitionRef = useRef(null);

  // Voice Output State
  const [speakingId, setSpeakingId] = useState(null);
  const audioRef = useRef(null);

  const messagesEndRef = useRef(null);
  const navigate = useNavigate();
  const [isAnalyzing, setIsAnalyzing] = useState(false);

  // Initialize SpeechRecognition
  useEffect(() => {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (SpeechRecognition) {
      const recognition = new SpeechRecognition();
      recognition.continuous = false;
      recognition.interimResults = true;
      recognitionRef.current = recognition;
    }
  }, []);

  const quickQuestions = [t('chat.q1'), t('chat.q2'), t('chat.q3')];

  // Auto-scroll to bottom
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isTyping]);

  // Cleanup audio on unmount
  useEffect(() => {
    return () => {
      if (audioRef.current) {
        audioRef.current.pause();
        audioRef.current.src = '';
      }
    };
  }, []);

  // ── Navigate to doctor search ──────────────────────────────────────
  const handleFindDoctor = (condition) => {
    navigate('/book-specialist', {
      state: {
        analysisResult: {
          isEmergency: false,
          conditions: [{ name: condition.condition }],
          canonicalSymptoms: condition.supporting_symptoms || [],
          recommendedSpecialization: condition.recommended_specialist,
          disclaimer: 'This is a preliminary AI analysis, not a confirmed diagnosis.',
        },
        specialty: condition.recommended_specialist,
        condition: condition.condition,
      },
    });
  };

  // ── Manual "Analyze my symptoms" button ────────────────────────────
  const handleAnalyzeSymptoms = async () => {
    const patientMessages = messages
      .filter((m) => m.sender === 'patient')
      .map((m) => m.text)
      .join('. ');

    if (!patientMessages.trim()) {
      alert('Please describe your symptoms in the chat first.');
      return;
    }

    setIsAnalyzing(true);
    try {
      const { analyzeSymptoms } = await import('../services/api');
      const analysisResult = await analyzeSymptoms({
        text: patientMessages,
        language: i18n.language,
      });

      setMessages((prev) => [
        ...prev,
        {
          id: Date.now(),
          sender: 'system_analysis',
          analysisData: analysisResult,
          time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
        },
      ]);
    } catch (err) {
      console.error(err);
      alert('Failed to analyze symptoms. Please try again.');
    } finally {
      setIsAnalyzing(false);
    }
  };

  // ── Send chat message ──────────────────────────────────────────────
  const handleSend = async (textToSend = input) => {
    const text = textToSend.trim();
    if (!text) return;

    const userMsg = {
      id: Date.now(),
      sender: 'patient',
      text,
      time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
    };

    setMessages((prev) => [...prev, userMsg]);
    setInput('');
    setIsTyping(true);

    try {
      // Call backend chat API — now returns { reply, action, analysis_data }
      const resp = await sendChatMessage(text, currentLang.bcp47);

      // Add the conversational reply
      const assistantMsg = {
        id: Date.now() + 1,
        sender: 'assistant',
        text: resp.reply,
        time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      };
      setMessages((prev) => [...prev, assistantMsg]);

      // If the backend detected symptoms and ran analysis, add the analysis card
      if (resp.action === 'analysis_available' && resp.analysis_data) {
        const analysisMsg = {
          id: Date.now() + 2,
          sender: 'system_analysis',
          analysisData: resp.analysis_data,
          time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
        };
        setMessages((prev) => [...prev, analysisMsg]);
      }
    } catch (err) {
      console.error(err);
      setMessages((prev) => [
        ...prev,
        {
          id: Date.now() + 1,
          sender: 'assistant',
          text:
            i18n.language === 'tel'
              ? 'క్షమించండి, సర్వర్ సమస్య ఉంది.'
              : i18n.language === 'hin'
              ? 'क्षमा करें, सर्वर में समस्या है।'
              : i18n.language === 'mar'
              ? 'क्षमस्व, सर्व्हरशी संपर्क साधताना समस्या येत आहे.'
              : i18n.language === 'kan'
              ? 'ಕ್ಷಮಿಸಿ, ಸರ್ವರ್ ಸಂಪರ್ಕಿಸುವಲ್ಲಿ ಸಮಸ್ಯೆಯಾಗಿದೆ.'
              : 'Sorry, I am having trouble connecting to the server right now.',
          time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
        },
      ]);
    } finally {
      setIsTyping(false);
    }
  };

  // ── Voice input (Browser SpeechRecognition — same approach as SymptomAnalysis) ──
  const toggleListening = async () => {
    if (isListening) {
      if (recognitionRef.current) {
        recognitionRef.current.stop();
      }
      setIsListening(false);
      return;
    }

    if (!recognitionRef.current) {
      alert("Speech recognition is not supported in this browser. Please use Chrome, Edge, or Safari.");
      return;
    }

    // Check microphone access
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      stream.getTracks().forEach(track => track.stop());
    } catch (err) {
      console.error('Error accessing microphone:', err);
      alert('Microphone access denied. Please allow microphone permissions in your browser.');
      return;
    }

    try {
      const recognition = recognitionRef.current;
      recognition.lang = currentLang.bcp47;

      let finalTranscript = '';

      recognition.onstart = () => {
        setIsListening(true);
      };

      recognition.onresult = (event) => {
        let interim = '';
        for (let i = event.resultIndex; i < event.results.length; i++) {
          const result = event.results[i];
          if (result.isFinal) {
            finalTranscript += result[0].transcript + ' ';
          } else {
            interim += result[0].transcript;
          }
        }
        // Show interim results in the input field
        setInput(finalTranscript + interim);
      };

      recognition.onerror = (event) => {
        console.error("Speech recognition error", event.error);
        if (event.error === 'not-allowed') {
          alert('Microphone access denied. Please check your browser permissions.');
        } else if (event.error === 'no-speech') {
          alert('No speech detected. Please try speaking again.');
        } else if (event.error === 'network') {
          alert('Network failure occurred during speech recognition. Please check your connection.');
        }
        setIsListening(false);
      };

      recognition.onend = () => {
        setIsListening(false);
        // Auto-send the recognized text
        const trimmed = finalTranscript.trim();
        if (trimmed) {
          setInput(trimmed);
          // Use setTimeout to ensure state is updated before sending
          setTimeout(() => handleSend(trimmed), 100);
        }
      };

      recognition.start();
    } catch (err) {
      console.error('Error starting recognition:', err);
      alert('Failed to start speech recognition. Please try again.');
      setIsListening(false);
    }
  };

  // ── TTS ────────────────────────────────────────────────────────────
  const handleSpeech = async (msgId, text) => {
    if (speakingId === msgId) {
      if (audioRef.current) {
        audioRef.current.pause();
        audioRef.current.currentTime = 0;
      }
      setSpeakingId(null);
      return;
    }

    if (audioRef.current) {
      audioRef.current.pause();
      audioRef.current.currentTime = 0;
    }

    try {
      setSpeakingId(msgId);
      const audioUrl = await synthesizeSpeech(text, currentLang.bcp47);
      const audio = new Audio(audioUrl);
      audioRef.current = audio;

      audio.onended = () => setSpeakingId(null);
      audio.onerror = () => setSpeakingId(null);

      await audio.play();
    } catch (err) {
      console.error(err);
      alert(err.response?.data?.detail || 'TTS service unavailable.');
      setSpeakingId(null);
    }
  };

  // ── Render ─────────────────────────────────────────────────────────
  return (
    <div className="max-w-4xl mx-auto px-4 py-6 h-[calc(100vh-5rem)] flex flex-col">
      {/* Chat Header */}
      <div className="flex items-center justify-between p-4 bg-white rounded-2xl border border-slate-200 shadow-sm mb-4">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-blue-600 text-white flex items-center justify-center shadow-md">
            <Bot className="w-6 h-6" />
          </div>
          <div>
            <h1 className="text-base font-bold text-slate-900">{t('chat.title')}</h1>
            <p className="text-xs text-slate-500">
              {currentLang.nativeLabel} ({currentLang.code})
            </p>
          </div>
        </div>
        <div className="text-xs text-slate-500 bg-slate-100 px-3 py-1.5 rounded-lg border border-slate-200 hidden sm:block">
          {t('common.disclaimer')}
        </div>
      </div>

      {/* Messages Stream */}
      <div className="flex-1 overflow-y-auto space-y-4 p-4 bg-slate-50 rounded-2xl border border-slate-200 mb-4">
        {messages.map((msg) => {
          // ── Inline Analysis Card ──────────────────────────────────
          if (msg.sender === 'system_analysis') {
            return (
              <div key={msg.id} className="my-4 flex justify-center">
                <AnalysisCard
                  analysis={msg.analysisData}
                  onFindDoctor={handleFindDoctor}
                />
              </div>
            );
          }

          // ── Legacy system_ml card (backward compat) ───────────────
          if (msg.sender === 'system_ml') {
            return (
              <div key={msg.id} className="my-4 flex justify-center">
                <AnalysisCard
                  analysis={msg.analysis}
                  onFindDoctor={handleFindDoctor}
                />
              </div>
            );
          }

          // ── Normal text messages ──────────────────────────────────
          return (
            <div
              key={msg.id}
              className={`flex items-start gap-3 ${
                msg.sender === 'patient' ? 'flex-row-reverse' : ''
              }`}
            >
              <div
                className={`w-8 h-8 rounded-full flex items-center justify-center shrink-0 text-white text-xs ${
                  msg.sender === 'patient' ? 'bg-indigo-600' : 'bg-blue-600'
                }`}
              >
                {msg.sender === 'patient' ? (
                  <User className="w-4 h-4" />
                ) : (
                  <Bot className="w-4 h-4" />
                )}
              </div>

              <div
                className={`max-w-[80%] rounded-2xl px-4 py-3 shadow-sm text-sm ${
                  msg.sender === 'patient'
                    ? 'bg-blue-600 text-white rounded-tr-none'
                    : 'bg-white text-slate-800 rounded-tl-none border border-slate-200'
                }`}
              >
                <p className="leading-relaxed whitespace-pre-wrap">{msg.text}</p>
                <div className="flex items-center justify-between gap-4 mt-1.5 text-[10px] opacity-75">
                  <span>{msg.time}</span>
                  {msg.sender === 'assistant' && (
                    <button
                      type="button"
                      onClick={() => handleSpeech(msg.id, msg.text)}
                      className="hover:opacity-100 p-0.5"
                      title={t('symptoms.readAloud')}
                    >
                      {speakingId === msg.id ? (
                        <VolumeX className="w-3.5 h-3.5" />
                      ) : (
                        <Volume2 className="w-3.5 h-3.5" />
                      )}
                    </button>
                  )}
                </div>
              </div>
            </div>
          );
        })}

        {isTyping && (
          <div className="flex items-center gap-2 text-slate-400 text-xs italic p-2">
            <Bot className="w-4 h-4 animate-spin text-blue-600" />
            <span>{t('chat.listening')}</span>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Suggested Questions & ML Analysis */}
      <div className="flex flex-wrap gap-2 mb-3">
        <button
          onClick={handleAnalyzeSymptoms}
          disabled={isAnalyzing}
          className="text-xs bg-emerald-600 hover:bg-emerald-700 text-white font-bold border-none px-4 py-1.5 rounded-full transition-colors flex items-center gap-1 shadow-sm disabled:opacity-50"
        >
          {isAnalyzing ? 'Analyzing...' : 'Analyze my symptoms'}
          <Activity className="w-3.5 h-3.5" />
        </button>
        {quickQuestions.map((q, i) => (
          <button
            key={i}
            type="button"
            onClick={() => handleSend(q)}
            className="text-xs bg-white hover:bg-blue-50 text-slate-700 hover:text-blue-700 border border-slate-200 hover:border-blue-200 px-3 py-1.5 rounded-full transition-colors"
          >
            {q}
          </button>
        ))}
      </div>

      {/* Input Field */}
      <div className="relative flex items-center gap-2">
        <button
          type="button"
          onClick={toggleListening}
          className={`p-3 rounded-xl transition-all flex items-center justify-center shrink-0 ${
            isListening
              ? 'bg-red-100 text-red-600 animate-pulse'
              : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
          }`}
          title="Voice Input"
        >
          {isListening ? (
            <MicOff className="w-5 h-5" />
          ) : (
            <Mic className="w-5 h-5" />
          )}
        </button>

        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && handleSend()}
          placeholder={
            isListening
              ? 'Listening...'
              : t('chat.placeholder')
          }
          className="flex-1 px-4 py-3 rounded-xl border border-slate-300 focus:ring-2 focus:ring-blue-500 focus:border-blue-500 text-sm outline-none bg-white shadow-sm"
        />

        <button
          type="button"
          onClick={() => handleSend()}
          disabled={!input.trim()}
          className="px-5 py-3 rounded-xl bg-blue-600 hover:bg-blue-700 disabled:opacity-50 text-white font-semibold text-sm shadow-md transition-all flex items-center gap-1.5"
        >
          <span>{t('chat.send')}</span>
          <Send className="w-4 h-4" />
        </button>
      </div>
    </div>
  );
}
