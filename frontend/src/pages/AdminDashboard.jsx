import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import {
  Users, Stethoscope, Calendar, Activity,
  Ban, CheckCircle, Search, LogOut, Loader2, RefreshCw
} from 'lucide-react';
import {
  getAdminStats, getAdminPatients, getAdminDoctors,
  getAdminAppointments, toggleUserActive, logout, getStoredUser
} from '../services/api';

export default function AdminDashboard() {
  const { t } = useTranslation();
  const navigate = useNavigate();

  useEffect(() => {
    const user = getStoredUser();
    if (!user || user.role !== 'admin') {
      navigate('/');
    }
  }, [navigate]);

  const [activeTab, setActiveTab] = useState('overview');
  const [stats, setStats] = useState(null);
  const [patients, setPatients] = useState([]);
  const [doctors, setDoctors] = useState([]);
  const [appointments, setAppointments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [actionLoading, setActionLoading] = useState(null);

  const loadData = async () => {
    setLoading(true);
    try {
      const [s, p, d, a] = await Promise.all([
        getAdminStats(),
        getAdminPatients(),
        getAdminDoctors(),
        getAdminAppointments()
      ]);
      setStats(s);
      setPatients(p);
      setDoctors(d);
      setAppointments(a);
    } catch (err) {
      console.error("Admin load error:", err);
      if (err?.response?.status === 401 || err?.response?.status === 403) {
        navigate('/login');
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleToggleUser = async (userId) => {
    setActionLoading(userId);
    try {
      await toggleUserActive(userId);
      await loadData();
    } catch (err) {
      console.error("Toggle error:", err);
      alert("Failed to toggle user status.");
    } finally {
      setActionLoading(null);
    }
  };

  const handleLogout = async () => {
    try {
      await logout();
      navigate('/');
    } catch (err) {
      navigate('/');
    }
  };

  if (loading && !stats) {
    return (
      <div className="min-h-[80vh] flex items-center justify-center">
        <Loader2 className="w-8 h-8 animate-spin text-violet-600" />
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      {/* Header */}
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center mb-8 gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 flex items-center gap-2">
            <div className="w-10 h-10 rounded-xl bg-violet-600 flex items-center justify-center text-white shadow-lg shadow-violet-500/30">
              <ShieldCheckIcon className="w-6 h-6" />
            </div>
            Admin Portal
          </h1>
          <p className="text-slate-500 mt-1">Platform management and demonstration control</p>
        </div>
        <div className="flex items-center gap-3">
          <button onClick={loadData} className="p-2 text-slate-500 hover:text-violet-600 hover:bg-violet-50 rounded-xl transition-colors">
            <RefreshCw className="w-5 h-5" />
          </button>
          <button onClick={handleLogout} className="flex items-center gap-2 px-4 py-2 bg-white border border-slate-200 text-slate-600 rounded-xl hover:bg-slate-50 transition-colors font-medium text-sm">
            <LogOut className="w-4 h-4" />
            Sign Out
          </button>
        </div>
      </div>

      {/* Tabs */}
      <div className="flex overflow-x-auto hide-scrollbar border-b border-slate-200 mb-6 pb-[1px]">
        {[
          { id: 'overview', label: 'Overview', icon: Activity },
          { id: 'patients', label: 'Patients', icon: Users },
          { id: 'doctors', label: 'Doctors', icon: Stethoscope },
          { id: 'appointments', label: 'Appointments', icon: Calendar },
        ].map(tab => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className={`flex items-center gap-2 px-6 py-3 font-semibold text-sm transition-colors border-b-2 whitespace-nowrap ${
              activeTab === tab.id 
                ? 'border-violet-600 text-violet-600' 
                : 'border-transparent text-slate-500 hover:text-slate-700 hover:bg-slate-50/50 rounded-t-xl'
            }`}
          >
            <tab.icon className="w-4 h-4" />
            {tab.label}
          </button>
        ))}
      </div>

      {/* Content */}
      <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-6 overflow-hidden">
        {activeTab === 'overview' && (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <StatCard title="Total Patients" value={stats?.total_patients} icon={Users} color="blue" />
            <StatCard title="Total Doctors" value={stats?.total_doctors} icon={Stethoscope} color="emerald" />
            <StatCard title="Total Appointments" value={stats?.total_appointments} icon={Calendar} color="amber" />
            <StatCard title="Active Users" value={stats?.active_users} icon={Activity} color="violet" />
          </div>
        )}

        {activeTab === 'patients' && (
          <UserTable 
            users={patients} 
            onToggle={handleToggleUser} 
            actionLoading={actionLoading} 
            type="patient"
          />
        )}

        {activeTab === 'doctors' && (
          <UserTable 
            users={doctors} 
            onToggle={handleToggleUser} 
            actionLoading={actionLoading} 
            type="doctor"
          />
        )}

        {activeTab === 'appointments' && (
          <AppointmentTable appointments={appointments} />
        )}
      </div>
    </div>
  );
}

function ShieldCheckIcon(props) {
  return (
    <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" {...props}>
      <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10"/>
      <path d="m9 12 2 2 4-4"/>
    </svg>
  );
}

function StatCard({ title, value, icon: Icon, color }) {
  const colors = {
    blue: 'bg-blue-50 text-blue-600',
    emerald: 'bg-emerald-50 text-emerald-600',
    amber: 'bg-amber-50 text-amber-600',
    violet: 'bg-violet-50 text-violet-600',
  };
  return (
    <div className="p-5 rounded-2xl bg-slate-50 border border-slate-100 flex items-center gap-4">
      <div className={`w-12 h-12 rounded-xl flex items-center justify-center ${colors[color]}`}>
        <Icon className="w-6 h-6" />
      </div>
      <div>
        <p className="text-sm font-medium text-slate-500">{title}</p>
        <p className="text-2xl font-bold text-slate-900">{value ?? '-'}</p>
      </div>
    </div>
  );
}

function UserTable({ users, onToggle, actionLoading, type }) {
  return (
    <div className="overflow-x-auto">
      <table className="w-full text-left text-sm">
        <thead className="border-b border-slate-200 text-slate-500 font-semibold bg-slate-50">
          <tr>
            <th className="px-4 py-3 rounded-tl-xl">ID</th>
            <th className="px-4 py-3">Name</th>
            <th className="px-4 py-3">Email</th>
            <th className="px-4 py-3">Language</th>
            <th className="px-4 py-3">Status</th>
            <th className="px-4 py-3 rounded-tr-xl text-right">Actions</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-slate-100">
          {users.map(u => (
            <tr key={u.id} className="hover:bg-slate-50/50 transition-colors">
              <td className="px-4 py-3 text-slate-500 font-medium">#{u.id}</td>
              <td className="px-4 py-3 font-semibold text-slate-900">{u.full_name}</td>
              <td className="px-4 py-3 text-slate-500">{u.email}</td>
              <td className="px-4 py-3">
                <span className="uppercase text-xs font-bold text-slate-400 bg-slate-100 px-2 py-1 rounded-md">{u.preferred_language}</span>
              </td>
              <td className="px-4 py-3">
                {u.is_active ? (
                  <span className="inline-flex items-center gap-1 text-emerald-600 bg-emerald-50 px-2.5 py-1 rounded-full text-xs font-medium border border-emerald-100">
                    <CheckCircle className="w-3 h-3" /> Active
                  </span>
                ) : (
                  <span className="inline-flex items-center gap-1 text-red-600 bg-red-50 px-2.5 py-1 rounded-full text-xs font-medium border border-red-100">
                    <Ban className="w-3 h-3" /> Suspended
                  </span>
                )}
              </td>
              <td className="px-4 py-3 text-right">
                <button
                  onClick={() => onToggle(u.id)}
                  disabled={actionLoading === u.id}
                  className={`px-3 py-1.5 rounded-lg text-xs font-semibold border transition-colors ${
                    u.is_active 
                      ? 'border-red-200 text-red-600 hover:bg-red-50 disabled:opacity-50' 
                      : 'border-emerald-200 text-emerald-600 hover:bg-emerald-50 disabled:opacity-50'
                  }`}
                >
                  {actionLoading === u.id ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : (u.is_active ? 'Suspend' : 'Activate')}
                </button>
              </td>
            </tr>
          ))}
          {users.length === 0 && (
            <tr>
              <td colSpan={6} className="px-4 py-8 text-center text-slate-500">
                No {type}s found.
              </td>
            </tr>
          )}
        </tbody>
      </table>
    </div>
  );
}

function AppointmentTable({ appointments }) {
  const getStatusColor = (status) => {
    switch (status.toLowerCase()) {
      case 'completed': return 'text-emerald-600 bg-emerald-50 border-emerald-100';
      case 'cancelled': return 'text-red-600 bg-red-50 border-red-100';
      case 'scheduled': return 'text-blue-600 bg-blue-50 border-blue-100';
      default: return 'text-slate-600 bg-slate-50 border-slate-200';
    }
  };

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-left text-sm">
        <thead className="border-b border-slate-200 text-slate-500 font-semibold bg-slate-50">
          <tr>
            <th className="px-4 py-3 rounded-tl-xl">ID</th>
            <th className="px-4 py-3">Date & Time</th>
            <th className="px-4 py-3">Patient</th>
            <th className="px-4 py-3">Doctor</th>
            <th className="px-4 py-3">Reason</th>
            <th className="px-4 py-3 rounded-tr-xl">Status</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-slate-100">
          {appointments.map(a => (
            <tr key={a.id} className="hover:bg-slate-50/50 transition-colors">
              <td className="px-4 py-3 text-slate-500 font-medium">#{a.id}</td>
              <td className="px-4 py-3 font-semibold text-slate-700">
                {new Date(a.appointment_time).toLocaleString()}
              </td>
              <td className="px-4 py-3 text-slate-700">{a.patient_name}</td>
              <td className="px-4 py-3 text-slate-700">Dr. {a.doctor_name}</td>
              <td className="px-4 py-3 text-slate-500 max-w-[200px] truncate" title={a.reason}>{a.reason || '-'}</td>
              <td className="px-4 py-3">
                <span className={`inline-flex px-2.5 py-1 rounded-full text-xs font-semibold border ${getStatusColor(a.status)} capitalize`}>
                  {a.status}
                </span>
              </td>
            </tr>
          ))}
          {appointments.length === 0 && (
            <tr>
              <td colSpan={6} className="px-4 py-8 text-center text-slate-500">
                No appointments found.
              </td>
            </tr>
          )}
        </tbody>
      </table>
    </div>
  );
}
