import React, { useState, useEffect, useCallback } from 'react';
import axios from 'axios';
import { 
  LayoutDashboard, Users, Activity, Settings, 
  Search, Bell, Menu, ArrowUpRight, ArrowDownRight, 
  MoreVertical, Clipboard, Hospital,
  Filter, Calendar, X, Download, User, Database, RefreshCw,
  ChevronLeft, ChevronRight, Eye, Edit, Trash2, MapPin,
  AlertCircle, Package, HeartPulse, Clock, Thermometer, Droplets,
  ArrowLeft, FileText, TrendingUp, Pill, Link as LinkIcon, Phone, Home,
  Glasses, Stethoscope, Syringe, FilePlus, ChevronDown
} from 'lucide-react';
import { 
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, 
  LineChart, Line, Cell, PieChart, Pie, Legend, AreaChart, Area,
  RadialBarChart, RadialBar, PolarAngleAxis, Treemap
} from 'recharts';

const API_BASE_URL = 'http://localhost:8001/api';
const COLORS = ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899', '#06b6d4', '#f97316', '#64748b', '#0ea5e9'];

export default function Dashboard() {
  const [activeTab, setActiveTab] = useState('Overview');
  const [isLoading, setIsLoading] = useState(true);
  
  // Filters
  const [camps, setCamps] = useState([]);
  const [selectedCamp, setSelectedCamp] = useState('');
  const [diagnosisFilter, setDiagnosisFilter] = useState('');
  
  // Data
  const [summary, setSummary] = useState({ 
    total_patients: 0, total_encounters: 0, total_diagnoses: 0, total_camps: 0,
    avg_age: 0, critical_cases: 0, total_stock: 0, recent_registrations: 0,
    avg_spo2: '0', avg_temp: '0'
  });
  const [ageData, setAgeData] = useState([]);
  const [genderData, setGenderData] = useState([]);
  const [bloodGroupData, setBloodGroupData] = useState([]);
  const [patientTrends, setPatientTrends] = useState([]);
  const [topDiagnoses, setTopDiagnoses] = useState([]);
  
  // Detailed Views State
  const [patientsList, setPatientsList] = useState([]);
  const [totalPatients, setTotalPatients] = useState(0);
  const [currentPage, setCurrentPage] = useState(1);
  const [patientsSearch, setPatientsSearch] = useState('');
  const [selectedPatientId, setSelectedPatientId] = useState(null);

  const fetchData = useCallback(async () => {
    setIsLoading(true);
    const params = {
      camp_id: selectedCamp || undefined,
    };

    const safeFetch = async (url, setter, defaultVal = []) => {
      try {
        const res = await axios.get(url, { params });
        setter(res.data);
      } catch (err) {
        console.error(`Error fetching ${url}:`, err);
        if (defaultVal !== undefined) setter(defaultVal);
      }
    };

    if (activeTab === 'Overview') {
      await Promise.all([
        safeFetch(`${API_BASE_URL}/dashboard/summary`, setSummary, summary),
        safeFetch(`${API_BASE_URL}/dashboard/age-distribution`, setAgeData),
        safeFetch(`${API_BASE_URL}/dashboard/gender-distribution`, setGenderData),
        safeFetch(`${API_BASE_URL}/dashboard/patient-trends`, setPatientTrends),
        safeFetch(`${API_BASE_URL}/dashboard/top-diagnoses`, (data) => {
            setTopDiagnoses((data || []).map(d => ({ name: d.Diagnosis, size: d.Count })));
        }),
        safeFetch(`${API_BASE_URL}/dashboard/blood-group-distribution`, setBloodGroupData)
      ]);
    } else if (activeTab === 'Patients') {
      try {
        const res = await axios.get(`${API_BASE_URL}/dashboard/patients`, { 
          params: { 
            page: currentPage, 
            camp_id: selectedCamp || undefined, 
            search: patientsSearch || undefined,
            diagnosis: diagnosisFilter || undefined
          } 
        });
        setPatientsList(res.data.data);
        setTotalPatients(res.data.total);
      } catch (err) {
        console.error("Error fetching patients list:", err);
      }
    }
    
    safeFetch(`${API_BASE_URL}/dashboard/camps`, setCamps);
    setIsLoading(false);
  }, [activeTab, selectedCamp, currentPage, patientsSearch, summary, diagnosisFilter]);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  return (
    <div className="flex h-screen overflow-hidden bg-slate-50 text-slate-900 font-sans">
      
      {/* SIDEBAR */}
      <aside className="hidden w-64 flex-col bg-slate-900 text-slate-300 lg:flex shadow-xl z-20">
        <div className="flex h-20 items-center gap-3 px-8 border-b border-slate-800/50">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-brand-500 text-white shadow-lg">
            <Activity size={24} />
          </div>
          <span className="text-xl font-bold tracking-tight text-white">GHOPE</span>
        </div>

        <nav className="flex-1 space-y-1 px-4 py-8 overflow-y-auto">
          <p className="px-4 text-[10px] font-bold uppercase tracking-widest text-slate-500 mb-4">Menu</p>
          <NavItem 
            icon={<LayoutDashboard size={20} />} 
            label="Overview" 
            active={activeTab === 'Overview'} 
            onClick={() => { setActiveTab('Overview'); setSelectedPatientId(null); }} 
          />
          <NavItem 
            icon={<Users size={20} />} 
            label="Patients" 
            active={activeTab === 'Patients'} 
            onClick={() => { setActiveTab('Patients'); setSelectedPatientId(null); }} 
          />
          <NavItem 
            icon={<Hospital size={20} />} 
            label="Health Camps" 
            active={activeTab === 'Camps'} 
            onClick={() => { setActiveTab('Camps'); setSelectedPatientId(null); }} 
          />
        </nav>

        <div className="p-6 border-t border-slate-800/50 bg-slate-900/50">
          <div className="flex items-center gap-4">
            <div className="h-10 w-10 rounded-full bg-brand-600 flex items-center justify-center text-white font-bold">AD</div>
            <div className="flex flex-col">
              <span className="text-sm font-medium text-white">Admin User</span>
              <span className="text-[10px] text-slate-500 uppercase font-bold tracking-tighter">Connected</span>
            </div>
          </div>
        </div>
      </aside>

      {/* MAIN CONTENT */}
      <main className="flex-1 flex flex-col h-full relative overflow-y-auto w-full">
        
        {/* HEADER */}
        <header className="sticky top-0 z-30 flex h-20 items-center justify-between border-b border-slate-200 bg-white/90 px-8 backdrop-blur-md">
          <div className="flex items-center gap-4">
             {selectedPatientId && (
               <button onClick={() => setSelectedPatientId(null)} className="p-2 hover:bg-slate-100 rounded-full transition-colors text-slate-500">
                 <ArrowLeft size={20} />
               </button>
             )}
             <h2 className="text-xl font-bold text-slate-800">
               {selectedPatientId ? 'Clinical Profile' : activeTab}
             </h2>
          </div>
          
          <div className="flex items-center gap-4">
            {!selectedPatientId && (
              <div className="hidden md:flex items-center gap-2 bg-slate-100 px-3 py-2 rounded-xl border border-slate-200">
                <Filter size={16} className="text-slate-400" />
                <select 
                  className="bg-transparent text-sm font-medium outline-none cursor-pointer"
                  value={selectedCamp}
                  onChange={(e) => setSelectedCamp(e.target.value)}
                >
                  <option value="">All Locations</option>
                  {camps.map(c => <option key={c.Id} value={c.Id}>{c.CampName}</option>)}
                </select>
              </div>
            )}
            
            <button onClick={fetchData} className="p-2 text-slate-400 hover:text-brand-500 transition-all rounded-full hover:bg-slate-100">
              <RefreshCw size={20} className={isLoading ? 'animate-spin' : ''} />
            </button>
          </div>
        </header>

        <div className="flex-1 p-8">
          {selectedPatientId ? (
            <PatientDetailView patientId={selectedPatientId} onBack={() => setSelectedPatientId(null)} />
          ) : (
            <>
              {activeTab === 'Overview' && <OverviewTab summary={summary} patientTrends={patientTrends} genderData={genderData} ageData={ageData} bloodGroupData={bloodGroupData} topDiagnoses={topDiagnoses} isLoading={isLoading} setActiveTab={setActiveTab} setDiagnosisFilter={setDiagnosisFilter} />}
              {activeTab === 'Patients' && <PatientsTab list={patientsList} total={totalPatients} currentPage={currentPage} setCurrentPage={setCurrentPage} search={patientsSearch} setSearch={setPatientsSearch} isLoading={isLoading} onSelectPatient={setSelectedPatientId} diagnosisFilter={diagnosisFilter} setDiagnosisFilter={setDiagnosisFilter} />}
              {activeTab === 'Camps' && <CampsTab camps={camps} isLoading={isLoading} setActiveTab={setActiveTab} setSelectedCamp={setSelectedCamp} />}
            </>
          )}
        </div>
      </main>
    </div>
  );
}

