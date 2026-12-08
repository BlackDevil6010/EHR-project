import React, { useState, useEffect } from 'react';
import { 
  Search, Filter, ArrowRight, UserPlus, Activity, 
  Stethoscope, ShieldAlert, Heart, Wind, Droplets, 
  Virus, Sparkles, CheckCircle2, ChevronRight, Layers,
  Check, X, Clock, User
} from 'lucide-react';
import { Link, useNavigate } from 'react-router-dom';
import api from '../../api';
import SpotlightCard from './SpotlightCard';

export default function DoctorPatients() {
  const navigate = useNavigate();

  const [patients, setPatients] = useState([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('ALL');
  const [filterState, setFilterState] = useState('ALL');
  const [showFilters, setShowFilters] = useState(false);

  // Request Access Modal State
  const [requestTargetPatient, setRequestTargetPatient] = useState(null);
  const [requestModal, setRequestModal] = useState(false);
  const [scopes, setScopes] = useState({ full: true, encounters: false, conditions: false, prescriptions: false, labs: false });
  const [purpose, setPurpose] = useState('Clinical consultation & medical records review');
  const [submittingRequest, setSubmittingRequest] = useState(false);
  const [requestResult, setRequestResult] = useState(null);

  const handleOpenRequest = (patient) => {
    setRequestTargetPatient(patient);
    setScopes({ full: true, encounters: false, conditions: false, prescriptions: false, labs: false });
    setPurpose(`Clinical review and care management for ${patient.first_name} ${patient.last_name}`);
    setRequestResult(null);
    setRequestModal(true);
  };

  const handleSubmitRequest = async () => {
    if (!requestTargetPatient || submittingRequest) return;
    setSubmittingRequest(true);
    try {
      const activeScopes = scopes.full ? ['full'] : Object.keys(scopes).filter(k => scopes[k]);
      const userStr = localStorage.getItem('user');
      const doctorId = userStr ? JSON.parse(userStr).doctor_id : null;

      const res = await api.post('consents/request/', {
        patient_id: requestTargetPatient.id,
        doctor_id: doctorId,
        scope: activeScopes,
        purpose: purpose
      });

      setRequestResult(res.data);
      // Refresh list to update badge
      const pRes = await api.get('patients/');
      setPatients(pRes.data);
    } catch (err) {
      console.error(err);
      alert('Failed to request patient access: ' + (err.response?.data?.error || err.message));
    } finally {
      setSubmittingRequest(false);
    }
  };


  useEffect(() => {
    const fetchPatients = async () => {
      try {
        const response = await api.get('patients/');
        setPatients(response.data);
      } catch (error) {
        console.error("Error fetching patients:", error);
      } finally {
        setLoading(false);
      }
    };
    fetchPatients();
  }, []);

  const categories = [
    { 
      id: 'ALL', 
      label: 'All Conditions', 
      icon: Layers, 
      color: 'from-slate-600 to-slate-800',
      badgeBg: 'bg-slate-100 text-slate-700 border-slate-200' 
    },
    { 
      id: 'Infectious & Communicable Diseases', 
      label: 'Infectious & Communicable', 
      icon: Activity, 
      color: 'from-amber-500 to-orange-600',
      badgeBg: 'bg-amber-50 text-amber-700 border-amber-200' 
    },
    { 
      id: 'Cancers (Oncology)', 
      label: 'Cancers (Oncology)', 
      icon: ShieldAlert, 
      color: 'from-purple-600 to-indigo-700',
      badgeBg: 'bg-purple-50 text-purple-700 border-purple-200' 
    },
    { 
      id: 'Respiratory Diseases', 
      label: 'Respiratory Diseases', 
      icon: Wind, 
      color: 'from-sky-500 to-blue-600',
      badgeBg: 'bg-sky-50 text-sky-700 border-sky-200' 
    },
    { 
      id: 'Cardiovascular & Heart Diseases', 
      label: 'Cardiovascular & Heart', 
      icon: Heart, 
      color: 'from-rose-500 to-red-600',
      badgeBg: 'bg-rose-50 text-rose-700 border-rose-200' 
    },
    { 
      id: 'Kidney Diseases', 
      label: 'Kidney Diseases (Renal)', 
      icon: Droplets, 
      color: 'from-teal-500 to-emerald-600',
      badgeBg: 'bg-teal-50 text-teal-700 border-teal-200' 
    },
  ];

  // Calculate patient count per category
  const getCategoryCount = (catId) => {
    if (catId === 'ALL') return patients.length;
    return patients.filter(p => p.disease_category === catId).length;
  };

  const getCategoryTheme = (cat) => {
    switch (cat) {
      case 'Infectious & Communicable Diseases':
        return { 
          badge: 'bg-amber-500/15 text-amber-300 border-amber-400/30', 
          dot: 'bg-amber-400', 
          border: 'hover:border-amber-400/50',
          gradient: 'from-amber-500/20 via-orange-500/10 to-transparent'
        };
      case 'Cancers (Oncology)':
        return { 
          badge: 'bg-purple-500/15 text-purple-300 border-purple-400/30', 
          dot: 'bg-purple-400', 
          border: 'hover:border-purple-400/50',
          gradient: 'from-purple-500/20 via-indigo-500/10 to-transparent'
        };
      case 'Respiratory Diseases':
        return { 
          badge: 'bg-sky-500/15 text-sky-300 border-sky-400/30', 
          dot: 'bg-sky-400', 
          border: 'hover:border-sky-400/50',
          gradient: 'from-sky-500/20 via-blue-500/10 to-transparent'
        };
      case 'Cardiovascular & Heart Diseases':
        return { 
          badge: 'bg-rose-500/15 text-rose-300 border-rose-400/30', 
          dot: 'bg-rose-400', 
          border: 'hover:border-rose-400/50',
          gradient: 'from-rose-500/20 via-red-500/10 to-transparent'
        };
      case 'Kidney Diseases':
        return { 
          badge: 'bg-teal-500/15 text-teal-300 border-teal-400/30', 
          dot: 'bg-teal-400', 
          border: 'hover:border-teal-400/50',
          gradient: 'from-teal-500/20 via-emerald-500/10 to-transparent'
        };
      default:
        return { 
          badge: 'bg-slate-500/15 text-slate-300 border-slate-400/30', 
          dot: 'bg-slate-400', 
          border: 'hover:border-slate-400/50',
          gradient: 'from-slate-500/20 via-slate-500/10 to-transparent'
        };
    }
  };

  const filteredPatients = patients.filter(p => {
    const fullName = `${p.first_name} ${p.last_name}`.toLowerCase();
    const condition = (p.primary_condition || '').toLowerCase();
    const sourceId = (p.source_id || '').toLowerCase();
    const term = search.toLowerCase();

    const matchesSearch = fullName.includes(term) || condition.includes(term) || sourceId.includes(term);
    const matchesFilter = filterState === 'ALL' || p.access_state === filterState;
    const matchesCategory = selectedCategory === 'ALL' || p.disease_category === selectedCategory;

    return matchesSearch && matchesFilter && matchesCategory;
  });

  return (
    <div className="space-y-6 pb-12 animate-fade-in">
      {/* Top Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl md:text-3xl font-extrabold text-slate-800 tracking-tight">
            Patient Disease Registry
          </h1>
          <p className="text-slate-500 text-sm mt-0.5">
            Classified cohort records across infectious, oncology, respiratory, cardiovascular, and renal disease categories.
          </p>
        </div>
        
        <div className="flex items-center gap-3">
          <div className="px-4 py-2 rounded-xl bg-white/80 border border-slate-200/80 shadow-sm text-xs font-semibold text-slate-700 flex items-center gap-2">
            <span className="w-2.5 h-2.5 rounded-full bg-emerald-500 animate-pulse" />
            <span>{patients.length} Registered Clinical Patients</span>
          </div>
        </div>
      </div>

      {/* Disease Category Pills Selector */}
      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3">
        {categories.map((cat) => {
          const Icon = cat.icon;
          const isSelected = selectedCategory === cat.id;
          const count = getCategoryCount(cat.id);
          
          return (
            <button
              key={cat.id}
              onClick={() => setSelectedCategory(cat.id)}
              className={`p-3.5 rounded-2xl border text-left transition-all duration-200 flex flex-col justify-between relative overflow-hidden group ${
                isSelected 
                  ? 'bg-slate-900 text-white border-slate-900 shadow-lg -translate-y-0.5 ring-2 ring-primary-500/20' 
                  : 'bg-white/80 hover:bg-white text-slate-700 border-slate-200/80 hover:shadow-md hover:border-slate-300'
              }`}
            >
              <div className="flex items-center justify-between w-full mb-2">
                <div className={`p-2 rounded-xl ${isSelected ? 'bg-white/10 text-white' : 'bg-slate-100 text-slate-600 group-hover:text-primary-600'}`}>
                  <Icon className="w-4 h-4" />
                </div>
                <span className={`text-xs font-black px-2 py-0.5 rounded-full ${
                  isSelected ? 'bg-primary-500 text-white' : 'bg-slate-100 text-slate-600 font-mono'
                }`}>
                  {count}
                </span>
              </div>
              <div>
                <div className={`text-xs font-bold leading-snug line-clamp-2 ${isSelected ? 'text-white' : 'text-slate-800'}`}>
                  {cat.label}
                </div>
              </div>
            </button>
          );
        })}
      </div>

      {/* Search and Filters Bar */}
      <div className="glass-card overflow-hidden">
        <div className="p-4 md:p-5 border-b border-white/40 bg-white/40 backdrop-blur-md flex flex-col sm:flex-row gap-4 items-center justify-between">
          <div className="relative flex-1 w-full">
            <Search className="absolute left-3.5 top-1/2 -translate-y-1/2 h-5 w-5 text-slate-400" />
            <input 
              type="text" 
              placeholder="Search by patient name, condition (e.g. Asthma, STEMI, CKD), or ID..." 
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="w-full pl-11 pr-4 py-2.5 bg-white border border-slate-200/80 rounded-xl focus:outline-none focus:ring-2 focus:ring-primary-500/20 focus:border-primary-500 text-sm shadow-inner transition-all"
            />
          </div>
          
          <div className="flex items-center gap-3 w-full sm:w-auto">
            <div className="relative">
              <button 
                onClick={() => setShowFilters(!showFilters)} 
                className={`flex items-center gap-2 px-4 py-2.5 rounded-xl border text-sm font-semibold transition-all ${
                  filterState !== 'ALL' 
                    ? 'bg-primary-50 border-primary-300 text-primary-700 shadow-sm' 
                    : 'bg-white border-slate-200 text-slate-700 hover:bg-slate-50'
                }`}
              >
                <Filter className={`h-4 w-4 ${filterState !== 'ALL' ? 'text-primary-600' : 'text-slate-400'}`} />
                <span>{filterState === 'ALL' ? 'Access State' : filterState.replace('_', ' ')}</span>
              </button>
              
              {showFilters && (
                <div className="absolute right-0 top-full mt-2 w-48 bg-white rounded-2xl shadow-xl border border-slate-200 overflow-hidden z-30 animate-slide-up">
                  <div className="p-2 space-y-1">
                    <button onClick={() => { setFilterState('ALL'); setShowFilters(false); }} className={`w-full text-left px-3 py-2 rounded-lg text-xs font-semibold ${filterState === 'ALL' ? 'bg-primary-50 text-primary-700' : 'hover:bg-slate-50 text-slate-700'}`}>All Access States</button>
                    <button onClick={() => { setFilterState('APPROVED'); setShowFilters(false); }} className={`w-full text-left px-3 py-2 rounded-lg text-xs font-semibold ${filterState === 'APPROVED' ? 'bg-primary-50 text-primary-700' : 'hover:bg-slate-50 text-slate-700'}`}>Approved</button>
                    <button onClick={() => { setFilterState('PENDING'); setShowFilters(false); }} className={`w-full text-left px-3 py-2 rounded-lg text-xs font-semibold ${filterState === 'PENDING' ? 'bg-primary-50 text-primary-700' : 'hover:bg-slate-50 text-slate-700'}`}>Pending</button>
                    <button onClick={() => { setFilterState('NO_ACCESS'); setShowFilters(false); }} className={`w-full text-left px-3 py-2 rounded-lg text-xs font-semibold ${filterState === 'NO_ACCESS' ? 'bg-primary-50 text-primary-700' : 'hover:bg-slate-50 text-slate-700'}`}>No Access</button>
                  </div>
                </div>
              )}
            </div>

            {(selectedCategory !== 'ALL' || search || filterState !== 'ALL') && (
              <button
                onClick={() => {
                  setSelectedCategory('ALL');
                  setSearch('');
                  setFilterState('ALL');
                }}
                className="text-xs font-bold text-primary-600 hover:text-primary-800 px-3 py-2 rounded-lg hover:bg-primary-50 transition-colors whitespace-nowrap"
              >
                Reset Filters
              </button>
            )}
          </div>
        </div>
        
        {/* Patients Grid */}
        <div className="p-6">
          {loading ? (
            <div className="flex flex-col items-center justify-center p-16 space-y-3">
              <div className="animate-spin rounded-full h-10 w-10 border-4 border-primary-500 border-t-transparent"></div>
              <p className="text-sm font-medium text-slate-500">Categorizing EHR records...</p>
            </div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {filteredPatients.map((patient) => {
                const theme = getCategoryTheme(patient.disease_category);
                const initials = `${patient.first_name?.[0] || ''}${patient.last_name?.[0] || ''}`;

                return (
                  <SpotlightCard
                    key={patient.id}
                    theme="dark"
                    spotlightColor="#ffffff"
                    intensity={0.15}
                    spotlightSize={240}
                    softness={0.7}
                    shape="circle"
                    borderGlow={0.6}
                    proximity={80}
                    smoothing={0.3}
                    grain={0}
                    ambient={false}
                    flare
                    className={theme.border}
                  >
                    {/* Top gradient banner */}
                    <div className={`p-4 bg-gradient-to-r ${theme.gradient} border-b border-white/10 flex items-start justify-between`}>
                      <div className="flex items-center gap-3">
                        <div className="h-12 w-12 rounded-2xl bg-sky-500/15 shadow-md border border-sky-400/30 flex items-center justify-center font-extrabold text-sky-300 text-base group-hover:scale-105 transition-transform">
                          {initials}
                        </div>
                        <div>
                          <h3 className="font-bold text-white text-base group-hover:text-sky-300 transition-colors leading-tight">
                            {patient.first_name} {patient.last_name}
                          </h3>
                          <span className="text-[11px] font-mono text-slate-400 font-medium">
                            {patient.source_id || patient.id.split('-')[0]}
                          </span>
                        </div>
                      </div>

                      <span className={`text-[10px] uppercase font-extrabold px-2.5 py-1 rounded-full border shadow-xs ${
                        patient.access_state === 'APPROVED' ? 'bg-emerald-500/20 text-emerald-300 border-emerald-400/30' :
                        patient.access_state === 'PENDING' ? 'bg-amber-500/20 text-amber-300 border-amber-400/30' :
                        'bg-white/10 text-slate-300 border-white/15'
                      }`}>
                        {patient.access_state === 'NO_ACCESS' ? 'No Access' : (patient.access_state || 'No Access')}
                      </span>
                    </div>

                    {/* Card Body */}
                    <div className="p-5 flex-1 space-y-4">
                      {/* Disease Category Badge & Health ID */}
                      <div className="flex items-center justify-between gap-2 flex-wrap">
                        <span className={`inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-bold border ${theme.badge}`}>
                          <span className={`w-1.5 h-1.5 rounded-full ${theme.dot}`} />
                          {patient.disease_category || 'General Care'}
                        </span>
                        {patient.health_id && (
                          <span className="text-[10px] font-mono text-slate-300 bg-white/10 border border-white/10 px-2 py-0.5 rounded-md">
                            HID: {patient.health_id.slice(0, 8)}
                          </span>
                        )}
                      </div>

                      {/* Primary Diagnostic Condition */}
                      <div className="p-3 rounded-2xl bg-white/[0.05] border border-white/10">
                        <span className="text-[10px] uppercase font-bold text-slate-400 tracking-wider block mb-1">
                          Primary Clinical Condition
                        </span>
                        <p className="text-xs font-bold text-slate-100 line-clamp-2 leading-relaxed">
                          {patient.primary_condition || 'Clinical Health Monitoring'}
                        </p>
                      </div>

                      {/* Vital Demographic Details */}
                      <div className="grid grid-cols-4 gap-2 text-center text-xs">
                        <div className="p-2 rounded-xl bg-white/[0.04] border border-white/10">
                          <span className="text-[10px] text-slate-400 font-semibold block">Age</span>
                          <span className="font-extrabold text-white">{patient.age ? `${patient.age}y` : 'N/A'}</span>
                        </div>
                        <div className="p-2 rounded-xl bg-white/[0.04] border border-white/10">
                          <span className="text-[10px] text-slate-400 font-semibold block">Gender</span>
                          <span className="font-extrabold text-white">{patient.gender || 'N/A'}</span>
                        </div>
                        <div className="p-2 rounded-xl bg-white/[0.04] border border-white/10">
                          <span className="text-[10px] text-slate-400 font-semibold block">Blood</span>
                          <span className="font-extrabold text-rose-400">{patient.blood_group || 'O+'}</span>
                        </div>
                        <div className="p-2 rounded-xl bg-white/[0.04] border border-white/10">
                          <span className="text-[10px] text-slate-400 font-semibold block">DOB</span>
                          <span className="font-extrabold text-white">{patient.dob ? patient.dob.substring(0, 4) : 'N/A'}</span>
                        </div>
                      </div>

                      {/* Clinical Record Counts & Details */}
                      <div className="space-y-1.5 pt-1 text-[11px] text-slate-300">
                        <div className="flex items-center justify-between">
                          <span className="text-slate-400 font-medium">Clinical Records:</span>
                          <span className="font-semibold text-slate-100">
                            {patient.conditions_count ?? 1} Conditions • {patient.prescriptions_count ?? 0} Active Rx • {patient.encounters_count ?? 1} Visits
                          </span>
                        </div>
                        {patient.latest_visit && (
                          <div className="flex items-center justify-between">
                            <span className="text-slate-400 font-medium">Last Encounter:</span>
                            <span className="font-semibold text-slate-100">{patient.latest_visit}</span>
                          </div>
                        )}
                        {patient.address && (
                          <div className="flex items-center justify-between gap-2">
                            <span className="text-slate-400 font-medium flex-shrink-0">Address:</span>
                            <span className="font-medium text-slate-200 truncate text-right">{patient.address}</span>
                          </div>
                        )}
                        {patient.allergies_list && patient.allergies_list.length > 0 && (
                          <div className="flex items-center justify-between gap-2 text-rose-400 pt-0.5">
                            <span className="font-semibold flex-shrink-0">Allergies:</span>
                            <span className="font-bold truncate text-right">{patient.allergies_list.join(', ')}</span>
                          </div>
                        )}
                      </div>
                    </div>

                    {/* Card Footer */}
                    <div className="px-5 py-3.5 bg-white/[0.03] border-t border-white/10 flex flex-col gap-2 mt-auto">
                      <div className="flex items-center justify-between">
                        <span className="text-[11px] font-medium text-slate-300 flex items-center gap-1">
                          <Stethoscope className="w-3.5 h-3.5 text-sky-400" />
                          {patient.access_state === 'APPROVED' ? 'Full Chart Ready' : patient.access_state === 'PENDING' ? 'Authorization Pending' : 'Restricted Chart'}
                        </span>
                        <Link 
                          to={`/doctor/patients/${patient.id}`} 
                          className="text-sky-400 font-bold text-xs flex items-center gap-1 hover:text-sky-300 transition-colors group-hover:translate-x-0.5"
                        >
                          Open Chart <ArrowRight className="h-3.5 w-3.5" />
                        </Link>
                      </div>

                      <div className="pt-2 border-t border-white/10">
                        <button
                          type="button"
                          onClick={() => handleOpenRequest(patient)}
                          className={`w-full py-2 px-3 rounded-xl font-bold text-xs flex items-center justify-center gap-1.5 transition-all shadow-xs ${
                            patient.access_state === 'APPROVED' 
                              ? 'bg-sky-500/20 text-sky-200 hover:bg-sky-500/30 border border-sky-400/30' 
                              : patient.access_state === 'PENDING'
                              ? 'bg-amber-500/20 text-amber-200 hover:bg-amber-500/30 border border-amber-400/30'
                              : 'bg-sky-500 text-white hover:bg-sky-400 shadow-md shadow-sky-500/20'
                          }`}
                        >
                          <ShieldAlert className="w-3.5 h-3.5 text-amber-300" />
                          <span>Request More Access</span>
                        </button>
                      </div>
                    </div>
                  </SpotlightCard>
                );
              })}
            </div>
          )}

          {!loading && filteredPatients.length === 0 && (
            <div className="p-16 text-center flex flex-col items-center">
              <div className="h-16 w-16 bg-slate-100 rounded-3xl flex items-center justify-center mb-4 text-slate-400">
                <Search className="h-8 w-8" />
              </div>
              <h3 className="text-base font-bold text-slate-800 mb-1">No matching patients in this category</h3>
              <p className="text-slate-500 text-xs max-w-sm mb-4">
                We could not find any patients matching your current search and disease filter.
              </p>
              <button 
                onClick={() => { setSelectedCategory('ALL'); setSearch(''); setFilterState('ALL'); }}
                className="btn-primary text-xs font-bold py-2 px-4"
              >
                Clear All Filters
              </button>
            </div>
          )}
        </div>
      </div>

      {/* Doctor Request Access Modal */}
      {requestModal && requestTargetPatient && (
        <div className="fixed inset-0 bg-slate-900/60 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl shadow-2xl w-full max-w-lg overflow-hidden animate-slide-up border border-slate-100">
            {!requestResult ? (
              <>
                <div className="p-6 bg-gradient-to-r from-primary-600 to-indigo-700 text-white">
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-xs font-bold uppercase tracking-wider text-primary-200 bg-white/10 px-2.5 py-1 rounded-full">
                      Doctor Access Authorization
                    </span>
                    <button 
                      onClick={() => setRequestModal(false)}
                      className="text-white/80 hover:text-white"
                    >
                      <X className="w-5 h-5" />
                    </button>
                  </div>
                  <h3 className="text-xl font-bold">
                    Request Access for {requestTargetPatient.first_name} {requestTargetPatient.last_name}
                  </h3>
                  <p className="text-primary-100 text-xs mt-1">
                    Send a clinical data access grant request to the patient. The patient will receive a prompt to Accept or Deny.
                  </p>
                </div>

                <div className="p-6 space-y-4">
                  <div>
                    <label className="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1.5">
                      Clinical Purpose / Reason
                    </label>
                    <input 
                      type="text" 
                      value={purpose}
                      onChange={(e) => setPurpose(e.target.value)}
                      className="w-full border border-slate-200 rounded-xl p-3 text-sm focus:ring-2 focus:ring-primary-500/20 focus:border-primary-500"
                    />
                  </div>

                  <div>
                    <label className="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-2">
                      Access Scope Requested
                    </label>
                    <div className="grid grid-cols-2 gap-2 text-xs">
                      <label className="flex items-center p-3 border border-slate-200 rounded-xl cursor-pointer hover:bg-slate-50 font-semibold text-slate-800">
                        <input 
                          type="checkbox" 
                          checked={scopes.full} 
                          onChange={(e) => setScopes({...scopes, full: e.target.checked})}
                          className="mr-2.5 h-4 w-4 text-primary-600 rounded" 
                        />
                        Full Health Record
                      </label>
                      {!scopes.full && (
                        <>
                          <label className="flex items-center p-3 border border-slate-200 rounded-xl cursor-pointer hover:bg-slate-50 font-semibold text-slate-700">
                            <input 
                              type="checkbox" 
                              checked={scopes.encounters} 
                              onChange={(e) => setScopes({...scopes, encounters: e.target.checked})}
                              className="mr-2.5 h-4 w-4 text-primary-600 rounded" 
                            />
                            Visit History
                          </label>
                          <label className="flex items-center p-3 border border-slate-200 rounded-xl cursor-pointer hover:bg-slate-50 font-semibold text-slate-700">
                            <input 
                              type="checkbox" 
                              checked={scopes.conditions} 
                              onChange={(e) => setScopes({...scopes, conditions: e.target.checked})}
                              className="mr-2.5 h-4 w-4 text-primary-600 rounded" 
                            />
                            Diagnoses
                          </label>
                          <label className="flex items-center p-3 border border-slate-200 rounded-xl cursor-pointer hover:bg-slate-50 font-semibold text-slate-700">
                            <input 
                              type="checkbox" 
                              checked={scopes.prescriptions} 
                              onChange={(e) => setScopes({...scopes, prescriptions: e.target.checked})}
                              className="mr-2.5 h-4 w-4 text-primary-600 rounded" 
                            />
                            Prescriptions
                          </label>
                          <label className="flex items-center p-3 border border-slate-200 rounded-xl cursor-pointer hover:bg-slate-50 font-semibold text-slate-700">
                            <input 
                              type="checkbox" 
                              checked={scopes.labs} 
                              onChange={(e) => setScopes({...scopes, labs: e.target.checked})}
                              className="mr-2.5 h-4 w-4 text-primary-600 rounded" 
                            />
                            Lab Reports
                          </label>
                        </>
                      )}
                    </div>
                  </div>

                  <div className="flex gap-3 pt-4 border-t border-slate-100">
                    <button 
                      type="button" 
                      onClick={() => setRequestModal(false)}
                      className="btn-secondary flex-1 py-3 text-xs font-bold"
                    >
                      Cancel
                    </button>
                    <button 
                      type="button" 
                      onClick={handleSubmitRequest}
                      disabled={submittingRequest}
                      className="btn-primary flex-1 py-3 text-xs font-bold shadow-md shadow-primary-500/25 flex items-center justify-center gap-2"
                    >
                      <ShieldAlert className="w-4 h-4" />
                      {submittingRequest ? 'Sending Request...' : 'Send Access Request to Patient'}
                    </button>
                  </div>
                </div>
              </>
            ) : (
              <div className="p-8 text-center space-y-5">
                <div className="w-16 h-16 rounded-3xl bg-amber-100 text-amber-600 flex items-center justify-center mx-auto shadow-md">
                  <Clock className="w-8 h-8 animate-pulse" />
                </div>
                <div>
                  <h3 className="text-xl font-bold text-slate-800">
                    Access Request Dispatched!
                  </h3>
                  <p className="text-xs text-slate-500 mt-1.5 max-w-sm mx-auto">
                    The request has been sent to <strong>{requestTargetPatient.first_name} {requestTargetPatient.last_name}</strong>. 
                    The patient now has the option to <strong>Accept</strong> or <strong>Deny</strong> access in their portal.
                  </p>
                </div>

                <div className="p-4 rounded-2xl bg-slate-50 border border-slate-200 text-left space-y-2 text-xs">
                  <div className="flex justify-between text-slate-600">
                    <span>Request Status:</span>
                    <span className="font-bold text-amber-600 uppercase">Pending Patient Authorization</span>
                  </div>
                  <div className="flex justify-between text-slate-600">
                    <span>Requested By:</span>
                    <span className="font-bold text-slate-800">Dr. Sarah Smith</span>
                  </div>
                  <div className="flex justify-between text-slate-600">
                    <span>Clinical Purpose:</span>
                    <span className="font-bold text-slate-800 truncate max-w-[200px]">{purpose}</span>
                  </div>
                </div>

                {/* Consent Request Confirmation */}
                <div className="pt-2 border-t border-slate-100 space-y-2.5">
                  <p className="text-xs text-slate-500 text-center">
                    The access request has been securely recorded. The patient must sign in to their portal to review and approve this request.
                  </p>
                  <button 
                    type="button"
                    onClick={() => { setRequestModal(false); setRequestResult(null); }}
                    className="w-full py-2.5 px-4 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 font-bold text-xs transition-colors"
                  >
                    Close
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}

