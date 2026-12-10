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

  // Emergency QR Access Modal State
  const [emergencyModal, setEmergencyModal] = useState(false);
  const [emergencyHealthId, setEmergencyHealthId] = useState('');
  const [emergencyReason, setEmergencyReason] = useState('');
  const [emergencyLoading, setEmergencyLoading] = useState(false);
  const [emergencyResult, setEmergencyResult] = useState(null);
  const [emergencyError, setEmergencyError] = useState('');

  // Import FHIR R4 Bundle Modal State
  const [importModal, setImportModal] = useState(false);
  const [importJson, setImportJson] = useState('');
  const [importLoading, setImportLoading] = useState(false);
  const [importResult, setImportResult] = useState(null);
  const [importError, setImportError] = useState('');

  const handleEmergencySubmit = async (e) => {
    e.preventDefault();
    setEmergencyError('');
    setEmergencyLoading(true);
    try {
      const res = await api.post('consents/emergency-access/', {
        health_id: emergencyHealthId.trim(),
        justification: emergencyReason.trim(),
      });
      setEmergencyResult(res.data);
      fetchConsentsAndAudit();
    } catch (err) {
      setEmergencyError(err.response?.data?.error || err.response?.data?.justification || 'Failed to grant emergency access.');
    } finally {
      setEmergencyLoading(false);
    }
  };

  const handleFhirImport = async (e) => {
    e.preventDefault();
    setImportError('');
    setImportLoading(true);
    try {
      const parsed = JSON.parse(importJson);
      const res = await api.post('fhir/Bundle/', parsed);
      setImportResult(res.data);
      fetchConsentsAndAudit();
    } catch (err) {
      setImportError(err.response?.data?.error || 'Invalid FHIR R4 Bundle JSON.');
    } finally {
      setImportLoading(false);
    }
  };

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

        <div className="flex flex-wrap items-center gap-2 self-start">
          <button
            onClick={() => { setEmergencyResult(null); setEmergencyError(''); setEmergencyModal(true); }}
            className="flex items-center gap-1.5 px-3.5 py-2 rounded-xl text-xs font-bold bg-red-600 text-white hover:bg-red-700 shadow-xs transition-colors"
          >
            <ShieldAlert className="w-4 h-4" />
            Emergency QR Access
          </button>
          <button
            onClick={() => { setImportResult(null); setImportError(''); setImportModal(true); }}
            className="flex items-center gap-1.5 px-3.5 py-2 rounded-xl text-xs font-bold bg-teal-600 text-white hover:bg-teal-700 shadow-xs transition-colors"
          >
            <ArrowRight className="w-4 h-4" />
            Import FHIR Bundle
          </button>
          <div className="flex bg-white p-1 rounded-xl border border-slate-200 shadow-xs">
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

      {/* Emergency QR Access Modal */}
      {emergencyModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 backdrop-blur-xs p-4">
          <div className="bg-white rounded-2xl shadow-2xl max-w-lg w-full p-6 space-y-4 border border-red-100 max-h-[90vh] overflow-y-auto">
            <div className="flex items-center justify-between border-b border-slate-100 pb-3">
              <div className="flex items-center gap-2 text-red-700">
                <ShieldAlert className="w-5 h-5" />
                <h3 className="font-bold text-lg">Emergency QR Break-Glass Access (30 Min)</h3>
              </div>
              <button onClick={() => setEmergencyModal(false)} className="text-slate-400 hover:text-slate-600"><X className="w-5 h-5" /></button>
            </div>
            {!emergencyResult ? (
              <form onSubmit={handleEmergencySubmit} className="space-y-4">
                <p className="text-xs text-slate-500">
                  For unconscious or critical patients. Shows only life-saving details (blood group, allergies, medications, conditions, emergency contact) for 30 minutes and notifies the patient.
                </p>
                {emergencyError && <div className="p-2.5 text-xs bg-red-50 text-red-700 rounded-lg border border-red-200">{emergencyError}</div>}
                <div>
                  <label className="block text-xs font-bold text-slate-700 mb-1">Patient Health ID (from QR) *</label>
                  <input
                    type="text"
                    required
                    value={emergencyHealthId}
                    onChange={(e) => setEmergencyHealthId(e.target.value)}
                    placeholder="e.g. A1B2C3D4E5F60708"
                    className="w-full px-3 py-2 text-sm border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-red-500"
                  />
                </div>
                <div>
                  <label className="block text-xs font-bold text-slate-700 mb-1">Emergency Reason / Justification *</label>
                  <textarea
                    required
                    rows={3}
                    value={emergencyReason}
                    onChange={(e) => setEmergencyReason(e.target.value)}
                    placeholder="e.g. Unconscious trauma patient in ER — need allergy & blood group check"
                    className="w-full px-3 py-2 text-sm border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-red-500"
                  />
                </div>
                <div className="flex justify-end gap-2">
                  <button type="button" onClick={() => setEmergencyModal(false)} className="px-4 py-2 text-xs font-bold text-slate-600 hover:bg-slate-100 rounded-xl">Cancel</button>
                  <button type="submit" disabled={emergencyLoading} className="px-4 py-2 text-xs font-bold bg-red-600 text-white hover:bg-red-700 rounded-xl disabled:opacity-50">
                    {emergencyLoading ? 'Unlocking...' : 'Unlock 30-Min Emergency Summary'}
                  </button>
                </div>
              </form>
            ) : (
              <div className="space-y-3 text-sm">
                <div className="p-3 bg-amber-50 border border-amber-200 rounded-xl text-xs text-amber-800 font-semibold">
                  Active for {emergencyResult.duration_minutes} minutes (expires {new Date(emergencyResult.expires_at).toLocaleTimeString()}). Logged to Audit Trail.
                </div>
                <div className="grid grid-cols-2 gap-2 text-xs bg-slate-50 p-3 rounded-xl">
                  <div><span className="font-bold text-slate-500">Patient:</span> {emergencyResult.patient?.name}</div>
                  <div><span className="font-bold text-slate-500">Blood Group:</span> <span className="font-bold text-red-700">{emergencyResult.patient?.blood_group || 'Unknown'}</span></div>
                  <div><span className="font-bold text-slate-500">Emergency Contact:</span> {emergencyResult.patient?.emergency_contact || 'Not set'}</div>
                  <div><span className="font-bold text-slate-500">Phone:</span> {emergencyResult.patient?.emergency_phone || 'Not set'}</div>
                </div>
                <div>
                  <h4 className="text-xs font-bold uppercase text-red-600 mb-1">Allergies</h4>
                  <ul className="text-xs space-y-1">
                    {emergencyResult.allergies?.length ? emergencyResult.allergies.map((a, i) => (
                      <li key={i} className="bg-red-50 px-2.5 py-1.5 rounded-lg">{a.allergen} ({a.severity || 'unknown'})</li>
                    )) : <li className="text-slate-400">No recorded allergies</li>}
                  </ul>
                </div>
                <div>
                  <h4 className="text-xs font-bold uppercase text-slate-600 mb-1">Active Medications</h4>
                  <ul className="text-xs space-y-1">
                    {emergencyResult.active_medications?.length ? emergencyResult.active_medications.map((m, i) => (
                      <li key={i} className="bg-slate-50 px-2.5 py-1.5 rounded-lg">{m.medication_name} {m.dosage ? `— ${m.dosage}` : ''}</li>
                    )) : <li className="text-slate-400">No active medications</li>}
                  </ul>
                </div>
                <div>
                  <h4 className="text-xs font-bold uppercase text-slate-600 mb-1">Major Conditions</h4>
                  <ul className="text-xs space-y-1">
                    {emergencyResult.major_conditions?.length ? emergencyResult.major_conditions.map((c, i) => (
                      <li key={i} className="bg-slate-50 px-2.5 py-1.5 rounded-lg">{c.description}</li>
                    )) : <li className="text-slate-400">No recorded conditions</li>}
                  </ul>
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Import FHIR R4 Bundle Modal */}
      {importModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 backdrop-blur-xs p-4">
          <div className="bg-white rounded-2xl shadow-2xl max-w-lg w-full p-6 space-y-4 border border-slate-200">
            <div className="flex items-center justify-between border-b border-slate-100 pb-3">
              <h3 className="font-bold text-lg text-slate-800">Import Cross-Hospital FHIR R4 Bundle</h3>
              <button onClick={() => setImportModal(false)} className="text-slate-400 hover:text-slate-600"><X className="w-5 h-5" /></button>
            </div>
            {!importResult ? (
              <form onSubmit={handleFhirImport} className="space-y-3">
                <p className="text-xs text-slate-500">Paste a FHIR R4 Bundle JSON exported from another MediLink hospital to import Patient, Encounters, Conditions, Observations, MedicationRequests, and Allergies.</p>
                {importError && <div className="p-2.5 text-xs bg-red-50 text-red-700 rounded-lg border border-red-200">{importError}</div>}
                <textarea
                  required
                  rows={8}
                  value={importJson}
                  onChange={(e) => setImportJson(e.target.value)}
                  placeholder='{"resourceType": "Bundle", "type": "collection", "entry": [...]}'
                  className="w-full px-3 py-2 text-xs font-mono border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-teal-500"
                />
                <div className="flex justify-end gap-2">
                  <button type="button" onClick={() => setImportModal(false)} className="px-4 py-2 text-xs font-bold text-slate-600 hover:bg-slate-100 rounded-xl">Cancel</button>
                  <button type="submit" disabled={importLoading} className="px-4 py-2 text-xs font-bold bg-teal-600 text-white hover:bg-teal-700 rounded-xl disabled:opacity-50">
                    {importLoading ? 'Importing...' : 'Import FHIR Bundle'}
                  </button>
                </div>
              </form>
            ) : (
              <div className="space-y-3 text-xs">
                <div className="p-3 bg-emerald-50 border border-emerald-200 rounded-xl text-emerald-800 font-semibold">
                  Imported {importResult.patient_name} successfully!
                </div>
                <pre className="bg-slate-50 p-3 rounded-xl overflow-x-auto">{JSON.stringify(importResult.imported_counts, null, 2)}</pre>
                <div className="flex justify-end">
                  <button onClick={() => setImportModal(false)} className="px-4 py-2 text-xs font-bold bg-slate-800 text-white rounded-xl">Done</button>
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
