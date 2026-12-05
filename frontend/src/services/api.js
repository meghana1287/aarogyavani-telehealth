/**
 * AarogyaVani API Service
 *
 * Axios instance pre-configured for the FastAPI backend.
 * - baseURL '/api' is proxied by Vite to http://localhost:8000 in dev
 * - Attaches JWT access-token from localStorage on every request
 * - On 401 responses, clears auth state and redirects to /login
 */

import axios from "axios";

// ── Storage Keys ─────────────────────────────────────────────────────────────
export const STORAGE_KEYS = {
  ACCESS_TOKEN: "aarogyavani_token",
  REFRESH_TOKEN: "aarogyavani_refresh_token",
  USER: "aarogyavani_user",
};

// ── Axios Instance ────────────────────────────────────────────────────────────
const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "/api",
  headers: { "Content-Type": "application/json" },
  timeout: 60000,
});

// ── Request Interceptor ───────────────────────────────────────────────────────
// Attach the access token to every outgoing request
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem(STORAGE_KEYS.ACCESS_TOKEN);
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// ── Response Interceptor ──────────────────────────────────────────────────────
// On 401, try to refresh the token once; on failure clear auth and redirect
let isRefreshing = false;
let pendingQueue = [];

const processQueue = (error, token = null) => {
  pendingQueue.forEach(({ resolve, reject }) => {
    if (error) reject(error);
    else resolve(token);
  });
  pendingQueue = [];
};

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;

    if (
      error.response?.status === 401 &&
      !originalRequest._retry &&
      !originalRequest.url?.includes("/auth/refresh") &&
      !originalRequest.url?.includes("/auth/login")
    ) {
      if (isRefreshing) {
        // Queue subsequent requests while a refresh is in-flight
        return new Promise((resolve, reject) => {
          pendingQueue.push({ resolve, reject });
        })
          .then((token) => {
            originalRequest.headers.Authorization = `Bearer ${token}`;
            return api(originalRequest);
          })
          .catch((err) => Promise.reject(err));
      }

      originalRequest._retry = true;
      isRefreshing = true;

      const refreshToken = localStorage.getItem(STORAGE_KEYS.REFRESH_TOKEN);
      if (!refreshToken) {
        clearAuthAndRedirect();
        return Promise.reject(error);
      }

      try {
        const { data } = await api.post("/auth/refresh", {
          refresh_token: refreshToken,
        });
        const newToken = data.access_token;
        localStorage.setItem(STORAGE_KEYS.ACCESS_TOKEN, newToken);
        processQueue(null, newToken);
        originalRequest.headers.Authorization = `Bearer ${newToken}`;
        return api(originalRequest);
      } catch (refreshError) {
        processQueue(refreshError, null);
        clearAuthAndRedirect();
        return Promise.reject(refreshError);
      } finally {
        isRefreshing = false;
      }
    }

    return Promise.reject(error);
  }
);

// ── Helpers ───────────────────────────────────────────────────────────────────
export function clearAuthAndRedirect() {
  localStorage.removeItem(STORAGE_KEYS.ACCESS_TOKEN);
  localStorage.removeItem(STORAGE_KEYS.REFRESH_TOKEN);
  localStorage.removeItem(STORAGE_KEYS.USER);
  // Only redirect if we are not already on the login page
  if (!window.location.pathname.includes("/login")) {
    window.location.href = "/login";
  }
}

export function storeAuthTokens(data) {
  localStorage.setItem(STORAGE_KEYS.ACCESS_TOKEN, data.access_token);
  if (data.refresh_token) {
    localStorage.setItem(STORAGE_KEYS.REFRESH_TOKEN, data.refresh_token);
  }
  if (data.user) {
    localStorage.setItem(STORAGE_KEYS.USER, JSON.stringify(data.user));
  }
}

export function getStoredUser() {
  try {
    const raw = localStorage.getItem(STORAGE_KEYS.USER);
    return raw ? JSON.parse(raw) : null;
  } catch {
    return null;
  }
}

export function isAuthenticated() {
  return !!localStorage.getItem(STORAGE_KEYS.ACCESS_TOKEN);
}

// ── Auth API Functions ────────────────────────────────────────────────────────

/**
 * Register a new patient.
 * @param {{ full_name: string, email: string, password: string, preferred_language?: string }} data
 */
export async function registerPatient(data) {
  const response = await api.post("/auth/register/patient", data);
  return response.data;
}

/**
 * Register a new doctor.
 * @param {{ full_name: string, email: string, password: string, specialization: string, license_number: string, qualification: string, years_of_experience?: number, preferred_language?: string }} data
 */
export async function registerDoctor(data) {
  const response = await api.post("/auth/register/doctor", data);
  return response.data;
}

/**
 * Login with email and password.
 * @param {{ email: string, password: string }} credentials
 * @returns {Promise<{ access_token: string, refresh_token: string, token_type: string, role: string, user_id: number }>}
 */
export async function login(credentials) {
  const response = await api.post("/auth/login", credentials);
  return response.data;
}

/**
 * Exchange a refresh token for a new access token.
 * @param {string} refreshToken
 */