/* --- TABS --- */

function OverviewTab({ summary, patientTrends, genderData, ageData, bloodGroupData, topDiagnoses, isLoading, setActiveTab, setDiagnosisFilter }) {
  const processedGenderData = (genderData || []).map((item) => {
    let color = '#94a3b8';
    if (item.Gender === 'Male') color = '#3b82f6';
    if (item.Gender === 'Female') color = '#ec4899';
    return { name: item.Gender, Count: item.Count, fill: color };
  });

  return (
    <div className="space-y-8 animate-in fade-in duration-500">
      
      {/* Metrics Row */}
      <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard title="Total Patients" value={summary.total_patients} icon={<Users size={20}/>} trend="Registered" color="blue" onClick={() => setActiveTab('Patients')} />
        <StatCard title="Critical Cases" value={summary.critical_cases} icon={<AlertCircle size={20}/>} trend="Needs Attention" color="rose" onClick={() => setActiveTab('Patients')} />
        <StatCard title="Oxygen (Avg)" value={summary.avg_spo2 + '%'} icon={<Droplets size={20}/>} trend="SpO2 Level" color="teal" />
        <StatCard title="Body Temp" value={summary.avg_temp + '°C'} icon={<Thermometer size={20}/>} trend="Average" color="amber" />
      </div>

      <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard title="Patient Visits" value={summary.total_encounters} icon={<Activity size={20}/>} trend="Full History" color="emerald" onClick={() => setActiveTab('Patients')} />
        <StatCard title="New (7 Days)" value={summary.recent_registrations} icon={<Clock size={20}/>} trend="Recent" color="indigo" onClick={() => setActiveTab('Patients')} />
        <StatCard title="Diagnoses" value={summary.total_diagnoses} icon={<Clipboard size={20}/>} trend="Medical Records" color="orange" onClick={() => setActiveTab('Patients')} />
        <StatCard title="Medication" value={summary.total_stock} icon={<Package size={20}/>} trend="In Stock" color="blue" />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div className="lg:col-span-2 rounded-3xl border border-slate-200 bg-white p-8 shadow-sm">
          <h3 className="text-xl font-bold mb-6">Patient Registration Flow</h3>
          <div className="h-80 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={patientTrends}>
                <defs>
                  <linearGradient id="colorTrend" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.1}/>
                    <stop offset="95%" stopColor="#3b82f6" stopOpacity={0}/>
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
                <XAxis dataKey="Date" axisLine={false} tickLine={false} tick={{fontSize: 11, fill: '#94a3b8'}} />
                <YAxis axisLine={false} tickLine={false} tick={{fontSize: 11, fill: '#94a3b8'}} />
                <Tooltip />
                <Area type="monotone" dataKey="PatientCount" stroke="#3b82f6" strokeWidth={3} fill="url(#colorTrend)" isAnimationActive={true} />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>
        
        <div className="rounded-3xl border border-slate-200 bg-white p-8 shadow-sm flex flex-col">
          <h3 className="text-xl font-bold mb-2">Gender Demographics</h3>
          <div className="flex-1 min-h-[300px] w-full">
            {processedGenderData.length > 0 ? (
              <ResponsiveContainer width="100%" height="100%">
                <RadialBarChart cx="50%" cy="50%" innerRadius="30%" outerRadius="100%" barSize={32} data={processedGenderData} startAngle={90} endAngle={450}>
                  <RadialBar minAngle={15} label={{ position: 'insideStart', fill: '#fff', fontSize: 12, fontWeight: '900' }} background clockWise dataKey="Count" isAnimationActive={false} />
                  <Legend iconSize={10} layout="horizontal" verticalAlign="bottom" align="center" />
                  <Tooltip content={<CustomTooltip unit="Patients" />} />
                </RadialBarChart>
              </ResponsiveContainer>
            ) : <div className="h-full flex items-center justify-center text-slate-400 text-xs font-bold uppercase">No Data</div>}
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div className="lg:col-span-1 rounded-3xl border border-slate-200 bg-white p-8 shadow-sm">
          <div className="mb-8">
             <h3 className="text-xl font-bold">Age Distribution</h3>
             <p className="text-xs text-slate-400 font-medium">Demographic split by age range</p>
          </div>
          <div className="h-[400px] w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={ageData} layout="vertical" margin={{ left: -20, right: 30 }}>
                <XAxis type="number" hide />
                <YAxis dataKey="AgeGroup" type="category" axisLine={false} tickLine={false} tick={{fontSize: 12, fontWeight: '500', fill: '#64748b'}} width={80} />
                <Tooltip cursor={{fill: '#f8fafc'}} content={<CustomTooltip unit="Patients" />} />
                <Bar dataKey="Count" radius={[0, 20, 20, 0]} barSize={24}>
                  {ageData.map((entry, index) => <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />)}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
        
        <div className="lg:col-span-2 rounded-3xl border border-slate-200 bg-white p-8 shadow-sm relative overflow-hidden group">
          <div className="flex items-center justify-between mb-8">
            <div>
              <h3 className="text-xl font-bold">Most Common Conditions</h3>
              <p className="text-xs text-slate-400 font-medium">Relative diagnostic frequency patterns</p>
            </div>
            <div className="flex items-center gap-2 bg-emerald-50 px-3 py-1.5 rounded-xl">
               <div className="h-2 w-2 rounded-full bg-emerald-500 animate-pulse"></div>
               <span className="text-[10px] font-black text-emerald-600 uppercase tracking-widest">Live Analysis</span>
            </div>
          </div>
          <div className="h-[400px] w-full">
             {topDiagnoses.length > 0 ? (
               <ResponsiveContainer width="100%" height="100%">
                  <Treemap
                    data={topDiagnoses}
                    dataKey="size"
                    aspectRatio={4 / 3}
                    stroke="#fff"
                    fill="#3b82f6"
                    isAnimationActive={true}
                    content={<CustomTreemapContent setFilter={setDiagnosisFilter} setTab={setActiveTab} />}
                  >
                    <Tooltip content={<CustomTooltip unit="Cases" />} />
                  </Treemap>
               </ResponsiveContainer>
             ) : <div className="h-full flex items-center justify-center text-slate-300 italic">Assembling diagnostic patterns...</div>}
          </div>
        </div>
      </div>
    </div>
  );
}

