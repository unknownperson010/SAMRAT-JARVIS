import React, { useEffect, useRef } from 'react';
import { motion } from 'framer-motion';

const Visualizer = ({ audioData = [], isListening, intensity = 0, width = 600, height = 400 }) => {
    const canvasRef = useRef(null);
    const audioDataRef = useRef(audioData);
    const intensityRef = useRef(intensity);
    const isListeningRef = useRef(isListening);

    useEffect(() => {
        audioDataRef.current = audioData;
        intensityRef.current = intensity;
        isListeningRef.current = isListening;
    }, [audioData, intensity, isListening]);

    useEffect(() => {
        const canvas = canvasRef.current;
        if (!canvas) return;

        canvas.width = width;
        canvas.height = height;
        const ctx = canvas.getContext('2d');
        let animationId;

        const draw = () => {
            const w = canvas.width;
            const h = canvas.height;
            const centerX = w / 2;
            const centerY = h / 2;
            const data = audioDataRef.current || [];
            const isSpeaking = isListeningRef.current;

            ctx.clearRect(0, 0, w, h);

            // Compute dynamic audio wave radius
            const avgData = data.length > 0 ? data.reduce((a, b) => a + b, 0) / data.length : 0;
            const dynamicRadius = (Math.min(w, h) * 0.22) + (avgData * 0.4);

            // 1. Outer Hologram Rings
            ctx.beginPath();
            ctx.arc(centerX, centerY, dynamicRadius + 15, 0, Math.PI * 2);
            ctx.strokeStyle = 'rgba(6, 182, 212, 0.2)';
            ctx.lineWidth = 1.5;
            ctx.stroke();

            // 2. Frequency Radial Bars
            const numBars = 48;
            const angleStep = (Math.PI * 2) / numBars;
            for (let i = 0; i < numBars; i++) {
                const angle = i * angleStep;
                const val = data[i % data.length] || 0;
                const barLength = Math.max(4, (val / 255) * 45);

                const x1 = centerX + Math.cos(angle) * (dynamicRadius - 5);
                const y1 = centerY + Math.sin(angle) * (dynamicRadius - 5);
                const x2 = centerX + Math.cos(angle) * (dynamicRadius + barLength);
                const y2 = centerY + Math.sin(angle) * (dynamicRadius + barLength);

                ctx.beginPath();
                ctx.moveTo(x1, y1);
                ctx.lineTo(x2, y2);
                ctx.strokeStyle = isSpeaking 
                    ? `rgba(34, 211, 238, ${0.4 + (val / 255) * 0.6})`
                    : `rgba(6, 182, 212, 0.3)`;
                ctx.lineWidth = 2;
                ctx.stroke();
            }

            // 3. Inner Glowing Core
            ctx.beginPath();
            ctx.arc(centerX, centerY, dynamicRadius - 10, 0, Math.PI * 2);
            ctx.strokeStyle = isSpeaking ? '#22d3ee' : 'rgba(34, 211, 238, 0.6)';
            ctx.lineWidth = isSpeaking ? 3 : 2;
            ctx.shadowBlur = isSpeaking ? 25 : 12;
            ctx.shadowColor = '#22d3ee';
            ctx.stroke();
            ctx.shadowBlur = 0;

            animationId = requestAnimationFrame(draw);
        };

        draw();
        return () => cancelAnimationFrame(animationId);
    }, [width, height]);

    return (
        <div className="relative flex items-center justify-center" style={{ width, height }}>
            {/* Central Animated Rotating Rings */}
            <div className="absolute inset-0 flex items-center justify-center pointer-events-none">
                <motion.div
                    animate={{ rotate: 360 }}
                    transition={{ duration: 12, repeat: Infinity, ease: "linear" }}
                    className="absolute w-[65%] h-[65%] border-t-2 border-r-2 border-cyan-400/30 rounded-full"
                />
                <motion.div
                    animate={{ rotate: -360 }}
                    transition={{ duration: 18, repeat: Infinity, ease: "linear" }}
                    className="absolute w-[55%] h-[55%] border-b-2 border-l-2 border-cyan-500/20 rounded-full"
                />
                <motion.div
                    animate={{ scale: isListening ? [1, 1.08, 1] : 1 }}
                    transition={{ duration: 1.5, repeat: Infinity, ease: "easeInOut" }}
                    className="text-cyan-100 font-extrabold tracking-widest drop-shadow-[0_0_20px_rgba(34,211,238,0.9)] z-20 font-mono"
                    style={{ fontSize: Math.min(width, height) * 0.1 }}
                >
                    JARVIS
                </motion.div>
            </div>

            <canvas
                ref={canvasRef}
                className="relative z-0"
                style={{ width: '100%', height: '100%' }}
            />
        </div>
    );
};

export default Visualizer;
