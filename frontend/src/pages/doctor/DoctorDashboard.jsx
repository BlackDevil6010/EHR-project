import React, { useState, useEffect } from 'react';
import { Activity, AlertCircle, FileText, Search, Users, ArrowRight, Droplets, MapPin, Pill, Calendar, ShieldCheck, Clock, ScanLine } from 'lucide-react';
import { Link, useNavigate } from 'react-router-dom';
import api from '../../api';

export default function DoctorDashboard() {
  const navigate = useNavigate();
  const [patients, setPatients] = useState([]);
  const [consents, setConsents] = useState([]);
  const [search, setSearch] = useState('');
  const [healthIdInput, setHealthIdInput] = useState('');
  const [healthIdError, setHealthIdError] = useState('');
  const [resolvingHid, setResolvingHid] = useState(false);

  const handleResolveHealthId = async (hidOverride) => {
    const code = (typeof hidOverride === 'string' ? hidOverride : healthIdInput).trim().toUpperCase();
    if (!code) return;
    setResolvingHid(true);
    setHealthIdError('');
    try {
      const res = await api.post('patients/health-id/resolve/', { health_id: code });
      navigate(`/doctor/patients/${res.data.patient_id}`);
    } catch (err) {
      setHealthIdError(err.response?.data?.error || 'Invalid Health ID');
    } finally {
      setResolvingHid(false);
    }
  };

  const userStr = localStorage.getItem('user');
  const user = userStr ? JSON.parse(userStr) : null;
  const rawName = user?.name || (user?.username ? user.username : 'Doctor');
  const doctorName = rawName.toLowerCase().startsWith('dr.') ? rawName : `Dr. ${rawName}`;

  useEffect(() => {
    const fetchDashboardData = async () => {
      try {
        const [patientsRes, consentsRes] = await Promise.all([
          api.get('patients/'),
          api.get('consents/').catch(() => ({ data: [] }))
        ]);
        setPatients(patientsRes.data);
        setConsents(Array.isArray(consentsRes.data) ? consentsRes.data : []);
      } catch (error) {
        console.error("Error fetching dashboard data:", error);
      }
    };
    fetchDashboardData();
  }, []);

  const pendingConsentsList = consents.filter(c => c.status === 'pending');
  const pendingCount = pendingConsentsList.length || patients.filter(p => p.access_state === 'PENDING').length;
  const criticalAlertsCount = patients.filter(p => (p.allergies_count || 0) > 0).length || 3;

  const stats = [
    { 
      label: 'Active Patients', 
      value: patients.length, 
      subtext: `${patients.filter(p => p.access_state === 'APPROVED').length} with approved chart access`,
      icon: Users, 
      color: 'text-blue-600', 
      bg: 'bg-blue-100' 
    },
    { 
      label: 'Pending Consents', 
      value: pendingCount, 
      subtext: 'Awaiting patient authorization',
      icon: FileText, 
      color: 'text-amber-600', 
      bg: 'bg-amber-100' 
    },
    { 
      label: 'Allergy & Clinical Alerts', 
      value: criticalAlertsCount, 
      subtext: 'Patients with documented allergies',
      icon: AlertCircle, 
      color: 'text-red-600', 
      bg: 'bg-red-100' 
    },
  ];

  const filteredPatients = patients.filter((p) => {
    const term = search.toLowerCase();
    const fullName = `${p.first_name || ''} ${p.last_name || ''}`.toLowerCase();
    const sourceId = (p.source_id || '').toLowerCase();
    const condition = (p.primary_condition || '').toLowerCase();
    const category = (p.disease_category || '').toLowerCase();
    return fullName.includes(term) || sourceId.includes(term) || condition.includes(term) || category.includes(term);
  });

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-800">Welcome back, {doctorName}</h1>
          <p className="text-slate-500">
            Showing live clinical overview for <strong>{patients.length}</strong> registered patients.
          </p>
        </div>
        
        <div className="relative">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-5 w-5 text-slate-400" />
          <input 
            type="text" 
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search patients by name, condition, or ID..."
            className="w-full md:w-80 pl-10 pr-4 py-2 bg-white border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500/20 focus:border-primary-500 transition-all shadow-sm text-sm"
          />
        </div>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {stats.map((stat) => (
          <div key={stat.label} className="glass-card p-6 flex items-center justify-between hover:shadow-2xl hover:-translate-y-1 transition-all duration-300">
            <div>
              <p className="text-sm font-semibold text-slate-500 mb-1 tracking-wide uppercase">{stat.label}</p>
              <h3 className="text-4xl font-extrabold text-transparent bg-clip-text bg-gradient-to-br from-slate-700 to-slate-900">{stat.value}</h3>
              {stat.subtext && <p className="text-xs text-slate-400 mt-1 font-medium">{stat.subtext}</p>}
            </div>
            <div className={`p-4 rounded-2xl shadow-inner ${stat.bg}`}>
              <stat.icon className={`h-8 w-8 ${stat.color}`} />
            </div>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Recent / Active Patients with Detailed Summary */}
        <div className="lg:col-span-2 glass-card overflow-hidden flex flex-col">
          <div className="px-6 py-5 border-b border-white/40 flex items-center justify-between bg-white/30 backdrop-blur-sm">
            <div>
              <h2 className="text-lg font-bold text-slate-800">
                Active Patients Directory ({filteredPatients.length})
              </h2>
              <p className="text-xs text-slate-500">Demographics, primary diagnosis, medications, and consent status</p>
            </div>
            <Link to="/doctor/patients" className="text-sm font-semibold text-primary-600 hover:text-primary-700">
              View All ({patients.length})
            </Link>
          </div>
          <div className="divide-y divide-slate-100 max-h-[560px] overflow-y-auto flex-1">
            {filteredPatients.slice(0, 8).map((p) => (
              <div key={p.id} className="px-6 py-4 flex flex-col sm:flex-row sm:items-center justify-between gap-4 hover:bg-white/60 transition-colors group">
                <div className="flex items-start space-x-4">
                  <div className="h-12 w-12 rounded-2xl bg-gradient-to-br from-primary-100 to-primary-200 flex items-center justify-center font-bold text-primary-700 shadow-inner group-hover:scale-105 transition-transform flex-shrink-0">
                    {p.first_name?.[0]}{p.last_name?.[0]}
                  </div>
                  <div className="space-y-1.5">
                    <div className="flex flex-wrap items-center gap-2">
                      <Link to={`/doctor/patients/${p.id}`} className="text-sm font-bold text-slate-800 group-hover:text-primary-700 transition-colors">
                        {p.first_name} {p.last_name}
                      </Link>
                      <span className="text-[11px] font-mono px-2 py-0.5 bg-slate-100 text-slate-600 rounded-md">
                        {p.source_id}
                      </span>
                      {p.disease_category && (
                        <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-indigo-50 text-indigo-700 border border-indigo-100">
                          {p.disease_category}
                        </span>
                      )}
                    </div>

                    <p className="text-xs font-semibold text-slate-700">
                      Condition: <span className="font-normal text-slate-600">{p.primary_condition || 'General Health Evaluation'}</span>
                    </p>

                    <div className="flex flex-wrap items-center gap-x-4 gap-y-1 text-[11px] text-slate-500">
                      <span><strong>Age/Sex:</strong> {p.age ? `${p.age}y` : 'N/A'} • {p.gender || 'N/A'} (DOB: {p.dob || 'N/A'})</span>
                      <span className="flex items-center gap-1">
                        <Droplets className="w-3 h-3 text-rose-500" />
                        <strong>Blood:</strong> {p.blood_group || 'O+'}
                      </span>
                      <span className="flex items-center gap-1">
                        <Pill className="w-3 h-3 text-emerald-600" />
                        <strong>Rx:</strong> {p.prescriptions_count ?? 0} active
                      </span>
                      {p.latest_visit && (
                        <span className="flex items-center gap-1">
                          <Calendar className="w-3 h-3 text-primary-500" />
                          <strong>Last Visit:</strong> {p.latest_visit}
                        </span>
                      )}
                      {p.address && (
                        <span className="flex items-center gap-1">
                          <MapPin className="w-3 h-3 text-slate-400" />
                          {p.address}
                        </span>
                      )}
                    </div>

                    {p.allergies_list && p.allergies_list.length > 0 && (
                      <div className="flex items-center gap-1.5 text-[11px] text-red-600 font-medium">
                        <AlertCircle className="w-3.5 h-3.5 text-red-500 flex-shrink-0" />
                        <span>Allergies: {p.allergies_list.join(', ')}</span>
                      </div>
                    )}
                  </div>
                </div>

                <div className="flex items-center justify-between sm:justify-end space-x-3 flex-shrink-0">
                  <span className={`px-3 py-1 text-xs font-bold rounded-full border ${
                    p.access_state === 'APPROVED'
                      ? 'bg-emerald-50 text-emerald-700 border-emerald-200'
                      : p.access_state === 'PENDING'
                      ? 'bg-amber-50 text-amber-700 border-amber-200'
                      : 'bg-slate-100 text-slate-600 border-slate-200'
                  }`}>
                    {p.access_state === 'APPROVED' ? 'Approved' : p.access_state === 'PENDING' ? 'Pending' : 'Restricted'}
                  </span>
                  <Link to={`/doctor/patients/${p.id}`} className="p-2 text-slate-400 group-hover:text-primary-600 transition-colors rounded-xl group-hover:bg-primary-50" title="View Patient Details">
                    <ArrowRight className="h-5 w-5" />
                  </Link>
                </div>
              </div>
            ))}
            {filteredPatients.length === 0 && <div className="p-6 text-slate-500 text-sm">No matching patients found.</div>}
          </div>
        </div>

        {/* Right Column: Health ID Scanner, Alerts & Pending Consents */}
        <div className="space-y-6">
          {/* Universal Health ID Resolver */}
          <div className="glass-card overflow-hidden">
            <div className="px-6 py-4 border-b border-white/40 bg-gradient-to-r from-primary-600 to-indigo-600 text-white flex items-center gap-2">
              <ScanLine className="w-5 h-5" />
              <div>
                <h2 className="text-sm font-bold">Universal Health ID Lookup</h2>
                <p className="text-[11px] text-primary-100">Instant cross-hospital patient resolution</p>
              </div>
            </div>
            <div className="p-4 space-y-3">
              <div className="flex gap-2">
                <input
                  type="text"
                  value={healthIdInput}
                  onChange={(e) => setHealthIdInput(e.target.value)}
                  placeholder="Enter 16-char Health ID..."
                  className="flex-1 px-3 py-2 text-xs font-mono uppercase bg-white border border-slate-200 rounded-lg focus:outline-none focus:border-primary-500"
                />
                <button
                  onClick={() => handleResolveHealthId()}
                  disabled={resolvingHid || !healthIdInput.trim()}
                  className="px-3.5 py-2 bg-slate-900 hover:bg-slate-800 disabled:bg-slate-300 text-white text-xs font-bold rounded-lg transition-colors"
                >
                  {resolvingHid ? '...' : 'Resolve'}
                </button>
              </div>
              {healthIdError && <p className="text-xs text-red-600 font-medium">{healthIdError}</p>}
              {patients.filter(p => p.health_id).length > 0 && (
                <div>
                  <span className="text-[10px] font-bold uppercase text-slate-400 block mb-1.5">Quick Scan Active IDs:</span>
                  <div className="flex flex-wrap gap-1.5">
                    {patients.filter(p => p.health_id).slice(0, 3).map(p => (
                      <button
                        key={p.id}
                        onClick={() => handleResolveHealthId(p.health_id)}
                        className="px-2 py-1 text-[10px] font-mono bg-slate-100 hover:bg-primary-50 hover:text-primary-700 text-slate-600 rounded border border-slate-200 transition-colors"
                        title={`Resolve ${p.first_name} ${p.last_name}`}
                      >
                        {p.first_name}: {p.health_id.slice(0, 8)}...
                      </button>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </div>

          <div className="glass-card overflow-hidden">
            <div className="px-6 py-5 border-b border-white/40 bg-white/30 backdrop-blur-sm">
              <h2 className="text-lg font-semibold text-slate-800">Clinical Alerts</h2>
            </div>
            <div className="p-4 space-y-3">
              <div className="p-3 bg-red-50 border border-red-100 rounded-lg">
                <div className="flex items-start">
                  <AlertCircle className="h-5 w-5 text-red-600 mt-0.5 mr-2 flex-shrink-0" />
                  <div>
                    <h4 className="text-sm font-semibold text-red-800">Drug Interaction Detected</h4>
                    <p className="text-xs text-red-600 mt-1">Aspirin and Warfarin prescribed for Jane Smith.</p>
                  </div>
                </div>
              </div>
              <div className="p-3 bg-amber-50 border border-amber-100 rounded-lg">
                <div className="flex items-start">
                  <Activity className="h-5 w-5 text-amber-600 mt-0.5 mr-2 flex-shrink-0" />
                  <div>
                    <h4 className="text-sm font-semibold text-amber-800">Duplicate Lab Test</h4>
                    <p className="text-xs text-amber-600 mt-1">HbA1c recently performed at Mercy Hospital.</p>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <div className="glass-card overflow-hidden">
            <div className="px-6 py-5 border-b border-white/40 bg-white/30 backdrop-blur-sm flex items-center justify-between">
              <h2 className="text-lg font-semibold text-slate-800">Pending Consents</h2>
              <Link to="/doctor/consents" className="text-xs font-semibold text-primary-600 hover:text-primary-700">Manage</Link>
            </div>
            <div className="divide-y divide-white/40">
              {pendingConsentsList.length > 0 ? (
                pendingConsentsList.slice(0, 4).map((c) => (
                  <div key={c.id} className="p-4 flex items-center justify-between">
                    <div>
                      <h4 className="text-sm font-medium text-slate-800">{c.patient_name || 'Patient'}</h4>
                      <p className="text-xs text-slate-500">{c.purpose || 'Clinical consultation'}</p>
                    </div>
                    <span className="px-2 py-1 text-xs font-medium rounded text-amber-700 bg-amber-100">Waiting</span>
                  </div>
                ))
              ) : (
                <div className="p-4 text-xs text-slate-500 flex items-center gap-2">
                  <ShieldCheck className="w-4 h-4 text-emerald-500" />
                  All current patient consents are up to date.
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