export async function refreshAccessToken(refreshToken) {
  const response = await api.post("/auth/refresh", {
    refresh_token: refreshToken,
  });
  return response.data;
}

/**
 * Fetch the currently authenticated user's profile.
 */
export async function getMe() {
  const response = await api.get("/auth/me");
  return response.data;
}

/**
 * Logout: blacklists the current access token on the server, then clears local storage.
 */
export async function logout() {
  try {
    await api.post("/auth/logout");
  } catch (_err) {
    // Even if the server call fails, clear local auth
  } finally {
    clearAuthAndRedirect();
  }
}

// ── Dashboard API Functions ───────────────────────────────────────────────────
export async function getPatientDashboard() {
  const response = await api.get("/dashboard/patient");
  return response.data;
}

export async function getDoctorDashboard() {
  const response = await api.get("/dashboard/doctor");
  return response.data;
}

// ── Appointments API Functions ────────────────────────────────────────────────
export async function getAvailableDoctors(specialization = "") {
  const response = await api.get(`/appointments/doctors${specialization ? '?specialization=' + encodeURIComponent(specialization) : ''}`);
  return response.data;
}

export async function bookAppointment(data) {
  const response = await api.post("/appointments", data);
  return response.data;
}

export async function getAppointments() {
  const response = await api.get("/appointments");
  return response.data;
}

export async function updateAppointmentStatus(appointmentId, status) {
  const response = await api.patch(`/appointments/${appointmentId}/status`, { status });
  return response.data;
}

export async function getConsultationDetails(appointmentId) {
  const response = await api.get(`/appointments/${appointmentId}/consultation`);
  return response.data;
}

export async function getConsultationMessages(appointmentId) {
  const response = await api.get(`/appointments/${appointmentId}/messages`);
  return response.data;
}

export async function sendConsultationMessage(appointmentId, messageText) {
  const text = typeof messageText === 'object' && messageText !== null ? (messageText.message_text || messageText.message) : messageText;
  const response = await api.post(`/appointments/${appointmentId}/messages`, { message_text: text });
  return response.data;
}

// ── Reports API Functions ─────────────────────────────────────────────────────
export async function uploadReport(file) {
  const formData = new FormData();
  formData.append("file", file);
  const response = await api.post("/reports", formData, {
    headers: {
      "Content-Type": "multipart/form-data"
    }
  });
  return response.data;
}

export async function getReports() {
  const response = await api.get("/reports");
  return response.data;
}

export async function downloadReport(reportId, originalFilename) {
  const response = await api.get(`/reports/${reportId}/download`, {
    responseType: "blob"
  });
  const url = window.URL.createObjectURL(new Blob([response.data]));
  const link = document.createElement("a");
  link.href = url;
  link.setAttribute("download", originalFilename);
  document.body.appendChild(link);
  link.click();
  link.remove();
}

export async function shareReport(reportId, doctorId) {
  const response = await api.post(`/reports/${reportId}/share`, { doctor_id: doctorId });
  return response.data;
}

export async function revokeReportShare(reportId, doctorId) {
  const response = await api.delete(`/reports/${reportId}/share/${doctorId}`);
  return response.data;
}

// ── Speech API Functions ──────────────────────────────────────────────────────
export async function transcribeAudio(audioBlob, language) {
  const formData = new FormData();
  formData.append("file", audioBlob, "recording.webm");
  formData.append("language", language);
  
  const response = await api.post("/speech/transcribe", formData);
  return response.data;
}

export async function synthesizeSpeech(text, language) {
  const response = await api.post("/speech/synthesize", { text, language }, {
    responseType: "blob"
  });
  return window.URL.createObjectURL(new Blob([response.data]));
}

export async function analyzeSymptoms(text, language = "eng") {
  let reqText = text;
  let reqLang = language;
  if (typeof text === 'object' && text !== null) {
    reqText = text.text || "";
    reqLang = text.language || language || "eng";
  }
  const response = await api.post("/symptoms/analyze", { text: reqText, language: reqLang });
  return response.data;
}

export async function sendChatMessage(message, language) {
  const response = await api.post("/chat/", { message, language }, {
    timeout: 90000,  // 90s timeout for AI chat (Gemini calls can take longer)
  });
  return response.data;
}

// ── Admin API Functions ───────────────────────────────────────────────────────

export async function registerAdmin(data) {
  const response = await api.post("/auth/register/admin", data);
  return response.data;
}

export async function getAdminStats() {
  const response = await api.get("/admin/stats");
  return response.data;
}

export async function getAdminPatients() {
  const response = await api.get("/admin/patients");
  return response.data;
}

export async function getAdminDoctors() {
  const response = await api.get("/admin/doctors");
  return response.data;
}

export async function getAdminAppointments() {
  const response = await api.get("/admin/appointments");
  return response.data;
}

export async function toggleUserActive(userId) {
  const response = await api.patch(`/admin/users/${userId}/toggle-active`);
  return response.data;
}

export default api;

export async function getClinicalSummary(appointmentId) {
  const response = await api.get(`/appointments/${appointmentId}/clinical-summary`);
  return response.data;
}