const CustomTreemapContent = (props) => {
  const { x, y, width, height, index, name, size, setFilter, setTab } = props;
  const color = COLORS[index % COLORS.length];

  return (
    <g 
      onClick={() => { setFilter(name); setTab('Patients'); }}
      className="cursor-pointer group"
    >
      <rect
        x={x}
        y={y}
        width={width}
        height={height}
        className="transition-all duration-300 hover:opacity-80"
        style={{
          fill: color,
          stroke: '#fff',
          strokeWidth: 2,
          rx: 12, ry: 12
        }}
      />
      {width > 70 && height > 40 && (
        <text
          x={x + width / 2}
          y={y + height / 2 - 4}
          textAnchor="middle"
          fill="#fff"
          fontSize={11}
          fontWeight="500"
          textRendering="geometricPrecision"
          className="uppercase pointer-events-none"
          style={{ letterSpacing: '0.025em' }}
        >
          {name}
        </text>
      )}
      {width > 70 && height > 60 && (
        <text
          x={x + width / 2}
          y={y + height / 2 + 16}
          textAnchor="middle"
          fill="#fff"
          fillOpacity={0.8}
          fontSize={14}
          fontWeight="400"
          textRendering="geometricPrecision"
          className="pointer-events-none"
        >
          {size}
        </text>
      )}
    </g>
  );
};

