import React from 'react';
import { motion } from 'framer-motion';

const SystemMonitor = ({ stats }) => {
    if (!stats) return null;

    const { cpu, ram, ram_total, ram_available, timestamp } = stats;

    return (
        <motion.div 
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            className="fixed top-24 right-6 w-64 bg-slate-900/40 backdrop-blur-xl border border-cyan-500/20 rounded-2xl p-4 shadow-2xl shadow-cyan-900/20 z-40"
        >
            <div className="flex items-center justify-between mb-4 border-b border-cyan-500/10 pb-2">
                <span className="text-xs font-bold text-cyan-400 tracking-tighter uppercase">System Status</span>
                <span className="text-[10px] text-slate-500 font-mono tracking-tighter">{timestamp}</span>
            </div>

            {/* CPU Metric */}
            <div className="mb-4">
                <div className="flex items-center justify-between mb-1">
                    <span className="text-[10px] text-slate-400 uppercase font-semibold">CPU Usage</span>
                    <span className="text-xs font-mono text-cyan-300">{cpu.toFixed(1)}%</span>
                </div>
                <div className="h-1.5 w-full bg-slate-800 rounded-full overflow-hidden">
                    <motion.div 
                        initial={{ width: 0 }}
                        animate={{ width: `${cpu}%` }}
                        transition={{ type: "spring", stiffness: 50, damping: 15 }}
                        className={`h-full rounded-full ${cpu > 80 ? 'bg-rose-500 shadow-[0_0_8px_rgba(244,63,94,0.5)]' : 'bg-cyan-500 shadow-[0_0_8px_rgba(6,182,212,0.5)]'}`}
                    />
                </div>
            </div>

            {/* RAM Metric */}
            <div className="mb-2">
                <div className="flex items-center justify-between mb-1">
                    <span className="text-[10px] text-slate-400 uppercase font-semibold">Memory Usage</span>
                    <span className="text-xs font-mono text-cyan-300">{ram.toFixed(1)}%</span>
                </div>
                <div className="h-1.5 w-full bg-slate-800 rounded-full overflow-hidden">
                    <motion.div 
                        initial={{ width: 0 }}
                        animate={{ width: `${ram}%` }}
                        transition={{ type: "spring", stiffness: 50, damping: 15 }}
                        className={`h-full rounded-full ${ram > 85 ? 'bg-amber-500 shadow-[0_0_8px_rgba(245,158,11,0.5)]' : 'bg-indigo-500 shadow-[0_0_8px_rgba(99,102,241,0.5)]'}`}
                    />
                </div>
                <div className="flex justify-between mt-1 px-0.5">
                    <span className="text-[9px] text-slate-500 font-mono">{ram_available} MB Free</span>
                    <span className="text-[9px] text-slate-500 font-mono">{ram_total} MB Total</span>
                </div>
            </div>

            {/* Micro-activity line */}
            <div className="mt-4 pt-2 border-t border-cyan-500/10 flex items-center gap-2">
                <div className="flex gap-0.5 h-3 items-end">
                    {[...Array(8)].map((_, i) => (
                        <motion.div 
                            key={i}
                            animate={{ height: [4, Math.random() * 12 + 2, 4] }}
                            transition={{ duration: 1.5, repeat: Infinity, delay: i * 0.1 }}
                            className="w-1 bg-cyan-500/30 rounded-t-sm"
                        />
                    ))}
                </div>
                <span className="text-[10px] text-cyan-400/50 font-medium">Neural activity stable</span>
            </div>
        </motion.div>
    );
};

export default SystemMonitor;
