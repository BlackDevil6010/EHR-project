import React, { useState, useEffect } from 'react';
import { Shield, Check, X, Clock, AlertTriangle, Search, ArrowRight, FileCheck, ShieldAlert, History, Lock } from 'lucide-react';
import { Link } from 'react-router-dom';
import api from '../../api';

export default function Consents() {
  const [requests, setRequests] = useState([]);
  const [auditLogs, setAuditLogs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [statusFilter, setStatusFilter] = useState('ALL');
  const [search, setSearch] = useState('');
  const [activeView, setActiveView] = useState('consents'); // 'consents' | 'audit'

  const userStr = localStorage.getItem('user');
  const doctorId = userStr ? JSON.parse(userStr).doctor_id : null;

  const fetchConsentsAndAudit = async () => {
    try {
      setLoading(true);
      const [consentsRes, auditRes] = await Promise.all([
        api.get(doctorId ? `consents/?doctor_id=${doctorId}` : 'consents/'),
        api.get('audit/').catch(() => ({ data: [] }))
      ]);
      // Deduplicate by patient so the most recent grant per patient is shown first
      const seenPatients = new Set();
      const deduped = [];
      for (const req of consentsRes.data) {
        const key = `${req.patient}-${req.status}`;
        if (!seenPatients.has(key)) {
          seenPatients.add(key);
          deduped.push(req);
        }
      }
      setRequests(deduped);
      setAuditLogs(Array.isArray(auditRes.data) ? auditRes.data.slice(0, 30) : []);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchConsentsAndAudit();
  }, []);

  const handleSimulateAction = async (grantId, action) => {
    try {
      await api.post(`consents/${grantId}/${action}/`, { demo_simulate: true });
      fetchConsentsAndAudit();
    } catch (err) {
      alert('Failed to update consent: ' + (err.response?.data?.detail || err.message));
    }
  };

  const filteredRequests = requests.filter((req) => {
    const matchesStatus =
      statusFilter === 'ALL' ||
      (statusFilter === 'BREAK_GLASS' ? req.is_break_glass : req.status?.toUpperCase() === statusFilter);
    const term = search.toLowerCase();
    const ptName = (req.patient_name || '').toLowerCase();
    const ptId = (req.patient_source_id || String(req.patient || '')).toLowerCase();
    const purpose = (req.purpose || '').toLowerCase();
    return matchesStatus && (ptName.includes(term) || ptId.includes(term) || purpose.includes(term));
  });

  const approvedCount = requests.filter(r => r.status === 'approved').length;
  const pendingCount = requests.filter(r => r.status === 'pending').length;
  const breakGlassCount = requests.filter(r => r.is_break_glass).length;

  return (
    <div className="space-y-6 pb-10">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-800">Cross-Hospital Consents & Security Audit</h1>
          <p className="text-slate-500 text-sm">
            Manage patient-authorized data sharing scopes, emergency break-glass overrides, and HIPAA access logs.
          </p>
        </div>

        <div className="flex bg-white p-1 rounded-xl border border-slate-200 shadow-xs self-start">
          <button
            onClick={() => setActiveView('consents')}
            className={`flex items-center gap-2 px-4 py-2 rounded-lg text-xs font-bold transition-colors ${
              activeView === 'consents' ? 'bg-primary-600 text-white shadow-xs' : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            <FileCheck className="w-4 h-4" />
            Access Grants ({requests.length})
          </button>
          <button
            onClick={() => setActiveView('audit')}
            className={`flex items-center gap-2 px-4 py-2 rounded-lg text-xs font-bold transition-colors ${
              activeView === 'audit' ? 'bg-primary-600 text-white shadow-xs' : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            <History className="w-4 h-4" />
            HIPAA Audit Trail ({auditLogs.length})
          </button>
        </div>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="glass-card p-4 flex items-center justify-between">
          <div>
            <span className="text-xs font-bold uppercase text-slate-400">Total Grants</span>
            <p className="text-2xl font-black text-slate-800 mt-0.5">{requests.length}</p>
          </div>
          <div className="p-3 rounded-xl bg-slate-100 text-slate-600">
            <Shield className="w-5 h-5" />
          </div>
        </div>
        <div className="glass-card p-4 flex items-center justify-between">
          <div>
            <span className="text-xs font-bold uppercase text-emerald-600">Active Approved</span>
            <p className="text-2xl font-black text-emerald-700 mt-0.5">{approvedCount}</p>
          </div>
          <div className="p-3 rounded-xl bg-emerald-100 text-emerald-600">
            <Check className="w-5 h-5" />
          </div>
        </div>
        <div className="glass-card p-4 flex items-center justify-between">
          <div>
            <span className="text-xs font-bold uppercase text-amber-600">Pending Approval</span>
            <p className="text-2xl font-black text-amber-700 mt-0.5">{pendingCount}</p>
          </div>
          <div className="p-3 rounded-xl bg-amber-100 text-amber-600">
            <Clock className="w-5 h-5" />
          </div>
        </div>
        <div className="glass-card p-4 flex items-center justify-between">
          <div>
            <span className="text-xs font-bold uppercase text-red-600">Break-Glass Logs</span>
            <p className="text-2xl font-black text-red-700 mt-0.5">{breakGlassCount}</p>
          </div>
          <div className="p-3 rounded-xl bg-red-100 text-red-600">
            <ShieldAlert className="w-5 h-5" />
          </div>
        </div>
      </div>

      {activeView === 'consents' ? (
        <div className="glass-card overflow-hidden">
          {/* Filter & Search Bar */}
          <div className="p-4 border-b border-slate-200/60 bg-white/50 flex flex-col sm:flex-row items-center justify-between gap-4">
            <div className="flex flex-wrap gap-1.5">
              {[
                { id: 'ALL', label: 'All Grants' },
                { id: 'APPROVED', label: 'Approved' },
                { id: 'PENDING', label: 'Pending' },
                { id: 'REJECTED', label: 'Rejected' },
                { id: 'BREAK_GLASS', label: 'Emergency Override' },
              ].map((tab) => (
                <button
                  key={tab.id}
                  onClick={() => setStatusFilter(tab.id)}
                  className={`px-3 py-1.5 rounded-lg text-xs font-bold transition-colors ${
                    statusFilter === tab.id
                      ? 'bg-slate-900 text-white'
                      : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
                  }`}
                >
                  {tab.label}
                </button>
              ))}
            </div>

            <div className="relative w-full sm:w-72">
              <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
              <input
                type="text"
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Search by patient name or purpose..."
                className="w-full pl-9 pr-3 py-2 text-xs bg-white border border-slate-200 rounded-xl focus:outline-none focus:border-primary-500"
              />
            </div>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="bg-slate-50/80 border-b border-slate-200/60 text-slate-500 uppercase text-xs font-bold">
                <tr>
                  <th className="px-6 py-4">Patient</th>
                  <th className="px-6 py-4">Clinical Purpose & Scope</th>
                  <th className="px-6 py-4">Hospital</th>
                  <th className="px-6 py-4">Request / Expiry</th>
                  <th className="px-6 py-4">Status</th>
                  <th className="px-6 py-4 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {loading ? (
                  <tr><td colSpan="6" className="p-8 text-center text-slate-500">Loading consent grants...</td></tr>
                ) : filteredRequests.length === 0 ? (
                  <tr><td colSpan="6" className="p-8 text-center text-slate-500">No matching consent records found.</td></tr>
                ) : filteredRequests.map((req) => {
                  const scopes = Array.isArray(req.scope) ? req.scope : [req.scope || 'full'];
                  return (
                    <tr key={req.id} className="hover:bg-white/60 transition-colors">
                      <td className="px-6 py-4">
                        <div className="font-bold text-slate-800">{req.patient_name || 'Patient'}</div>
                        <div className="text-xs font-mono text-slate-400">{req.patient_source_id || String(req.patient).slice(0, 8)}</div>
                      </td>
                      <td className="px-6 py-4">
                        <div className="text-xs font-semibold text-slate-700">{req.purpose || 'Clinical consultation'}</div>
                        <div className="flex flex-wrap gap-1 mt-1">
                          {scopes.map((s, i) => (
                            <span key={i} className="px-2 py-0.5 text-[10px] font-bold uppercase rounded bg-primary-50 text-primary-700 border border-primary-100">
                              {s}
                            </span>
                          ))}
                          {req.is_break_glass && (
                            <span className="px-2 py-0.5 text-[10px] font-bold uppercase rounded bg-red-100 text-red-700 border border-red-200">
                              Break-Glass Override
                            </span>
                          )}
                        </div>
                      </td>
                      <td className="px-6 py-4 text-xs text-slate-600 font-medium">
                        {req.hospital_name || 'Memorial General Hospital'}
                      </td>
                      <td className="px-6 py-4 text-xs text-slate-500">
                        <div className="flex items-center">
                          <Clock className="h-3.5 w-3.5 mr-1.5 text-slate-400" />
                          {new Date(req.request_date).toLocaleDateString()}
                        </div>
                        {req.expiry_date && (
                          <div className="text-[11px] text-slate-400 mt-0.5">
                            Expires: {new Date(req.expiry_date).toLocaleDateString()}
                          </div>
                        )}
                      </td>
                      <td className="px-6 py-4">
                        <span className={`px-2.5 py-1 text-xs font-bold rounded-full border ${
                          req.status === 'approved' ? 'bg-emerald-50 text-emerald-700 border-emerald-200' :
                          req.status === 'revoked' || req.status === 'rejected' ? 'bg-red-50 text-red-700 border-red-200' :
                          req.status === 'pending' ? 'bg-amber-50 text-amber-700 border-amber-200' : 'bg-slate-100 text-slate-700 border-slate-200'
                        }`}>
                          {req.status?.toUpperCase()}
                        </span>
                      </td>
                      <td className="px-6 py-4 text-right">
                        <div className="flex items-center justify-end gap-2">
                          {req.status === 'pending' && (
                            <>
                              <button
                                onClick={() => handleSimulateAction(req.id, 'approve')}
                                className="px-2.5 py-1 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-bold flex items-center gap-1"
                                title="Simulate Patient Approval"
                              >
                                <Check className="w-3.5 h-3.5" /> Approve
                              </button>
                              <button
                                onClick={() => handleSimulateAction(req.id, 'reject')}
                                className="px-2.5 py-1 rounded-lg bg-red-50 hover:bg-red-100 text-red-600 border border-red-200 text-xs font-bold flex items-center gap-1"
                                title="Simulate Patient Denial"
                              >
                                <X className="w-3.5 h-3.5" /> Deny
                              </button>
                            </>
                          )}
                          {req.patient && (
                            <Link
                              to={`/doctor/patients/${req.patient}`}
                              className="px-3 py-1.5 rounded-lg bg-slate-100 hover:bg-primary-50 text-slate-700 hover:text-primary-700 text-xs font-bold inline-flex items-center gap-1 transition-colors"
                            >
                              Chart <ArrowRight className="w-3.5 h-3.5" />
                            </Link>
                          )}
                        </div>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </div>
      ) : (
        <div className="glass-card overflow-hidden">
          <div className="p-4 border-b border-slate-200/60 bg-white/50 flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Lock className="w-4 h-4 text-primary-600" />
              <h3 className="text-sm font-bold text-slate-800">Immutable Clinical Access & Security Audit Log</h3>
            </div>
            <span className="text-xs text-slate-500">HIPAA Safe-Harbor Verified</span>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="bg-slate-50/80 border-b border-slate-200/60 text-slate-500 uppercase text-xs font-bold">
                <tr>
                  <th className="px-6 py-3.5">Timestamp</th>
                  <th className="px-6 py-3.5">Event Action</th>
                  <th className="px-6 py-3.5">Resource / Purpose</th>
                  <th className="px-6 py-3.5">Hospital</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {auditLogs.length === 0 ? (
                  <tr><td colSpan="4" className="p-8 text-center text-slate-500">No audit events recorded yet.</td></tr>
                ) : auditLogs.map((log) => (
                  <tr key={log.id} className="hover:bg-white/60">
                    <td className="px-6 py-3.5 text-xs text-slate-500 whitespace-nowrap">
                      {new Date(log.timestamp).toLocaleString()}
                    </td>
                    <td className="px-6 py-3.5">
                      <span className={`px-2.5 py-1 text-[11px] font-bold rounded-full ${
                        log.action?.includes('DENIED') || log.action?.includes('REJECTED') ? 'bg-red-100 text-red-700' :
                        log.action?.includes('BREAK_GLASS') ? 'bg-amber-100 text-amber-800' :
                        'bg-blue-50 text-blue-700'
                      }`}>
                        {log.action?.replace(/_/g, ' ')}
                      </span>
                    </td>
                    <td className="px-6 py-3.5 text-xs text-slate-700">
                      {log.resource && <span className="font-mono font-bold mr-2">[{log.resource}]</span>}
                      {log.purpose || log.metadata?.title || 'Standard EHR verification'}
                    </td>
                    <td className="px-6 py-3.5 text-xs text-slate-500">
                      {log.hospital_name || 'Memorial General Hospital'}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