function PatientsTab({ list, total, currentPage, setCurrentPage, search, setSearch, isLoading, onSelectPatient, diagnosisFilter, setDiagnosisFilter }) {
  return (
    <div className="space-y-6 animate-in slide-in-from-bottom-4 duration-500">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-4">
          <div className="relative w-96">
            <Search className="absolute left-3 top-2.5 text-slate-400" size={18} />
            <input 
              type="text" 
              placeholder="Search name, ID or phone..." 
              className="w-full pl-10 pr-4 py-2 bg-white border border-slate-200 rounded-xl outline-none focus:ring-2 focus:ring-brand-500 transition-all shadow-sm"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>
          {diagnosisFilter && (
            <div className="flex items-center gap-2 bg-brand-50 text-brand-600 px-4 py-2 rounded-xl border border-brand-100 animate-in zoom-in-95">
               <span className="text-sm font-bold uppercase tracking-tight">Condition: {diagnosisFilter}</span>
               <button onClick={() => setDiagnosisFilter('')} className="hover:bg-brand-200 p-0.5 rounded-full transition-colors"><X size={14}/></button>
            </div>
          )}
        </div>
        <div className="flex items-center gap-4">
          <button onClick={() => setCurrentPage(p => Math.max(1, p-1))} className="p-2 border border-slate-200 rounded-lg hover:bg-slate-100 disabled:opacity-50" disabled={currentPage === 1}><ChevronLeft size={18} /></button>
          <span className="text-sm font-bold">Page {currentPage}</span>
          <button onClick={() => setCurrentPage(p => p+1)} className="p-2 border border-slate-200 rounded-lg hover:bg-slate-100 disabled:opacity-50" disabled={list.length < 20}><ChevronRight size={18} /></button>
          <span className="text-sm text-slate-400">Total: {total}</span>
        </div>
      </div>

      <div className="bg-white rounded-3xl border border-slate-200 shadow-sm overflow-hidden">
        <table className="w-full text-left">
          <thead className="bg-slate-50 border-b border-slate-100">
            <tr>
              <th className="px-6 py-4 text-xs font-bold uppercase text-slate-500">Name</th>
              <th className="px-6 py-4 text-xs font-bold uppercase text-slate-500">Phone</th>
              <th className="px-6 py-4 text-xs font-bold uppercase text-slate-500">ID Code</th>
              <th className="px-6 py-4 text-xs font-bold uppercase text-slate-500">Gender</th>
              <th className="px-6 py-4 text-xs font-bold uppercase text-slate-500">Age</th>
              <th className="px-6 py-4 text-xs font-bold uppercase text-slate-500 text-right">Location</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-50">
            {list.map((p, i) => (
              <tr key={i} className="hover:bg-brand-50/50 transition-colors group cursor-pointer" onClick={() => onSelectPatient(p.Id)}>
                <td className="px-6 py-4"><span className="font-bold text-slate-900 group-hover:text-brand-600 transition-colors">{p.FirstName} {p.LastName}</span></td>
                <td className="px-6 py-4"><span className="text-sm text-slate-500 font-medium">{p.Phone || '—'}</span></td>
                <td className="px-6 py-4 text-xs text-slate-500 font-mono tracking-tighter">{p.PatientCode}</td>
                <td className="px-6 py-4 text-sm text-slate-600 font-medium">{p.Gender}</td>
                <td className="px-6 py-4 text-sm text-slate-600 font-medium">{p.Age}y</td>
                <td className="px-6 py-4 text-sm text-slate-500 text-right font-medium">{p.CampName}</td>
              </tr>
            ))}
          </tbody>
        </table>
        {list.length === 0 && !isLoading && (
          <div className="py-20 text-center">
            <Users size={40} className="mx-auto text-slate-200 mb-3" />
            <p className="text-slate-400 font-bold uppercase text-xs">No patients found</p>
          </div>
        )}
      </div>
    </div>
  );
}

