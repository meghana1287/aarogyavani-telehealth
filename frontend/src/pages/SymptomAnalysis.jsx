import React, { useState, useEffect, useRef } from 'react';
import { useTranslation } from 'react-i18next';
import { useNavigate } from 'react-router-dom';
import { 
  Mic, 
  MicOff, 
  RotateCcw, 
  Send, 
  Volume2, 
  VolumeX, 
  AlertTriangle, 
  CheckCircle2, 
  Activity, 
  ShieldAlert,
  ShieldCheck,
  ArrowRight,
  Info,
  ChevronRight,
  ListChecks
} from 'lucide-react';
import { SUPPORTED_LANGUAGES } from '../i18n/config';
import { transcribeAudio, synthesizeSpeech, analyzeSymptoms } from '../services/api';

export default function SymptomAnalysis() {
  const { t, i18n } = useTranslation();
  const navigate = useNavigate();
  const [isListening, setIsListening] = useState(false);
  const [transcript, setTranscript] = useState('');
  const [isEditing, setIsEditing] = useState(false);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [analysisResult, setAnalysisResult] = useState(null);
  
  const [isProcessingVoice, setIsProcessingVoice] = useState(false);
  
  const [isSpeaking, setIsSpeaking] = useState(false);
  const audioRef = useRef(null);
  
  const currentLang = SUPPORTED_LANGUAGES[i18n.language] || SUPPORTED_LANGUAGES.eng;


  // SpeechRecognition refs
  const recognitionRef = useRef(null);
  const sessionTranscriptRef = useRef('');

  useEffect(() => {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (SpeechRecognition) {
      const recognition = new SpeechRecognition();
      recognition.continuous = true;
      recognition.interimResults = true;
      recognitionRef.current = recognition;
    }
  }, []);

  const toggleListening = async () => {
    if (isListening) {
      if (recognitionRef.current) {
        recognitionRef.current.stop();
      }
      setIsListening(false);
      
      // Check if any transcript was produced
      setTimeout(() => {
        setTranscript(prev => {
          if (!prev || !prev.trim()) {
            alert('Poor or empty transcription. Please try speaking clearly again.');
          }
          return prev;
        });
      }, 500); // Give it a moment to process any final results
      return;
    }

    if (!recognitionRef.current) {
      alert("Speech recognition is not supported in this browser. Please use Chrome, Edge, or Safari.");
      return;
    }

    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      stream.getTracks().forEach(track => track.stop());
    } catch (err) {
      console.error('Error accessing microphone:', err);
      alert('Microphone access denied. Please allow microphone permissions in your browser.');
      setIsListening(false);
      return;
    }

    try {
      const recognition = recognitionRef.current;
      recognition.lang = currentLang.bcp47;
      
      // Start with whatever is already in the text box
      sessionTranscriptRef.current = transcript ? transcript + " " : "";

      recognition.onstart = () => {
        setIsListening(true);
        setIsEditing(true);
      };

      recognition.onresult = (event) => {
        let currentInterim = '';
        let currentFinal = '';

        for (let i = event.resultIndex; i < event.results.length; i++) {
          const result = event.results[i];
          if (result.isFinal) {
            currentFinal += result[0].transcript + ' ';
          } else {
            currentInterim += result[0].transcript;
          }
        }

        if (currentFinal) {
          sessionTranscriptRef.current += currentFinal;
        }
        
        setTranscript(sessionTranscriptRef.current + currentInterim);
      };

      recognition.onerror = (event) => {
        console.error("Speech recognition error", event.error);
        if (event.error === 'not-allowed') {
          alert('Microphone access denied. Please check your browser permissions.');
        } else if (event.error === 'no-speech') {
          alert('No speech detected. Please try speaking again.');
        } else if (event.error === 'network') {
          alert('Network failure occurred during speech recognition. Please check your connection.');
        } else {
          alert(`Speech recognition error: ${event.error}`);
        }
        setIsListening(false);
      };

      recognition.onend = () => {
        setIsListening(false);
      };

      recognition.start();
    } catch (err) {
      console.error('Error starting recognition:', err);
      alert('Failed to start speech recognition. Please try again.');
      setIsListening(false);
    }
  };

  const handleAnalyze = async () => {
    if (!transcript.trim()) return;

    setIsAnalyzing(true);
    setAnalysisResult(null);

    try {
      const resp = await analyzeSymptoms(transcript, currentLang.bcp47);
      
      const canonical = Array.isArray(resp.detected_symptoms)
        ? resp.detected_symptoms
        : [];

      // Transform backend response to frontend UI expectations
      setAnalysisResult({
        success: resp.success,
        originalInput: resp.original_input,
        canonicalSymptoms: canonical,
        conditions: resp.possible_conditions || [],
        followUpQuestions: resp.follow_up_questions || [],
        redFlags: resp.red_flags || [],
        overallUrgency: resp.overall_urgency || "routine",
        precautions: resp.precautions || [],
        guidance: resp.guidance || "",
        disclaimer: resp.disclaimer || "Not a confirmed diagnosis."
      });
    } catch (err) {
      console.error("Symptom analysis error:", err);
      alert("Failed to analyze symptoms. Please try again.");
    } finally {
      setIsAnalyzing(false);
    }
  };

  // Text to Speech playback using Backend API
  const handleSpeak = async (text) => {
    if (isSpeaking) {
      // Stop current playback
      if (audioRef.current) {
        audioRef.current.pause();
        audioRef.current.currentTime = 0;
      }
      setIsSpeaking(false);
      return;
    }

    try {
      setIsSpeaking(true);
      const audioUrl = await synthesizeSpeech(text, currentLang.bcp47);
      const audio = new Audio(audioUrl);
      audioRef.current = audio;
      
      audio.onended = () => setIsSpeaking(false);
      audio.onerror = () => setIsSpeaking(false);
      
      await audio.play();
    } catch (err) {
      console.error(err);
      alert(err.response?.data?.detail || "TTS service unavailable.");
      setIsSpeaking(false);
    }
  };
  
  // Cleanup audio on unmount
  useEffect(() => {
    return () => {
      if (audioRef.current) {
        audioRef.current.pause();
        audioRef.current.src = "";
      }
    };
  }, []);

  return (
    <div className="max-w-4xl mx-auto px-4 py-8">
      {/* Header */}
      <div className="text-center mb-8">
        <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-blue-50 text-blue-700 text-xs font-semibold mb-3 border border-blue-200">
          <Activity className="w-3.5 h-3.5" />
          <span>{currentLang.nativeLabel} ({currentLang.code})</span>
        </div>
        <h1 className="text-3xl font-bold text-slate-900 tracking-tight">
          {t('symptoms.title')}
        </h1>
        <p className="text-slate-600 mt-2 max-w-2xl mx-auto text-sm sm:text-base">
          {t('symptoms.subtitle')}
        </p>
      </div>

      {/* Main Input Card: Voice & Text */}
      <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-6 sm:p-8 mb-8">
        {/* Step 1 & 2: Microphone & Audio Status */}
        <div className="flex flex-col items-center justify-center p-6 bg-slate-50 rounded-2xl border border-dashed border-slate-300 mb-6">
          <button
            type="button"
            disabled={isProcessingVoice}
            onClick={toggleListening}
            className={`w-20 h-20 rounded-full flex items-center justify-center transition-all shadow-lg ${
              isListening
                ? 'bg-red-600 text-white animate-pulse ring-8 ring-red-100 shadow-red-500/30'
                : 'bg-blue-600 hover:bg-blue-700 text-white shadow-blue-500/25 hover:scale-105'
            } disabled:opacity-50`}
            title={t('common.voiceInput')}
          >
            {isProcessingVoice ? <div className="animate-spin w-8 h-8 border-4 border-white border-t-transparent rounded-full" /> 
              : isListening ? <MicOff className="w-9 h-9" /> : <Mic className="w-9 h-9" />}
          </button>
          <p className="mt-4 text-sm font-semibold text-slate-700">
            {isProcessingVoice ? "Processing speech on server..." : isListening ? t('symptoms.listeningStatus') : t('symptoms.voicePrompt')}
          </p>
          <span className="text-xs text-slate-400 mt-1">
            {t('nav.language')}: {currentLang.nativeLabel} ({currentLang.bcp47})
          </span>
        </div>

        {/* Step 3 & 4: Review and Edit Transcript */}
        <div className="space-y-3">
          <div className="flex items-center justify-between">
            <label className="block text-sm font-semibold text-slate-800">
              {t('symptoms.transcriptLabel')}
            </label>
            {transcript && (
              <span className="text-xs text-blue-600 font-medium bg-blue-50 px-2 py-0.5 rounded">
                {t('symptoms.editTranscriptPrompt')}
              </span>
            )}
          </div>
          <textarea
            rows={4}
            value={transcript}
            onChange={(e) => setTranscript(e.target.value)}
            placeholder={t('symptoms.transcriptPlaceholder')}
            className="w-full p-4 rounded-xl border border-slate-300 focus:ring-2 focus:ring-blue-500 focus:border-blue-500 text-sm sm:text-base outline-none transition-all"
          />

          <div className="flex flex-wrap items-center justify-between gap-3 pt-2">
            <button
              type="button"
              onClick={() => { setTranscript(''); setAnalysisResult(null); }}
              className="px-4 py-2 rounded-xl text-slate-500 hover:text-slate-700 hover:bg-slate-100 text-sm font-medium transition-colors"
            >
              {t('symptoms.clearButton')}
            </button>

            {/* Step 5: Submit Corrected Transcript */}
            <button
              type="button"
              disabled={!transcript.trim() || isAnalyzing}
              onClick={handleAnalyze}
              className="flex items-center gap-2 px-6 py-2.5 rounded-xl bg-blue-600 hover:bg-blue-700 disabled:opacity-50 text-white font-semibold text-sm shadow-md shadow-blue-500/25 transition-all"
            >
              <span>{isAnalyzing ? t('symptoms.analyzing') : t('symptoms.analyzeButton')}</span>
              <Send className="w-4 h-4" />
            </button>
          </div>
        </div>
      </div>

      {/* Non-diagnostic Disclaimer Banner */}
      <div className="flex items-start gap-3 p-4 rounded-xl bg-amber-50 border border-amber-200 text-amber-800 text-xs sm:text-sm mb-8">
        <Info className="w-5 h-5 text-amber-600 shrink-0 mt-0.5" />
        <div>
          <span className="font-semibold">{t('common.disclaimer')}</span>
        </div>
      </div>

      {/* Step 6: Results Card */}
      {analysisResult && (
        <div className={`rounded-2xl border shadow-lg p-6 sm:p-8 animate-in fade-in slide-in-from-bottom-4 duration-300 ${
          analysisResult.overallUrgency === 'emergency' || analysisResult.overallUrgency === 'urgent'
            ? 'bg-red-50 border-red-300 text-red-900'
            : 'bg-white border-slate-200'
        }`}>
          {/* Header & Urgency */}
          <div className="flex flex-wrap items-center justify-between gap-4 pb-6 border-b border-slate-100">
            <div>
              <h2 className="text-xl font-bold text-slate-900 mb-2">PRELIMINARY AI HEALTH ANALYSIS</h2>
              <span className="text-xs uppercase tracking-wider font-bold text-slate-400 block mb-1">
                Overall Urgency
              </span>
              <div className="flex items-center gap-2">
                {analysisResult.overallUrgency === 'emergency' ? (
                  <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-sm font-bold bg-red-600 text-white">
                    <ShieldAlert className="w-4 h-4" />
                    EMERGENCY
                  </span>
                ) : analysisResult.overallUrgency === 'urgent' ? (
                  <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-sm font-bold bg-orange-600 text-white">
                    <AlertTriangle className="w-4 h-4" />
                    URGENT
                  </span>
                ) : analysisResult.overallUrgency === 'needs_medical_review' ? (
                  <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-sm font-bold bg-amber-100 text-amber-900 border border-amber-300">
                    <Activity className="w-4 h-4" />
                    NEEDS MEDICAL REVIEW
                  </span>
                ) : (
                  <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-sm font-bold bg-emerald-100 text-emerald-800">
                    <CheckCircle2 className="w-4 h-4" />
                    ROUTINE
                  </span>
                )}
              </div>
            </div>
            
            <button
              type="button"
              onClick={() => handleSpeak(analysisResult.disclaimer)}
              className={`flex items-center gap-2 px-4 py-2 rounded-xl text-sm font-semibold transition-all ${
                isSpeaking
                  ? 'bg-blue-600 text-white animate-pulse'
                  : 'bg-slate-100 hover:bg-slate-200 text-slate-800'
              }`}
            >
              {isSpeaking ? <VolumeX className="w-4 h-4" /> : <Volume2 className="w-4 h-4" />}
              <span>{t('symptoms.readAloud')}</span>
            </button>
          </div>

          {/* Red Flags Notice */}
          {analysisResult.redFlags && analysisResult.redFlags.length > 0 && (
            <div className="my-4 p-4 rounded-xl bg-red-100 border border-red-300 text-red-900 flex flex-col gap-2 text-sm">
              <div className="flex items-center gap-2">
                <ShieldAlert className="w-5 h-5 text-red-600 shrink-0" />
                <span className="font-bold">Red Flags Detected:</span>
              </div>
              <ul className="list-disc pl-8">
                {analysisResult.redFlags.map((flag, idx) => (
                  <li key={idx}>{flag}</li>
                ))}
              </ul>
            </div>
          )}

          {/* ── Preliminary Precautions ── */}
          {analysisResult.precautions && analysisResult.precautions.length > 0 && (
            <div className="my-5 p-5 rounded-xl bg-emerald-50 border border-emerald-200">
              <div className="flex items-center gap-2 mb-3">
                <ShieldCheck className="w-5 h-5 text-emerald-600 shrink-0" />
                <h4 className="text-sm font-bold text-emerald-900 uppercase tracking-wide">
                  Preliminary Precautions — What To Do Right Now
                </h4>
              </div>
              <ul className="space-y-2">
                {analysisResult.precautions.map((step, idx) => (
                  <li key={idx} className="flex items-start gap-2.5 text-sm text-emerald-900">
                    <span className="mt-0.5 flex-shrink-0 w-5 h-5 rounded-full bg-emerald-200 text-emerald-800 flex items-center justify-center text-xs font-bold">
                      {idx + 1}
                    </span>
                    <span>{step}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}

          {/* ── Guidance Banner ── */}
          {analysisResult.guidance && (
            <div className="my-4 p-4 rounded-xl bg-blue-50 border border-blue-200 flex items-start gap-3">
              <ListChecks className="w-5 h-5 text-blue-600 shrink-0 mt-0.5" />
              <div>
                <span className="text-xs font-bold uppercase tracking-wide text-blue-700 block mb-0.5">
                  Clinical Guidance
                </span>
                <p className="text-sm text-blue-900">{analysisResult.guidance}</p>
              </div>
            </div>
          )}

          {/* Detected Symptoms */}
          <div className="my-6">
            <h4 className="text-xs font-bold uppercase tracking-wider text-slate-500 mb-2">
              Detected Symptoms
            </h4>
            <div className="flex flex-wrap gap-2">
              {analysisResult.canonicalSymptoms.map((tok, i) => (
                <span key={i} className="px-3 py-1 rounded-lg bg-blue-50 text-blue-700 text-sm font-medium border border-blue-200">
                  {tok}
                </span>
              ))}
              {analysisResult.canonicalSymptoms.length === 0 && (
                <span className="text-sm text-slate-500 italic">No specific symptoms parsed.</span>
              )}
            </div>
          </div>

          {/* Multiple Possible Conditions */}
          <div className="my-6">
            <h3 className="text-base font-bold text-slate-900 mb-4">
              Possible Conditions
            </h3>
            {analysisResult.conditions.length === 0 ? (
              <p className="text-slate-600 text-sm italic">No specific conditions could be matched. Please provide more details.</p>
            ) : (
              <div className="space-y-4">
                {analysisResult.conditions.map((cond, idx) => (
                  <div key={idx} className="p-5 bg-white rounded-xl border border-slate-200 shadow-sm">
                    <div className="flex items-start justify-between flex-wrap gap-4 mb-3">
                      <div>
                        <h4 className="text-lg font-bold text-slate-900">{idx + 1}. {cond.condition}</h4>
                        <span className="inline-block mt-1 px-2.5 py-0.5 rounded text-xs font-semibold bg-slate-100 text-slate-700">
                          Urgency: {cond.urgency}
                        </span>
                      </div>
                      <button
                        onClick={() => navigate('/book-specialist', { state: { specialty: cond.recommended_specialist, condition: cond.condition } })}
                        className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-blue-600 hover:bg-blue-700 text-white text-sm font-bold shadow transition-all hover:-translate-y-0.5"
                      >
                        <span>Find {cond.recommended_specialist || "Specialist"}</span>
                        <ChevronRight className="w-4 h-4" />
                      </button>
                    </div>
                    
                    <div className="text-sm text-slate-700 space-y-2 mt-4">
                      <p><span className="font-semibold">Why it may be related:</span> {cond.reason}</p>
                      {cond.supporting_symptoms && cond.supporting_symptoms.length > 0 && (
                        <p><span className="font-semibold">Supporting symptoms:</span> {cond.supporting_symptoms.join(', ')}</p>
                      )}
                      <p><span className="font-semibold">Recommended specialist:</span> {cond.recommended_specialist}</p>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Follow-Up Questions (Additional Info) */}
          {analysisResult.followUpQuestions && analysisResult.followUpQuestions.length > 0 && (
            <div className="my-6 pt-6 border-t border-slate-100">
              <h4 className="text-sm font-bold text-slate-900 mb-3 flex items-center gap-2">
                <Info className="w-4 h-4 text-blue-600" />
                Additional Information Needed
              </h4>
              <ul className="list-disc pl-6 space-y-1 text-sm text-slate-700">
                {analysisResult.followUpQuestions.map((q, idx) => (
                  <li key={idx}>{q}</li>
                ))}
              </ul>
            </div>
          )}

          {/* Disclaimer at bottom */}
          <div className="mt-8 pt-6 border-t border-slate-200 text-center">
            <p className="text-xs text-slate-500 font-medium italic">
              "{analysisResult.disclaimer}"
            </p>
          </div>
        </div>
      )}
      </div>
    );
  }
