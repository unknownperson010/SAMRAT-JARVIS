import React, { useEffect, useRef } from 'react';

const TopAudioBar = ({ audioData = [] }) => {
    const canvasRef = useRef(null);
    const audioDataRef = useRef(audioData);

    useEffect(() => {
        audioDataRef.current = audioData;
    }, [audioData]);

    useEffect(() => {
        const canvas = canvasRef.current;
        if (!canvas) return;
        const ctx = canvas.getContext('2d');
        let animationId;

        const draw = () => {
            const width = canvas.width;
            const height = canvas.height;
            const data = audioDataRef.current || [];
            ctx.clearRect(0, 0, width, height);

            const barWidth = 3;
            const gap = 2;
            const totalBars = Math.floor(width / (barWidth + gap));
            const center = width / 2;

            for (let i = 0; i < totalBars / 2; i++) {
                const val = data[i % (data.length || 1)] || 0;
                const percent = Math.min(1, Math.max(0.08, val / 255));
                const barHeight = percent * height;

                ctx.fillStyle = `rgba(34, 211, 238, ${0.3 + percent * 0.7})`;

                // Symmetrical waveform expansion
                ctx.fillRect(center + i * (barWidth + gap), (height - barHeight) / 2, barWidth, barHeight);
                ctx.fillRect(center - (i + 1) * (barWidth + gap), (height - barHeight) / 2, barWidth, barHeight);
            }

            animationId = requestAnimationFrame(draw);
        };

        draw();
        return () => cancelAnimationFrame(animationId);
    }, []);

    return (
        <canvas
            ref={canvasRef}
            width={280}
            height={32}
            className="opacity-90 rounded-full"
        />
    );
};

export default TopAudioBar;