function PatientDetailView({ patientId, onBack }) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const loadDetails = async () => {
      try {
        setLoading(true);
        const res = await axios.get(`${API_BASE_URL}/dashboard/patient-details/${patientId}`);
        if (res.data) setData(res.data);
        else setError("No data received from server");
      } catch (err) {
        console.error("Error loading patient details:", err);
        setError(err.message || "Failed to load patient records");
      } finally {
        setLoading(false);
      }
    };
    if (patientId) loadDetails();
  }, [patientId]);

  if (loading) return (
    <div className="h-96 flex flex-col items-center justify-center gap-4">
      <RefreshCw className="animate-spin text-brand-500" size={40} />
      <p className="text-slate-400 font-medium">Assembling medical history...</p>
    </div>
  );

  if (error || !data || !data.info) return (
    <div className="bg-white rounded-3xl p-12 text-center border border-slate-200 shadow-sm">
       <AlertCircle size={48} className="mx-auto text-rose-500 mb-4" />
       <h3 className="text-xl font-bold text-slate-900">Record Unavailable</h3>
       <button onClick={onBack} className="px-6 py-2 bg-slate-900 text-white rounded-xl font-bold mt-6">Go Back</button>
    </div>
  );

  const observationTypes = [...new Set((data.vitals || []).map(v => v.ObservationType).filter(t => t))];
  
  return (
    <div className="space-y-8 animate-in slide-in-from-right-8 duration-500 pb-20">
      <div className="bg-white rounded-3xl border border-slate-200 p-8 shadow-sm flex flex-col md:flex-row justify-between items-start md:items-center gap-6">
        <div className="flex items-center gap-6">
           <div className="h-24 w-24 rounded-2xl bg-brand-500 flex items-center justify-center text-white text-4xl font-black shadow-lg shadow-brand-500/30">
             {data.info.name ? data.info.name.split(' ').map(n => n[0]).join('') : 'P'}
           </div>
           <div>
             <h3 className="text-3xl font-black text-slate-900 tracking-tight">{data.info.name}</h3>
             <div className="grid grid-cols-2 md:grid-cols-5 gap-4 mt-4">
               <InfoMetric icon={<User size={16}/>} label={data.info.gender || 'Unknown'} color="brand" />
               <InfoMetric icon={<Clock size={16}/>} label={`${data.info.age || 0}y`} color="amber" />
               <InfoMetric icon={<Droplets size={16}/>} label={data.info.bloodGroup} color="rose" />
               <InfoMetric icon={<Database size={16}/>} label={data.info.code} color="indigo" />
               <InfoMetric icon={<Phone size={16}/>} label={data.info.phone || 'N/A'} color="emerald" />
             </div>
           </div>
        </div>
        <button className="px-6 py-3 bg-slate-900 text-white rounded-2xl font-bold shadow-lg hover:bg-slate-800 transition-all flex items-center gap-2">
           <Download size={18} /> Export Records
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div className="lg:col-span-2 space-y-8">
          <div className="bg-white rounded-3xl border border-slate-200 p-8 shadow-sm">
             <div className="flex items-center justify-between mb-8">
                <h4 className="text-xl font-black text-slate-800 uppercase tracking-tighter flex items-center gap-2"><Stethoscope className="text-brand-500" size={24} />Medical Timeline</h4>
             </div>
             {data.encounters.length > 0 ? (
               <div className="space-y-8 relative before:absolute before:left-[11px] before:top-2 before:bottom-2 before:w-0.5 before:bg-slate-100">
                  {data.encounters.map((e, i) => (
                    <div key={i} className="relative pl-10">
                       <div className="absolute left-0 top-1.5 h-6 w-6 rounded-full bg-white border-4 border-brand-500 z-10 flex items-center justify-center"><div className="h-1.5 w-1.5 rounded-full bg-brand-500"></div></div>
                       <div className="flex flex-col">
                          <span className="text-xs font-black text-slate-400 uppercase tracking-widest mb-1">{new Date(e.EncounterDateUtc).toLocaleDateString(undefined, {month:'long', day:'numeric', year:'numeric'})}</span>
                          <h5 className="text-lg font-bold text-slate-900">{e.ChiefComplaint || "Routine Visit"}</h5>
                          <div className="flex gap-3 mt-3">
                             {data.vitals.filter(v => v.EncounterDateUtc === e.EncounterDateUtc).slice(0, 3).map((v, vi) => (
                               <span key={vi} className="px-2 py-1 bg-slate-50 border border-slate-100 rounded-lg text-[10px] font-bold text-slate-500">{v.ObservationType}: {v.ValueNumeric}</span>
                             ))}
                          </div>
                       </div>
                    </div>
                  ))}
               </div>
             ) : <EmptySection icon={<Clock size={32}/>} text="No visit timeline found" />}
          </div>

          <div className="space-y-6">
            <h4 className="text-xl font-black text-slate-800 uppercase tracking-tighter px-2 flex items-center gap-2"><TrendingUp className="text-brand-500" size={24} />Analytics</h4>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {observationTypes.map(type => {
                const typeData = data.vitals.filter(v => v.ObservationType === type).map(v => ({ date: new Date(v.EncounterDateUtc).toLocaleDateString(), val: parseFloat(v.ValueNumeric) })).reverse();
                return (
                  <div key={type} className="bg-white rounded-3xl border border-slate-200 p-6 shadow-sm">
                    <div className="flex justify-between items-center mb-6">
                      <h4 className="text-sm font-black text-slate-400 uppercase tracking-widest">{type}</h4>
                      <span className="text-xl font-black text-brand-500">{typeData[typeData.length-1]?.val}</span>
                    </div>
                    <div className="h-32 w-full">
                      <ResponsiveContainer width="100%" height="100%"><LineChart data={typeData}><Line type="monotone" dataKey="val" stroke="#3b82f6" strokeWidth={3} dot={false} /><Tooltip content={<CustomTooltip />} /></LineChart></ResponsiveContainer>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        </div>

        <div className="space-y-8">
          <div className="bg-white rounded-3xl border border-slate-200 p-8 shadow-sm">
             <h4 className="text-lg font-bold text-slate-900 mb-6 flex items-center gap-2"><Pill className="text-brand-500" size={20} />Prescriptions</h4>
             {data.medications.length > 0 ? (
               <div className="space-y-4">
                  {data.medications.map((m, i) => (
                    <div key={i} className="p-4 bg-slate-50 rounded-2xl border border-slate-100">
                       <h5 className="text-xs font-black text-slate-900 uppercase">{m.MedicineName}</h5>
                       <p className="text-[10px] font-bold text-slate-500 mt-1">{m.Dosage} • {m.Frequency}</p>
                    </div>
                  ))}
               </div>
             ) : <EmptySection icon={<Pill size={24}/>} text="No Medications" />}
          </div>
          <div className="bg-brand-500 rounded-3xl p-8 text-white shadow-xl relative overflow-hidden">
             <div className="absolute -right-4 -bottom-4 opacity-20"><FilePlus size={120} /></div>
             <h4 className="text-lg font-black uppercase tracking-tighter mb-2">Sync Status</h4>
             <p className="text-brand-100 text-xs font-bold leading-relaxed mb-6">Real-time clinical synchronization is active.</p>
             <button className="w-full py-3 bg-white text-brand-600 rounded-xl text-xs font-black uppercase tracking-widest shadow-lg">Update Status</button>
          </div>
        </div>
      </div>
    </div>
  );
}

/* --- HELPERS --- */

function InfoMetric({ icon, label, color }) {
  const colors = { brand: 'text-brand-500 bg-brand-50', rose: 'text-rose-500 bg-rose-50', indigo: 'text-indigo-500 bg-indigo-50', emerald: 'text-emerald-500 bg-emerald-50', amber: 'text-amber-500 bg-amber-50' };
  return (
    <div className={`flex items-center gap-2 px-3 py-2 rounded-xl ${colors[color]}`}>{icon}<span className="text-xs font-black uppercase truncate">{label}</span></div>
  );
}

function EyeMetric({ label, val }) {
  return (<div className="flex flex-col"><span className="text-[8px] font-black text-slate-400 uppercase mb-1">{label}</span><span className="text-xs font-bold text-brand-600">{val || 'N/A'}</span></div>);
}

function EmptySection({ icon, text }) {
  return (<div className="text-center py-10 bg-slate-50/50 rounded-3xl border border-dashed border-slate-200"><div className="text-slate-200 mb-2 flex justify-center">{icon}</div><p className="text-[10px] text-slate-400 font-black uppercase tracking-widest">{text}</p></div>);
}

function NavItem({ icon, label, active, onClick }) {
  return (<button onClick={onClick} className={`w-full flex items-center gap-3 px-4 py-3.5 rounded-2xl transition-all group ${active ? 'bg-brand-500 text-white shadow-lg' : 'hover:bg-slate-800 hover:text-white'}`}>{icon}<span className="font-bold text-sm">{label}</span></button>);
}

function StatCard({ title, value, icon, trend, color, onClick }) {
  const colorMap = { blue: 'bg-blue-50 text-blue-600 ring-blue-100', emerald: 'bg-emerald-50 text-emerald-600 ring-emerald-100', rose: 'bg-rose-50 text-rose-600 ring-rose-100', amber: 'bg-amber-50 text-amber-600 ring-amber-100', indigo: 'bg-indigo-50 text-indigo-600 ring-indigo-100', orange: 'bg-orange-50 text-orange-600 ring-orange-100', teal: 'bg-teal-50 text-teal-600 ring-teal-100' };
  return (
    <div onClick={onClick} className="flex flex-col gap-6 rounded-3xl border border-slate-200 bg-white p-7 shadow-sm hover:shadow-xl transition-all cursor-pointer"><div className="flex items-center justify-between"><div className={`p-3 rounded-2xl ring-1 ${colorMap[color]}`}>{icon}</div><div className="text-[10px] font-black uppercase text-slate-400">{trend}</div></div><div><div className="text-3xl font-black text-slate-900 mb-1">{value}</div><h3 className="text-xs font-bold text-slate-500 uppercase">{title}</h3></div></div>
  );
}

function CustomTooltip({ active, payload, unit = "" }) {
  if (active && payload && payload.length) {
    return (<div className="bg-white p-4 rounded-2xl shadow-xl border border-slate-100"><p className="text-lg font-black text-brand-600">{payload[0].value} <span className="text-[10px] font-bold text-slate-400 uppercase ml-1">{unit}</span></p></div>);
  }
  return null;
}

function CampsTab({ camps, setActiveTab, setSelectedCamp }) {
  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8 animate-in zoom-in-95">
      {camps.map((c, i) => (
        <div key={i} className="bg-white rounded-3xl border border-slate-200 p-8 shadow-sm hover:shadow-xl cursor-pointer" onClick={() => { setSelectedCamp(c.Id); setActiveTab('Overview'); }}>
          <div className="flex justify-between items-start mb-6"><div className="p-4 bg-brand-50 text-brand-600 rounded-2xl group-hover:bg-brand-500"><Hospital size={24} /></div><span className="text-xs font-bold bg-emerald-100 text-emerald-700 px-3 py-1 rounded-full uppercase">Active</span></div>
          <h3 className="text-xl font-bold text-slate-900 mb-2">{c.CampName}</h3>
          <div className="flex items-center gap-2 text-sm text-slate-500 mb-6"><Calendar size={14} /><span>{c.StartDate} to {c.EndDate}</span></div>
          <div className="flex items-center justify-between border-t border-slate-100 pt-6"><div className="flex flex-col"><span className="text-[10px] font-bold text-slate-400 uppercase">Patients</span><span className="text-2xl font-bold text-slate-900">{c.PatientCount}</span></div><ChevronRight size={20} className="text-slate-300" /></div>
        </div>
      ))}
    </div>
  );
}
