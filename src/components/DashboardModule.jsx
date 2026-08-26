import React, { useState, useEffect } from 'react';
import { 
    Activity, Zap, Clock, Search, Cpu, HardDrive, Shield, Terminal, 
    Volume2, Sun, Lock, Power, RefreshCw, Trash2, FolderSync, Copy, 
    Check, Play, X, Battery, Wifi, Flame, Sparkles
} from 'lucide-react';

const DashboardModule = ({ socket, systemStats, onClose }) => {
    const [activeTab, setActiveTab] = useState('system'); // system, routines, reminders, search, robotics, clipboard
    
    // Reminders state
    const [reminders, setReminders] = useState([]);
    const [newReminderTitle, setNewReminderTitle] = useState('');
    const [newReminderMinutes, setNewReminderMinutes] = useState(15);
    
    // Search state
    const [searchQuery, setSearchQuery] = useState('');
    const [searchExt, setSearchExt] = useState('');
    const [searchResults, setSearchResults] = useState([]);
    const [isSearching, setIsSearching] = useState(false);
    
    // Robotics Studio state
    const [selectedBoard, setSelectedBoard] = useState('esp32');
    const [selectedComponents, setSelectedComponents] = useState(['oled', 'ultrasonic', 'wifi']);
    const [roboticsCode, setRoboticsCode] = useState('');
    const [isGeneratingRobotics, setIsGeneratingRobotics] = useState(false);
    
    // Clipboard state
    const [clipboardData, setClipboardData] = useState(null);
    const [copiedAlert, setCopiedAlert] = useState(false);

    // Volume & Brightness state
    const [volumeLevel, setVolumeLevel] = useState(50);
    const [brightnessLevel, setBrightnessLevel] = useState(80);

    useEffect(() => {
        if (!socket) return;

        socket.emit('get_reminders');
        socket.emit('get_clipboard');

        const handleReminders = (data) => setReminders(data || []);
        const handleClipboard = (data) => setClipboardData(data);
        const handleSearchResults = (data) => {
            setSearchResults(data || []);
            setIsSearching(false);
        };
        const handleRoboticsResult = (data) => {
            setRoboticsCode(data.code || '');
            setIsGeneratingRobotics(false);
        };

        socket.on('reminders_update', handleReminders);
        socket.on('clipboard_data', handleClipboard);
        socket.on('search_results', handleSearchResults);
        socket.on('robotics_code_result', handleRoboticsResult);

        return () => {
            socket.off('reminders_update', handleReminders);
            socket.off('clipboard_data', handleClipboard);
            socket.off('search_results', handleSearchResults);
            socket.off('robotics_code_result', handleRoboticsResult);
        };
    }, [socket]);

    const handleTriggerRoutine = (routineName) => {
        if (socket) {
            socket.emit('trigger_routine', { routine: routineName });
        }
    };

    const handleAddReminder = () => {
        if (!newReminderTitle.trim() || !socket) return;
        socket.emit('add_reminder', {
            title: newReminderTitle,
            minutes_from_now: parseInt(newReminderMinutes)
        });
        setNewReminderTitle('');
    };

    const handleCancelReminder = (id) => {
        if (socket) socket.emit('cancel_reminder', { id });
    };

    const handleSearch = () => {
        if (!searchQuery.trim() || !socket) return;
        setIsSearching(true);
        socket.emit('search_pc_files', { query: searchQuery, extension: searchExt });
    };

    const handleGenerateRobotics = () => {
        if (!socket) return;
        setIsGeneratingRobotics(true);
        socket.emit('generate_robotics', {
            board: selectedBoard,
            components: selectedComponents,
            description: "High performance autonomous robotics controller."
        });
    };

    const toggleComponent = (comp) => {
        setSelectedComponents(prev => 
            prev.includes(comp) ? prev.filter(c => c !== comp) : [...prev, comp]
        );
    };

    const handleCopyCode = () => {
        if (!roboticsCode) return;
        navigator.clipboard.writeText(roboticsCode);
        setCopiedAlert(true);
        setTimeout(() => setCopiedAlert(false), 2000);
    };

    const stats = systemStats || {
        cpu: 12, ram: 45, disk: 58, battery: 92, battery_plugged: true,
        gpu: "NVIDIA GeForce RTX", internet: true, timestamp: "LIVE"
    };

    return (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/70 backdrop-blur-md">
            <div className="relative w-full max-w-5xl h-[85vh] bg-slate-950/90 border border-cyan-500/40 rounded-3xl shadow-[0_0_50px_rgba(6,182,212,0.2)] flex flex-col overflow-hidden text-cyan-50 font-sans">
                
                {/* Top Header */}
                <div className="flex items-center justify-between px-6 py-4 border-b border-cyan-500/20 bg-slate-900/50">
                    <div className="flex items-center gap-3">
                        <div className="p-2 rounded-xl bg-cyan-500/10 border border-cyan-500/30 text-cyan-400">
                            <Sparkles size={20} className="animate-pulse" />
                        </div>
                        <div>
                            <h2 className="text-base font-bold tracking-widest uppercase text-cyan-300">
                                SAMRAT JARVIS Master Operations Hub
                            </h2>
                            <p className="text-xs text-cyan-500/70 font-mono">
                                30 Integrated Subsystems • Low-Latency Autonomous Control
                            </p>
                        </div>
                    </div>
                    <button 
                        onClick={onClose} 
                        className="p-2 rounded-xl hover:bg-rose-500/20 text-slate-400 hover:text-rose-400 border border-transparent hover:border-rose-500/30 transition-all"
                    >
                        <X size={20} />
                    </button>
                </div>

                {/* Navigation Bar */}
                <div className="flex px-6 py-2 border-b border-cyan-500/10 bg-slate-900/30 gap-2 overflow-x-auto scrollbar-hide">
                    {[
                        { id: 'system', label: 'System & Diagnostics', icon: Activity },
                        { id: 'routines', label: 'Automations & Modes', icon: Zap },
                        { id: 'reminders', label: 'Reminders & Timers', icon: Clock },
                        { id: 'search', label: 'Smart File Search', icon: Search },
                        { id: 'robotics', label: 'Robotics & Firmware', icon: Cpu },
                        { id: 'clipboard', label: 'Clipboard Intelligence', icon: Copy },
                    ].map(tab => {
                        const Icon = tab.icon;
                        const active = activeTab === tab.id;
                        return (
                            <button
                                key={tab.id}
                                onClick={() => setActiveTab(tab.id)}
                                className={`flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-semibold uppercase tracking-wider transition-all ${
                                    active 
                                        ? 'bg-cyan-500/20 border border-cyan-400/50 text-cyan-300 shadow-[0_0_15px_rgba(6,182,212,0.3)]' 
                                        : 'text-slate-400 hover:text-cyan-200 hover:bg-slate-800/40 border border-transparent'
                                }`}
                            >
                                <Icon size={16} />
                                {tab.label}
                            </button>
                        );
                    })}
                </div>

                {/* Main Content Area */}
                <div className="flex-1 p-6 overflow-y-auto scrollbar-hide">
                    
                    {/* TAB 1: System & Diagnostics */}
                    {activeTab === 'system' && (
                        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                            {/* Metrics Cards */}
                            <div className="p-4 rounded-2xl bg-slate-900/40 border border-cyan-500/20 flex flex-col justify-between">
                                <div className="flex justify-between items-center mb-2">
                                    <span className="text-xs text-slate-400 font-semibold uppercase">CPU Load</span>
                                    <span className="text-sm font-mono text-cyan-300 font-bold">{stats.cpu}%</span>
                                </div>
                                <div className="w-full bg-slate-800 h-2 rounded-full overflow-hidden">
                                    <div className="bg-cyan-400 h-full rounded-full transition-all duration-500" style={{ width: `${stats.cpu}%` }}></div>
                                </div>
                                <span className="text-[10px] text-cyan-500/60 mt-3 font-mono">Neural processing nominal</span>
                            </div>

                            <div className="p-4 rounded-2xl bg-slate-900/40 border border-cyan-500/20 flex flex-col justify-between">
                                <div className="flex justify-between items-center mb-2">
                                    <span className="text-xs text-slate-400 font-semibold uppercase">RAM Allocation</span>
                                    <span className="text-sm font-mono text-indigo-300 font-bold">{stats.ram}%</span>
                                </div>
                                <div className="w-full bg-slate-800 h-2 rounded-full overflow-hidden">
                                    <div className="bg-indigo-400 h-full rounded-full transition-all duration-500" style={{ width: `${stats.ram}%` }}></div>
                                </div>
                                <span className="text-[10px] text-indigo-400/60 mt-3 font-mono">Memory caches optimized</span>
                            </div>

                            <div className="p-4 rounded-2xl bg-slate-900/40 border border-cyan-500/20 flex flex-col justify-between">
                                <div className="flex justify-between items-center mb-2">
                                    <span className="text-xs text-slate-400 font-semibold uppercase">Storage Used</span>
                                    <span className="text-sm font-mono text-amber-300 font-bold">{stats.disk}%</span>
                                </div>
                                <div className="w-full bg-slate-800 h-2 rounded-full overflow-hidden">
                                    <div className="bg-amber-400 h-full rounded-full transition-all duration-500" style={{ width: `${stats.disk}%` }}></div>
                                </div>
                                <span className="text-[10px] text-amber-400/60 mt-3 font-mono">NVMe drives healthy</span>
                            </div>

                            {/* Controls & Power Grid */}
                            <div className="md:col-span-3 grid grid-cols-2 md:grid-cols-4 gap-4 mt-2">
                                <button
                                    onClick={() => socket && socket.emit('pc_action', { action: 'clean_temp' })}
                                    className="p-4 rounded-2xl bg-slate-900/60 border border-cyan-500/20 hover:border-cyan-400/50 hover:bg-cyan-500/10 flex flex-col items-center gap-2 text-center transition-all group"
                                >
                                    <Trash2 size={24} className="text-cyan-400 group-hover:scale-110 transition-transform" />
                                    <span className="text-xs font-bold text-cyan-100">Clean Junk & Temp</span>
                                    <span className="text-[10px] text-slate-400">Purges %TEMP% and cache</span>
                                </button>

                                <button
                                    onClick={() => socket && socket.emit('pc_action', { action: 'organize_downloads' })}
                                    className="p-4 rounded-2xl bg-slate-900/60 border border-cyan-500/20 hover:border-cyan-400/50 hover:bg-cyan-500/10 flex flex-col items-center gap-2 text-center transition-all group"
                                >
                                    <FolderSync size={24} className="text-cyan-400 group-hover:scale-110 transition-transform" />
                                    <span className="text-xs font-bold text-cyan-100">Organize Downloads</span>
                                    <span className="text-[10px] text-slate-400">Auto-sorts into category folders</span>
                                </button>

                                <button
                                    onClick={() => socket && socket.emit('pc_action', { action: 'lock' })}
                                    className="p-4 rounded-2xl bg-slate-900/60 border border-cyan-500/20 hover:border-cyan-400/50 hover:bg-cyan-500/10 flex flex-col items-center gap-2 text-center transition-all group"
                                >
                                    <Lock size={24} className="text-cyan-400 group-hover:scale-110 transition-transform" />
                                    <span className="text-xs font-bold text-cyan-100">Lock Workstation</span>
                                    <span className="text-[10px] text-slate-400">Secures screen immediately</span>
                                </button>

                                <button
                                    onClick={() => socket && socket.emit('emergency_stop')}
                                    className="p-4 rounded-2xl bg-rose-950/40 border border-rose-500/30 hover:border-rose-500 hover:bg-rose-900/30 flex flex-col items-center gap-2 text-center transition-all group"
                                >
                                    <Power size={24} className="text-rose-400 group-hover:scale-110 transition-transform" />
                                    <span className="text-xs font-bold text-rose-200">Emergency Stop</span>
                                    <span className="text-[10px] text-rose-400/70">Instantly halt all tasks</span>
                                </button>
                            </div>

                            {/* Sliders for Volume and Brightness */}
                            <div className="md:col-span-3 grid grid-cols-1 md:grid-cols-2 gap-4 mt-2 p-4 rounded-2xl bg-slate-900/40 border border-cyan-500/20">
                                <div>
                                    <div className="flex justify-between items-center mb-2">
                                        <span className="text-xs font-bold text-cyan-300 flex items-center gap-2">
                                            <Volume2 size={16} /> Master Audio Level
                                        </span>
                                        <span className="text-xs font-mono">{volumeLevel}%</span>
                                    </div>
                                    <input 
                                        type="range" min="0" max="100" value={volumeLevel}
                                        onChange={(e) => {
                                            const v = parseInt(e.target.value);
                                            setVolumeLevel(v);
                                            socket && socket.emit('pc_action', { action: 'set_volume', level: v });
                                        }}
                                        className="w-full accent-cyan-400"
                                    />
                                </div>

                                <div>
                                    <div className="flex justify-between items-center mb-2">
                                        <span className="text-xs font-bold text-cyan-300 flex items-center gap-2">
                                            <Sun size={16} /> Screen Brightness
                                        </span>
                                        <span className="text-xs font-mono">{brightnessLevel}%</span>
                                    </div>
                                    <input 
                                        type="range" min="0" max="100" value={brightnessLevel}
                                        onChange={(e) => {
                                            const b = parseInt(e.target.value);
                                            setBrightnessLevel(b);
                                            socket && socket.emit('pc_action', { action: 'set_brightness', level: b });
                                        }}
                                        className="w-full accent-cyan-400"
                                    />
                                </div>
                            </div>
                        </div>
                    )}

                    {/* TAB 2: Automations & Modes */}
                    {activeTab === 'routines' && (
                        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                            {[
                                { id: 'work', title: 'Work Mode', desc: 'Launches VS Code, Google Chrome, sets audio to 40%, and focuses workspace.', color: 'cyan' },
                                { id: 'robotics', title: 'Robotics Mode', desc: 'Launches Arduino IDE, VS Code, CAD engine, and initializes IoT sensors.', color: 'emerald' },
                                { id: 'gaming', title: 'Gaming Mode', desc: 'Opens Steam launcher and optimizes background resources for maximum FPS.', color: 'purple' },
                                { id: 'night', title: 'Night Routine', desc: 'Powers down smart lights, lowers system volume, and dims display.', color: 'indigo' },
                            ].map(routine => (
                                <div key={routine.id} className="p-5 rounded-2xl bg-slate-900/50 border border-cyan-500/20 flex flex-col justify-between hover:border-cyan-400/50 transition-all">
                                    <div>
                                        <h3 className="text-base font-bold text-cyan-200 mb-1">{routine.title}</h3>
                                        <p className="text-xs text-slate-400 leading-relaxed mb-4">{routine.desc}</p>
                                    </div>
                                    <button
                                        onClick={() => handleTriggerRoutine(routine.id)}
                                        className="w-full py-2.5 rounded-xl bg-cyan-500/20 hover:bg-cyan-500/30 border border-cyan-400/40 text-xs font-bold uppercase tracking-widest text-cyan-200 flex items-center justify-center gap-2 transition-all shadow-[0_0_15px_rgba(6,182,212,0.2)]"
                                    >
                                        <Play size={14} /> Engage {routine.title}
                                    </button>
                                </div>
                            ))}
                        </div>
                    )}

                    {/* TAB 3: Reminders & Timers */}
                    {activeTab === 'reminders' && (
                        <div className="space-y-6">
                            {/* Create Reminder Form */}
                            <div className="p-4 rounded-2xl bg-slate-900/50 border border-cyan-500/20 flex flex-col md:flex-row gap-3">
                                <input
                                    type="text"
                                    placeholder="Enter reminder title (e.g. 'Test 3D print progress')..."
                                    value={newReminderTitle}
                                    onChange={(e) => setNewReminderTitle(e.target.value)}
                                    className="flex-1 bg-black/40 border border-cyan-800/40 rounded-xl px-4 py-2 text-xs text-cyan-100 focus:outline-none focus:border-cyan-400"
                                />
                                <select
                                    value={newReminderMinutes}
                                    onChange={(e) => setNewReminderMinutes(e.target.value)}
                                    className="bg-black/40 border border-cyan-800/40 rounded-xl px-4 py-2 text-xs text-cyan-200 focus:outline-none"
                                >
                                    <option value={5}>In 5 Minutes</option>
                                    <option value={15}>In 15 Minutes</option>
                                    <option value={30}>In 30 Minutes</option>
                                    <option value={60}>In 1 Hour</option>
                                    <option value={120}>In 2 Hours</option>
                                </select>
                                <button
                                    onClick={handleAddReminder}
                                    className="px-6 py-2 rounded-xl bg-cyan-500/20 hover:bg-cyan-500/30 border border-cyan-400/40 text-xs font-bold uppercase text-cyan-200"
                                >
                                    Schedule
                                </button>
                            </div>

                            {/* Active Reminders List */}
                            <div className="space-y-2">
                                <h3 className="text-xs font-bold text-cyan-400 uppercase tracking-wider">Active Reminders ({reminders.length})</h3>
                                {reminders.length === 0 ? (
                                    <div className="p-8 text-center text-xs text-slate-500">No pending reminders scheduled.</div>
                                ) : (
                                    reminders.map(rem => (
                                        <div key={rem.id} className="p-3 rounded-xl bg-slate-900/40 border border-cyan-500/10 flex items-center justify-between">
                                            <div>
                                                <span className="text-sm font-semibold text-cyan-100">{rem.title}</span>
                                                <span className="text-xs text-cyan-500/60 font-mono ml-3">Due: {rem.formatted_time}</span>
                                            </div>
                                            <button 
                                                onClick={() => handleCancelReminder(rem.id)}
                                                className="text-xs text-rose-400 hover:text-rose-300 p-1"
                                            >
                                                <X size={16} />
                                            </button>
                                        </div>
                                    ))
                                )}
                            </div>
                        </div>
                    )}

                    {/* TAB 4: Smart PC Search */}
                    {activeTab === 'search' && (
                        <div className="space-y-4">
                            <div className="flex gap-2">
                                <input
                                    type="text"
                                    placeholder="Search entire PC for files, code, documents..."
                                    value={searchQuery}
                                    onChange={(e) => setSearchQuery(e.target.value)}
                                    onKeyDown={(e) => e.key === 'Enter' && handleSearch()}
                                    className="flex-1 bg-black/40 border border-cyan-800/40 rounded-xl px-4 py-2.5 text-xs text-cyan-100 focus:outline-none focus:border-cyan-400"
                                />
                                <input
                                    type="text"
                                    placeholder="Ext (e.g. pdf, ino)"
                                    value={searchExt}
                                    onChange={(e) => setSearchExt(e.target.value)}
                                    className="w-32 bg-black/40 border border-cyan-800/40 rounded-xl px-3 py-2.5 text-xs text-cyan-200 focus:outline-none"
                                />
                                <button
                                    onClick={handleSearch}
                                    disabled={isSearching}
                                    className="px-6 py-2.5 rounded-xl bg-cyan-500/20 hover:bg-cyan-500/30 border border-cyan-400/40 text-xs font-bold uppercase text-cyan-200"
                                >
                                    {isSearching ? 'Scanning...' : 'Search'}
                                </button>
                            </div>

                            <div className="space-y-2 max-h-[50vh] overflow-y-auto scrollbar-hide">
                                {searchResults.map((f, i) => (
                                    <div key={i} className="p-3 rounded-xl bg-slate-900/40 border border-cyan-500/10 flex justify-between items-center hover:bg-slate-800/40 transition-all">
                                        <div className="truncate mr-4">
                                            <div className="text-xs font-bold text-cyan-200 truncate">{f.name}</div>
                                            <div className="text-[10px] text-slate-400 font-mono truncate">{f.path}</div>
                                        </div>
                                        <span className="text-xs font-mono text-cyan-400 whitespace-nowrap">{f.size_mb} MB</span>
                                    </div>
                                ))}
                            </div>
                        </div>
                    )}

                    {/* TAB 5: Robotics & Firmware */}
                    {activeTab === 'robotics' && (
                        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                            <div className="space-y-4">
                                <div>
                                    <label className="text-xs font-bold text-cyan-400 uppercase">Target Microcontroller</label>
                                    <select
                                        value={selectedBoard}
                                        onChange={(e) => setSelectedBoard(e.target.value)}
                                        className="w-full mt-1 bg-black/40 border border-cyan-800/40 rounded-xl p-2.5 text-xs text-cyan-200 focus:outline-none"
                                    >
                                        <option value="esp32">ESP32 (NodeMCU-32S / WROOM-32)</option>
                                        <option value="arduino_uno">Arduino Uno / Nano (ATmega328P)</option>
                                        <option value="esp8266">ESP8266 (NodeMCU v3 / D1 Mini)</option>
                                    </select>
                                </div>

                                <div>
                                    <label className="text-xs font-bold text-cyan-400 uppercase">Hardware Modules</label>
                                    <div className="grid grid-cols-2 gap-2 mt-2">
                                        {[
                                            { id: 'oled', label: 'OLED (SSD1306)' },
                                            { id: 'ultrasonic', label: 'Sonar (HC-SR04)' },
                                            { id: 'servo', label: 'Servo Motor' },
                                            { id: 'wifi', label: 'Wi-Fi Web Server' },
                                        ].map(comp => (
                                            <button
                                                key={comp.id}
                                                onClick={() => toggleComponent(comp.id)}
                                                className={`p-2 rounded-xl text-xs font-medium border transition-all ${
                                                    selectedComponents.includes(comp.id)
                                                        ? 'bg-cyan-500/20 border-cyan-400 text-cyan-200'
                                                        : 'bg-slate-900/40 border-cyan-900/40 text-slate-400'
                                                }`}
                                            >
                                                {comp.label}
                                            </button>
                                        ))}
                                    </div>
                                </div>

                                <button
                                    onClick={handleGenerateRobotics}
                                    disabled={isGeneratingRobotics}
                                    className="w-full py-3 rounded-xl bg-cyan-500/20 hover:bg-cyan-500/30 border border-cyan-400/40 text-xs font-bold uppercase tracking-widest text-cyan-200 shadow-[0_0_15px_rgba(6,182,212,0.3)]"
                                >
                                    {isGeneratingRobotics ? 'Synthesizing Firmware...' : 'Generate Embedded Code'}
                                </button>
                            </div>

                            <div className="relative p-4 rounded-2xl bg-black/60 border border-cyan-500/20 flex flex-col">
                                <div className="flex justify-between items-center mb-2 pb-2 border-b border-cyan-500/20">
                                    <span className="text-xs font-mono text-cyan-400">Firmware Output (.ino / .cpp)</span>
                                    <button 
                                        onClick={handleCopyCode}
                                        className="text-xs text-cyan-300 hover:text-cyan-100 flex items-center gap-1"
                                    >
                                        {copiedAlert ? <Check size={14} className="text-green-400" /> : <Copy size={14} />}
                                        {copiedAlert ? 'Copied' : 'Copy'}
                                    </button>
                                </div>
                                <pre className="flex-1 text-[11px] font-mono text-cyan-200 overflow-y-auto scrollbar-hide whitespace-pre-wrap">
                                    {roboticsCode || "// Embedded firmware will appear here.\n// Click 'Generate Embedded Code' to synthesize."}
                                </pre>
                            </div>
                        </div>
                    )}

                    {/* TAB 6: Clipboard Intelligence */}
                    {activeTab === 'clipboard' && (
                        <div className="space-y-4">
                            <div className="p-4 rounded-2xl bg-slate-900/50 border border-cyan-500/20">
                                <span className="text-xs font-bold text-cyan-400 uppercase tracking-wider">Current Clipboard Content</span>
                                <div className="mt-2 p-3 rounded-xl bg-black/40 border border-cyan-900/40 font-mono text-xs text-cyan-200 max-h-40 overflow-y-auto">
                                    {clipboardData?.text || "Clipboard is empty."}
                                </div>
                                <div className="mt-2 text-[10px] text-cyan-500/60 font-mono">
                                    Detected Type: {clipboardData?.type || "N/A"} {clipboardData?.language ? `(${clipboardData.language})` : ''}
                                </div>
                            </div>
                        </div>
                    )}

                </div>
            </div>
        </div>
    );
};

export default DashboardModule;
