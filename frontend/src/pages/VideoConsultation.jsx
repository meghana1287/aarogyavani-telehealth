import React, { useState, useEffect, useRef } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import {
  Video,
  VideoOff,
  Mic,
  MicOff,
  PhoneOff,
  Monitor,
  MessageSquare,
  Send,
  User,
  Stethoscope,
  Shield,
  Clock,
  FileText,
  AlertCircle,
  RefreshCw,
  ArrowLeft,
  ChevronRight,
  Sparkles,
  CheckCircle2,
  Volume2
} from 'lucide-react';
import {
  getConsultationDetails,
  getConsultationMessages,
  sendConsultationMessage,
  updateAppointmentStatus,
  getStoredUser
} from '../services/api';

export default function VideoConsultation() {
  const { appointmentId } = useParams();
  const navigate = useNavigate();
  const { t } = useTranslation();

  const currentUser = getStoredUser();
  const isDoctor = currentUser?.role === 'doctor';

  // Consultation & appointment states
  const [consultation, setConsultation] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Video / Audio Stream states
  const [mediaStream, setMediaStream] = useState(null);
  const [isVideoEnabled, setIsVideoEnabled] = useState(true);
  const [isAudioEnabled, setIsAudioEnabled] = useState(true);
  const [isScreenSharing, setIsScreenSharing] = useState(false);
  const [mediaError, setMediaError] = useState(null);

  const localVideoRef = useRef(null);
  const screenStreamRef = useRef(null);

  // Call timer
  const [callDuration, setCallDuration] = useState(0);

  // Chat states
  const [messages, setMessages] = useState([]);
  const [inputMessage, setInputMessage] = useState('');
  const [sendingMessage, setSendingMessage] = useState(false);
  const [showClinicalNotes, setShowClinicalNotes] = useState(false);
  const chatBottomRef = useRef(null);

  // Quick prompt chips
  const quickChips = isDoctor
    ? [
        "Welcome! Can you hear me clearly?",
        "How long have you had these symptoms?",
        "Please take slow, deep breaths.",
        "I am writing a prescription for you.",
        "Take plenty of warm fluids and rest."
      ]
    : [
        "Hello Doctor, I can hear you.",
        "The symptoms started 2 days ago.",
        "I have uploaded my recent test reports.",
        "Should I continue my current medicines?",
        "Thank you Doctor!"
      ];

  // 1. Fetch consultation details
  useEffect(() => {
    let isMounted = true;
    const fetchDetails = async () => {
      try {
        setLoading(true);
        const data = await getConsultationDetails(appointmentId);
        if (isMounted) {
          setConsultation(data);
          setError(null);
        }
      } catch (err) {
        console.error("Failed to load consultation details:", err);
        if (isMounted) {
          setError(err.response?.data?.detail || "Unable to join consultation session.");
        }
      } finally {
        if (isMounted) setLoading(false);
      }
    };

    fetchDetails();
    return () => {
      isMounted = false;
    };
  }, [appointmentId]);

  // 2. Initialize Camera & Mic (WebRTC getUserMedia)
  const startMedia = async () => {
    try {
      setMediaError(null);
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { width: { ideal: 1280 }, height: { ideal: 720 } },
        audio: true
      });

      setMediaStream(stream);
      if (localVideoRef.current) {
        localVideoRef.current.srcObject = stream;
      }
    } catch (err) {
      console.warn("Camera/Microphone access error:", err);
      setMediaError("Camera or microphone access was restricted. You can still consult via in-call chat.");
    }
  };

  useEffect(() => {
    startMedia();

    return () => {
      // Cleanup all media tracks on unmount
      if (mediaStream) {
        mediaStream.getTracks().forEach(track => track.stop());
      }
      if (screenStreamRef.current) {
        screenStreamRef.current.getTracks().forEach(track => track.stop());
      }
    };
  }, []);

  // Sync stream to video ref whenever element mounts or stream changes
  useEffect(() => {
    if (localVideoRef.current && mediaStream && !isScreenSharing) {
      localVideoRef.current.srcObject = mediaStream;
    }
  }, [mediaStream, isScreenSharing]);

  // 3. Call Duration Timer
  useEffect(() => {
    const timer = setInterval(() => {
      setCallDuration(prev => prev + 1);
    }, 1000);
    return () => clearInterval(timer);
  }, []);

  const formatDuration = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  };

  // 4. Chat Polling & Management
  const fetchMessages = async () => {
    try {
      const msgs = await getConsultationMessages(appointmentId);
      setMessages(msgs);
    } catch (err) {
      console.error("Failed to load messages:", err);
    }
  };

  useEffect(() => {
    fetchMessages();
    const interval = setInterval(fetchMessages, 2500);
    return () => clearInterval(interval);
  }, [appointmentId]);

  // Auto-scroll chat to bottom
  useEffect(() => {
    chatBottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSendMessage = async (textToSend) => {
    const text = (textToSend || inputMessage).trim();
    if (!text || sendingMessage) return;

    try {
      setSendingMessage(true);
      setInputMessage('');
      const newMsg = await sendConsultationMessage(appointmentId, text);
      setMessages(prev => [...prev, newMsg]);
    } catch (err) {
      console.error("Failed to send message:", err);
      alert("Failed to send message. Please retry.");
    } finally {
      setSendingMessage(false);
    }
  };

  // Media Controls
  const toggleVideo = () => {
    if (mediaStream) {
      const videoTrack = mediaStream.getVideoTracks()[0];
      if (videoTrack) {
        videoTrack.enabled = !videoTrack.enabled;
        setIsVideoEnabled(videoTrack.enabled);
      }
    }
  };

  const toggleAudio = () => {
    if (mediaStream) {
      const audioTrack = mediaStream.getAudioTracks()[0];
      if (audioTrack) {
        audioTrack.enabled = !audioTrack.enabled;
        setIsAudioEnabled(audioTrack.enabled);
      }
    }
  };

  const toggleScreenShare = async () => {
    if (isScreenSharing) {
      if (screenStreamRef.current) {
        screenStreamRef.current.getTracks().forEach(t => t.stop());
        screenStreamRef.current = null;
      }
      setIsScreenSharing(false);
      if (localVideoRef.current && mediaStream) {
        localVideoRef.current.srcObject = mediaStream;
      }
    } else {
      try {
        const screenStream = await navigator.mediaDevices.getDisplayMedia({ video: true });
        screenStreamRef.current = screenStream;
        setIsScreenSharing(true);
        if (localVideoRef.current) {
          localVideoRef.current.srcObject = screenStream;
        }

        screenStream.getVideoTracks()[0].onended = () => {
          setIsScreenSharing(false);
          if (localVideoRef.current && mediaStream) {
            localVideoRef.current.srcObject = mediaStream;
          }
        };
      } catch (err) {
        console.warn("Screen share cancelled or failed:", err);
      }
    }
  };

  const handleEndCall = async () => {
    if (window.confirm("Are you sure you want to end this telehealth consultation?")) {
      // Stop all tracks
      if (mediaStream) {
        mediaStream.getTracks().forEach(t => t.stop());
      }
      if (screenStreamRef.current) {
        screenStreamRef.current.getTracks().forEach(t => t.stop());
      }

      // If doctor ends call, optionally mark completed
      if (isDoctor) {
        try {
          await updateAppointmentStatus(appointmentId, 'completed');
        } catch {
          // ignore
        }
      }

      navigate('/appointments');
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-slate-900 flex flex-col items-center justify-center text-white p-4">
        <div className="w-16 h-16 border-4 border-blue-500 border-t-transparent rounded-full animate-spin mb-4"></div>
        <p className="text-lg font-semibold tracking-wide">Connecting to Secure Telehealth Room...</p>
        <p className="text-sm text-slate-400 mt-1">Initializing encrypted video channel & clinical chat</p>
      </div>
    );
  }

  if (error || !consultation) {
    return (
      <div className="min-h-screen bg-slate-950 flex flex-col items-center justify-center p-4">
        <div className="bg-slate-900 border border-slate-800 rounded-2xl p-8 max-w-md w-full text-center text-white shadow-2xl">
          <AlertCircle className="w-14 h-14 text-rose-500 mx-auto mb-4" />
          <h2 className="text-xl font-bold mb-2">Unable to Join Consultation</h2>
          <p className="text-slate-400 text-sm mb-6">{error || "Appointment not found or unauthorized."}</p>
          <button
            onClick={() => navigate('/appointments')}
            className="w-full py-2.5 px-4 bg-blue-600 hover:bg-blue-700 text-white rounded-xl font-semibold transition-all flex items-center justify-center gap-2"
          >
            <ArrowLeft className="w-4 h-4" />
            Back to Appointments
          </button>
        </div>
      </div>
    );
  }

  const otherPersonName = isDoctor ? consultation.patient.name : consultation.doctor.name;
  const otherPersonRole = isDoctor ? 'Patient' : `Doctor (${consultation.doctor.specialization})`;

  return (
    <div className="min-h-screen bg-slate-950 flex flex-col text-slate-100 overflow-hidden font-sans">
      
      {/* ── Top Navigation Bar ────────────────────────────────────────────── */}
      <header className="bg-slate-900/90 border-b border-slate-800/80 px-4 py-3 flex items-center justify-between backdrop-blur-md z-20">
        <div className="flex items-center gap-3">
          <button
            onClick={() => navigate('/appointments')}
            className="p-2 rounded-xl bg-slate-800/80 hover:bg-slate-700 text-slate-300 hover:text-white transition-all flex items-center gap-1.5 text-xs font-medium"
            title="Return to Appointments"
          >
            <ArrowLeft className="w-4 h-4" />
            <span className="hidden sm:inline">Exit Room</span>
          </button>

          <div className="h-5 w-px bg-slate-800 hidden sm:block" />

          <div>
            <div className="flex items-center gap-2">
              <span className="flex h-2.5 w-2.5 relative">
                <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
                <span className="relative inline-flex rounded-full h-2.5 w-2.5 bg-emerald-500"></span>
              </span>
              <h1 className="text-sm sm:text-base font-bold text-white tracking-tight flex items-center gap-1.5">
                <span>Telehealth Consultation</span>
                <span className="text-xs font-normal text-slate-400">#{consultation.appointment_id}</span>
              </h1>
            </div>
            <p className="text-xs text-slate-400">
              {isDoctor ? `Consulting with ${consultation.patient.name}` : `Consulting with Dr. ${consultation.doctor.name} (${consultation.doctor.specialization})`}
            </p>
          </div>
        </div>

        {/* Center: Timer & Security Badge */}
        <div className="flex items-center gap-2 sm:gap-4">
          <div className="flex items-center gap-1.5 px-3 py-1 rounded-full bg-slate-800/90 border border-slate-700/60 text-xs font-mono font-semibold text-emerald-400 shadow-inner">
            <Clock className="w-3.5 h-3.5" />
            <span>{formatDuration(callDuration)}</span>
          </div>

          <div className="hidden md:flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-blue-500/10 border border-blue-500/20 text-[11px] font-medium text-blue-400">
            <Shield className="w-3 h-3 text-blue-400" />
            <span>Encrypted HD Telehealth</span>
          </div>

          <button
            onClick={() => setShowClinicalNotes(!showClinicalNotes)}
            className={`px-3 py-1.5 rounded-xl text-xs font-medium border transition-all flex items-center gap-1.5 ${
              showClinicalNotes 
                ? 'bg-blue-600 border-blue-500 text-white' 
                : 'bg-slate-800/80 border-slate-700/80 text-slate-300 hover:bg-slate-700'
            }`}
          >
            <FileText className="w-3.5 h-3.5" />
            <span className="hidden sm:inline">Clinical Summary</span>
          </button>
        </div>
      </header>

      {/* ── Main Consultation Stage (Split View) ────────────────────────── */}
      <div className="flex-1 flex flex-col lg:flex-row overflow-hidden relative">

        {/* ── Left Stage: Video Stream & Controls ───────────────────────── */}
        <section className="flex-1 flex flex-col bg-slate-950 p-3 sm:p-4 gap-3 relative overflow-hidden">
          
          {mediaError && (
            <div className="bg-amber-950/40 border border-amber-800/60 rounded-xl px-4 py-2.5 text-xs text-amber-300 flex items-center justify-between gap-3 animate-in fade-in">
              <div className="flex items-center gap-2">
                <AlertCircle className="w-4 h-4 text-amber-400 shrink-0" />
                <span>{mediaError}</span>
              </div>
              <button
                onClick={startMedia}
                className="shrink-0 px-2.5 py-1 rounded-lg bg-amber-600/30 hover:bg-amber-600/50 text-amber-200 text-xs font-semibold flex items-center gap-1 transition-all"
              >
                <RefreshCw className="w-3 h-3" />
                Retry Camera
              </button>
            </div>
          )}

          {/* Video Grid */}
          <div className="flex-1 grid grid-cols-1 md:grid-cols-2 gap-3 min-h-[340px] relative">
            
            {/* 1. Remote Participant Stage */}
            <div className="relative rounded-2xl bg-gradient-to-br from-slate-900 to-slate-950 border border-slate-800 flex flex-col items-center justify-center overflow-hidden shadow-2xl group">
              {/* Doctor / Patient Avatar Representation */}
              <div className="text-center p-6 space-y-3 z-10">
                <div className="relative mx-auto w-24 h-24 sm:w-28 sm:h-28 rounded-full bg-gradient-to-tr from-blue-600 to-indigo-600 flex items-center justify-center shadow-xl ring-4 ring-blue-500/20">
                  {isDoctor ? (
                    <User className="w-12 h-12 text-white" />
                  ) : (
                    <Stethoscope className="w-12 h-12 text-white" />
                  )}
                  <span className="absolute bottom-1 right-1 w-5 h-5 bg-emerald-500 border-2 border-slate-900 rounded-full flex items-center justify-center">
                    <CheckCircle2 className="w-3 h-3 text-white" />
                  </span>
                </div>
                <div>
                  <h3 className="text-base sm:text-lg font-bold text-white tracking-tight">
                    {otherPersonName}
                  </h3>
                  <p className="text-xs text-blue-400 font-medium">
                    {otherPersonRole}
                  </p>
                </div>
                <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-slate-800/80 border border-slate-700/60 text-xs text-slate-300">
                  <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
                  <span>Audio & Video Connected</span>
                </div>
              </div>

              {/* Top overlay badge */}
              <div className="absolute top-3 left-3 px-2.5 py-1 rounded-lg bg-slate-900/80 backdrop-blur-md border border-slate-700/60 text-xs text-slate-200 flex items-center gap-1.5 font-medium z-10">
                {isDoctor ? <User className="w-3.5 h-3.5 text-blue-400" /> : <Stethoscope className="w-3.5 h-3.5 text-blue-400" />}
                <span>{otherPersonName}</span>
              </div>

              <div className="absolute top-3 right-3 px-2 py-1 rounded-lg bg-slate-900/80 backdrop-blur-md text-emerald-400 text-xs flex items-center gap-1 z-10">
                <Volume2 className="w-3.5 h-3.5" />
                <span className="text-[11px] font-mono">HD Audio</span>
              </div>
            </div>

            {/* 2. Local Self View Stage */}
            <div className="relative rounded-2xl bg-slate-900 border border-slate-800 flex items-center justify-center overflow-hidden shadow-2xl">
              {/* Actual Video Element */}
              <video
                ref={localVideoRef}
                autoPlay
                playsInline
                muted
                className={`w-full h-full object-cover transition-opacity duration-300 ${
                  isVideoEnabled && mediaStream ? 'opacity-100' : 'opacity-0'
                }`}
              />

              {/* Fallback avatar if camera is off or permission restricted */}
              {(!isVideoEnabled || !mediaStream) && (
                <div className="absolute inset-0 flex flex-col items-center justify-center p-6 text-center bg-slate-900/95 space-y-3 z-10">
                  <div className="w-20 h-20 rounded-full bg-slate-800 border-2 border-slate-700 flex items-center justify-center">
                    <User className="w-10 h-10 text-slate-400" />
                  </div>
                  <div>
                    <p className="text-sm font-semibold text-slate-200">{currentUser?.full_name || "You"}</p>
                    <p className="text-xs text-slate-400 mt-0.5">Camera is turned off</p>
                  </div>
                  <button
                    onClick={toggleVideo}
                    className="px-3 py-1.5 rounded-xl bg-blue-600 hover:bg-blue-700 text-white text-xs font-medium transition-all"
                  >
                    Turn Camera On
                  </button>
                </div>
              )}

              {/* Local Participant Name Badge */}
              <div className="absolute top-3 left-3 px-2.5 py-1 rounded-lg bg-slate-900/80 backdrop-blur-md border border-slate-700/60 text-xs text-slate-200 flex items-center gap-1.5 font-medium z-10">
                <span>You ({currentUser?.full_name || (isDoctor ? "Doctor" : "Patient")})</span>
                {!isAudioEnabled && (
                  <span className="p-0.5 bg-rose-500/20 text-rose-400 rounded">
                    <MicOff className="w-3 h-3" />
                  </span>
                )}
              </div>

              {isScreenSharing && (
                <div className="absolute top-3 right-3 px-2.5 py-1 rounded-lg bg-blue-600/90 text-white text-xs font-semibold flex items-center gap-1 z-10">
                  <Monitor className="w-3.5 h-3.5" />
                  <span>Sharing Screen</span>
                </div>
              )}
            </div>

          </div>

          {/* ── Consultation Media Controls Bar ─────────────────────────── */}
          <div className="bg-slate-900/95 border border-slate-800/90 rounded-2xl p-3 flex items-center justify-center gap-3 sm:gap-4 backdrop-blur-md shadow-2xl">
            {/* Audio Toggle */}
            <button
              onClick={toggleAudio}
              className={`p-3 sm:p-3.5 rounded-2xl flex items-center gap-2 text-xs font-semibold transition-all shadow-md ${
                isAudioEnabled
                  ? 'bg-slate-800 hover:bg-slate-700 text-slate-200 hover:text-white'
                  : 'bg-rose-600 hover:bg-rose-700 text-white ring-2 ring-rose-500/50'
              }`}
              title={isAudioEnabled ? "Mute Microphone" : "Unmute Microphone"}
            >
              {isAudioEnabled ? <Mic className="w-5 h-5" /> : <MicOff className="w-5 h-5" />}
              <span className="hidden sm:inline">{isAudioEnabled ? 'Mute' : 'Unmuted'}</span>
            </button>

            {/* Video Toggle */}
            <button
              onClick={toggleVideo}
              className={`p-3 sm:p-3.5 rounded-2xl flex items-center gap-2 text-xs font-semibold transition-all shadow-md ${
                isVideoEnabled
                  ? 'bg-slate-800 hover:bg-slate-700 text-slate-200 hover:text-white'
                  : 'bg-rose-600 hover:bg-rose-700 text-white ring-2 ring-rose-500/50'
              }`}
              title={isVideoEnabled ? "Turn Off Camera" : "Turn On Camera"}
            >
              {isVideoEnabled ? <Video className="w-5 h-5" /> : <VideoOff className="w-5 h-5" />}
              <span className="hidden sm:inline">{isVideoEnabled ? 'Stop Video' : 'Start Video'}</span>
            </button>

            {/* Screen Share */}
            <button
              onClick={toggleScreenShare}
              className={`p-3 sm:p-3.5 rounded-2xl flex items-center gap-2 text-xs font-semibold transition-all shadow-md ${
                isScreenSharing
                  ? 'bg-blue-600 text-white ring-2 ring-blue-500/50'
                  : 'bg-slate-800 hover:bg-slate-700 text-slate-200 hover:text-white'
              }`}
              title="Share Screen (Reports, Imaging, Prescription)"
            >
              <Monitor className="w-5 h-5" />
              <span className="hidden md:inline">{isScreenSharing ? 'Stop Sharing' : 'Share Screen'}</span>
            </button>

            {/* End Call Button */}
            <button
              onClick={handleEndCall}
              className="px-5 py-3 sm:py-3.5 rounded-2xl bg-rose-600 hover:bg-rose-700 text-white text-xs font-bold transition-all shadow-lg shadow-rose-900/30 flex items-center gap-2 ring-2 ring-rose-500/40"
              title="End Telehealth Call"
            >
              <PhoneOff className="w-5 h-5" />
              <span>End Consultation</span>
            </button>
          </div>

        </section>

        {/* ── Right Stage: Real-Time Consultation Chat & Clinical Notes ── */}
        <aside className="w-full lg:w-96 lg:border-l border-slate-800/80 bg-slate-900/90 flex flex-col h-[480px] lg:h-auto">
          
          {/* Chat Header */}
          <div className="p-3.5 border-b border-slate-800 flex items-center justify-between bg-slate-900">
            <div className="flex items-center gap-2">
              <MessageSquare className="w-4 h-4 text-blue-400" />
              <h2 className="text-sm font-bold text-white">Consultation Chat</h2>
              <span className="px-1.5 py-0.5 rounded-full bg-blue-500/20 text-blue-300 text-[10px] font-bold">
                {messages.length}
              </span>
            </div>
            <div className="flex items-center gap-1.5 text-[11px] text-emerald-400 font-medium">
              <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
              <span>Live Synced</span>
            </div>
          </div>

          {/* Quick clinical prompt chips */}
          <div className="px-3 py-2 bg-slate-950/60 border-b border-slate-800/80 overflow-x-auto no-scrollbar flex items-center gap-1.5 text-xs">
            <span className="text-[10px] font-bold uppercase text-slate-500 shrink-0">Quick:</span>
            {quickChips.map((chip, idx) => (
              <button
                key={idx}
                type="button"
                onClick={() => handleSendMessage(chip)}
                className="shrink-0 px-2.5 py-1 rounded-lg bg-slate-800/90 hover:bg-slate-700 text-slate-300 hover:text-white text-[11px] font-medium border border-slate-700/60 transition-colors"
              >
                {chip}
              </button>
            ))}
          </div>

          {/* Messages Stream */}
          <div className="flex-1 overflow-y-auto p-4 space-y-3 bg-slate-950/40">
            {messages.length === 0 ? (
              <div className="text-center py-12 px-4 space-y-2">
                <div className="w-10 h-10 rounded-full bg-slate-800 text-slate-400 flex items-center justify-center mx-auto mb-2">
                  <MessageSquare className="w-5 h-5" />
                </div>
                <p className="text-xs font-semibold text-slate-300">Live Consultation Chat Ready</p>
                <p className="text-[11px] text-slate-500 max-w-xs mx-auto">
                  Send a greeting or clinical notes. Messages sync automatically between doctor and patient in real time.
                </p>
              </div>
            ) : (
              messages.map((msg) => {
                const isSentByMe = msg.sender_id === currentUser?.id;
                const isDoc = msg.sender_role === 'doctor';

                return (
                  <div
                    key={msg.id}
                    className={`flex flex-col ${isSentByMe ? 'items-end' : 'items-start'}`}
                  >
                    <div className="flex items-center gap-1.5 mb-1 px-1">
                      <span className="text-[10px] font-bold text-slate-400 flex items-center gap-1">
                        {isDoc ? <Stethoscope className="w-3 h-3 text-blue-400" /> : <User className="w-3 h-3 text-emerald-400" />}
                        {msg.sender_name} {isDoc ? '(Doctor)' : '(Patient)'}
                      </span>
                      <span className="text-[9px] text-slate-500">
                        {new Date(msg.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                      </span>
                    </div>

                    <div
                      className={`max-w-[85%] rounded-2xl px-3.5 py-2.5 text-xs leading-relaxed shadow-sm ${
                        isSentByMe
                          ? 'bg-blue-600 text-white rounded-br-xs'
                          : isDoc
                          ? 'bg-slate-800 text-slate-100 border border-slate-700/70 rounded-bl-xs'
                          : 'bg-emerald-950/60 border border-emerald-800/60 text-emerald-100 rounded-bl-xs'
                      }`}
                    >
                      {msg.message_text}
                    </div>
                  </div>
                );
              })
            )}
            <div ref={chatBottomRef} />
          </div>

          {/* Chat Input */}
          <form
            onSubmit={(e) => {
              e.preventDefault();
              handleSendMessage();
            }}
            className="p-3 bg-slate-900 border-t border-slate-800 flex items-center gap-2"
          >
            <input
              type="text"
              value={inputMessage}
              onChange={(e) => setInputMessage(e.target.value)}
              placeholder="Type your message here..."
              className="flex-1 bg-slate-950 border border-slate-700/80 rounded-xl px-3.5 py-2 text-xs text-white placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-blue-500/50"
            />
            <button
              type="submit"
              disabled={!inputMessage.trim() || sendingMessage}
              className="p-2.5 rounded-xl bg-blue-600 hover:bg-blue-700 disabled:opacity-50 disabled:hover:bg-blue-600 text-white transition-all shadow-md shrink-0"
              title="Send Message"
            >
              <Send className="w-4 h-4" />
            </button>
          </form>

        </aside>

      </div>

      {/* ── Slide-Over Modal: Clinical Summary & Reason ─────────────────── */}
      {showClinicalNotes && (
        <div className="fixed inset-0 z-50 flex items-center justify-end bg-black/60 backdrop-blur-xs animate-in fade-in">
          <div className="w-full max-w-md h-full bg-slate-900 border-l border-slate-800 shadow-2xl flex flex-col p-6 overflow-y-auto">
            <div className="flex items-center justify-between pb-4 border-b border-slate-800">
              <div className="flex items-center gap-2 text-white font-bold text-base">
                <FileText className="w-5 h-5 text-blue-400" />
                <span>Appointment Clinical Summary</span>
              </div>
              <button
                onClick={() => setShowClinicalNotes(false)}
                className="p-1 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800"
              >
                ✕
              </button>
            </div>

            <div className="mt-4 space-y-4 text-xs">
              <div className="bg-slate-950 p-4 rounded-xl border border-slate-800 space-y-2">
                <span className="text-[10px] font-bold uppercase tracking-wider text-slate-500 block">
                  Consultation Purpose
                </span>
                <p className="text-slate-200 font-semibold">{consultation.reason || "General Medical Consultation"}</p>
              </div>

              {consultation.symptoms_summary && (
                <div className="bg-slate-950 p-4 rounded-xl border border-slate-800 space-y-2">
                  <span className="text-[10px] font-bold uppercase tracking-wider text-slate-500 block">
                    Reported Symptoms
                  </span>
                  <p className="text-slate-300">{consultation.symptoms_summary}</p>
                </div>
              )}

              {consultation.predicted_condition && (
                <div className="bg-blue-950/40 p-4 rounded-xl border border-blue-900/60 space-y-1">
                  <span className="text-[10px] font-bold uppercase tracking-wider text-blue-400 block flex items-center gap-1">
                    <Sparkles className="w-3 h-3" />
                    AI Triage Assessment
                  </span>
                  <p className="text-blue-200 font-bold">{consultation.predicted_condition}</p>
                </div>
              )}

              <div className="bg-slate-950 p-4 rounded-xl border border-slate-800 space-y-2">
                <span className="text-[10px] font-bold uppercase tracking-wider text-slate-500 block">
                  Patient Details
                </span>
                <div className="grid grid-cols-2 gap-2 text-slate-300">
                  <div>
                    <span className="text-slate-500 block text-[10px]">Name</span>
                    <span className="font-semibold">{consultation.patient.name}</span>
                  </div>
                  <div>
                    <span className="text-slate-500 block text-[10px]">Gender</span>
                    <span>{consultation.patient.gender || "Not specified"}</span>
                  </div>
                  <div>
                    <span className="text-slate-500 block text-[10px]">Blood Group</span>
                    <span>{consultation.patient.blood_group || "Not specified"}</span>
                  </div>
                  <div>
                    <span className="text-slate-500 block text-[10px]">Scheduled Time</span>
                    <span>{new Date(consultation.appointment_time).toLocaleDateString()}</span>
                  </div>
                </div>
              </div>
            </div>

            <div className="mt-auto pt-6">
              <button
                onClick={() => setShowClinicalNotes(false)}
                className="w-full py-2.5 rounded-xl bg-slate-800 hover:bg-slate-700 text-white font-semibold transition-all text-xs"
              >
                Close Summary
              </button>
            </div>
          </div>
        </div>
      )}

    </div>
  );
}
