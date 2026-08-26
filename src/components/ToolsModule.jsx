import React from 'react';
import { Mic, MicOff, Settings, Power, Video, VideoOff, Hand, Lightbulb, Printer, Globe, Box, LayoutDashboard, ShieldAlert } from 'lucide-react';

const ToolsModule = ({
    isConnected,
    isMuted,
    isVideoOn,
    isHandTrackingEnabled,
    showSettings,
    showDashboard,
    onTogglePower,
    onToggleMute,
    onToggleVideo,
    onToggleSettings,
    onToggleDashboard,
    onEmergencyStop,
    onToggleHand,
    onToggleKasa,
    showKasaWindow,
    onTogglePrinter,
    showPrinterWindow,
    onToggleCad,
    showCadWindow,
    onToggleBrowser,
    showBrowserWindow,
    position,
    onMouseDown
}) => {
    return (
        <div
            id="tools"
            onMouseDown={onMouseDown}
            className="absolute px-6 py-3 transition-all duration-200 backdrop-blur-2xl bg-black/60 border border-cyan-500/30 shadow-[0_0_30px_rgba(6,182,212,0.15)] rounded-full z-40 pointer-events-auto"
            style={{
                left: position.x,
                top: position.y,
                transform: 'translate(-50%, -50%)',
            }}
        >
            <div className="flex justify-center items-center gap-4 relative z-10">
                {/* Master Operations Dashboard */}
                <button
                    onClick={onToggleDashboard}
                    title="Master Operations Dashboard"
                    className={`p-3 rounded-full border-2 transition-all duration-300 ${
                        showDashboard 
                            ? 'border-cyan-400 bg-cyan-400/20 text-cyan-200 shadow-[0_0_20px_rgba(34,211,238,0.5)]' 
                            : 'border-cyan-800/80 bg-slate-900/60 text-cyan-400 hover:border-cyan-400 hover:text-cyan-200'
                    }`}
                >
                    <LayoutDashboard size={20} />
                </button>

                {/* Power Button */}
                <button
                    onClick={onTogglePower}
                    title="AI System Power"
                    className={`p-3 rounded-full border-2 transition-all duration-300 ${isConnected
                        ? 'border-green-500 bg-green-500/10 text-green-400 hover:bg-green-500/20 shadow-[0_0_15px_rgba(34,197,94,0.3)]'
                        : 'border-gray-600 bg-gray-600/10 text-gray-500 hover:bg-gray-600/20'
                        }`}
                >
                    <Power size={20} />
                </button>

                {/* Mute Button */}
                <button
                    onClick={onToggleMute}
                    disabled={!isConnected}
                    title="Mute/Unmute Mic"
                    className={`p-3 rounded-full border-2 transition-all duration-300 ${!isConnected
                        ? 'border-gray-800 text-gray-800 cursor-not-allowed'
                        : isMuted
                            ? 'border-red-500 bg-red-500/10 text-red-400 hover:bg-red-500/20 shadow-[0_0_15px_rgba(239,68,68,0.3)]'
                            : 'border-cyan-500 bg-cyan-500/10 text-cyan-400 hover:bg-cyan-500/20 shadow-[0_0_15px_rgba(6,182,212,0.3)]'
                        }`}
                >
                    {isMuted ? <MicOff size={20} /> : <Mic size={20} />}
                </button>

                {/* Video Button */}
                <button
                    onClick={onToggleVideo}
                    title="Camera Stream"
                    className={`p-3 rounded-full border-2 transition-all duration-300 ${isVideoOn
                        ? 'border-purple-500 bg-purple-500/10 text-purple-400 hover:bg-purple-500/20 shadow-[0_0_15px_rgba(168,85,247,0.3)]'
                        : 'border-cyan-900/80 bg-slate-900/60 text-cyan-600 hover:border-cyan-500 hover:text-cyan-400'
                        }`}
                >
                    {isVideoOn ? <Video size={20} /> : <VideoOff size={20} />}
                </button>

                {/* Hand Tracking Toggle */}
                <button
                    onClick={onToggleHand}
                    title="Gesture Tracking"
                    className={`p-3 rounded-full border-2 transition-all duration-300 ${isHandTrackingEnabled
                        ? 'border-orange-500 bg-orange-500/10 text-orange-400 hover:bg-orange-500/20 shadow-[0_0_15px_rgba(249,115,22,0.3)]'
                        : 'border-cyan-900/80 bg-slate-900/60 text-cyan-600 hover:border-cyan-500 hover:text-cyan-400'
                        }`}
                >
                    <Hand size={20} />
                </button>

                {/* Kasa Light Control */}
                <button
                    onClick={onToggleKasa}
                    title="Smart Home Devices"
                    className={`p-3 rounded-full border-2 transition-all duration-300 ${showKasaWindow
                        ? 'border-yellow-300 bg-yellow-300/10 text-yellow-300 hover:bg-yellow-300/20 shadow-[0_0_15px_rgba(253,224,71,0.3)]'
                        : 'border-cyan-900/80 bg-slate-900/60 text-cyan-600 hover:border-cyan-500 hover:text-cyan-400'
                        }`}
                >
                    <Lightbulb size={20} />
                </button>

                {/* 3D Printer Control */}
                <button
                    onClick={onTogglePrinter}
                    title="3D Printing Suite"
                    className={`p-3 rounded-full border-2 transition-all duration-300 ${showPrinterWindow
                        ? 'border-emerald-400 bg-emerald-400/10 text-emerald-400 hover:bg-emerald-400/20'
                        : 'border-cyan-900/80 bg-slate-900/60 text-cyan-600 hover:border-emerald-500 hover:text-emerald-400'
                        }`}
                >
                    <Printer size={20} />
                </button>

                {/* CAD Agent Toggle */}
                <button
                    onClick={onToggleCad}
                    title="3D CAD Design Studio"
                    className={`p-3 rounded-full border-2 transition-all duration-300 ${showCadWindow
                        ? 'border-cyan-400 bg-cyan-400/10 text-cyan-300 hover:bg-cyan-400/20 shadow-[0_0_15px_rgba(34,211,238,0.3)]'
                        : 'border-cyan-900/80 bg-slate-900/60 text-cyan-600 hover:border-cyan-500 hover:text-cyan-400'
                        }`}
                >
                    <Box size={20} />
                </button>

                {/* Web Agent Toggle */}
                <button
                    onClick={onToggleBrowser}
                    title="Autonomous Web Agent"
                    className={`p-3 rounded-full border-2 transition-all duration-300 ${showBrowserWindow
                        ? 'border-blue-400 bg-blue-400/10 text-blue-300 hover:bg-blue-400/20 shadow-[0_0_15px_rgba(96,165,250,0.3)]'
                        : 'border-cyan-900/80 bg-slate-900/60 text-cyan-600 hover:border-blue-500 hover:text-blue-400'
                        }`}
                >
                    <Globe size={20} />
                </button>

                {/* Settings Button */}
                <button
                    onClick={onToggleSettings}
                    title="System Settings"
                    className={`p-3 rounded-full border-2 transition-all ${showSettings 
                        ? 'border-cyan-400 text-cyan-300 bg-cyan-900/30' 
                        : 'border-cyan-900/80 bg-slate-900/60 text-cyan-600 hover:border-cyan-500 hover:text-cyan-400'
                    }`}
                >
                    <Settings size={20} />
                </button>

                {/* Emergency Stop */}
                <button
                    onClick={onEmergencyStop}
                    title="Emergency Stop All Tasks"
                    className="p-3 rounded-full border-2 border-rose-600/80 bg-rose-950/40 text-rose-400 hover:border-rose-500 hover:bg-rose-900/50 hover:text-rose-200 transition-all shadow-[0_0_15px_rgba(244,63,94,0.3)]"
                >
                    <ShieldAlert size={20} />
                </button>
            </div>
        </div>
    );
};

export default ToolsModule;
