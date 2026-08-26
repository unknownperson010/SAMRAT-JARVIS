import os
import sys
import asyncio
import io
import re

try:
    import miniaudio
except ImportError:
    miniaudio = None

try:
    from pydub import AudioSegment
except ImportError:
    AudioSegment = None

import edge_tts

class TTSAgent:
    def __init__(self, on_audio_chunk=None):
        """
        Unity TTS Agent: Processes high-speed synthesis and returns PCM chunks 
        for synchronized playback with the main AI stream.
        """
        self.on_audio_chunk = on_audio_chunk
        self.temp_dir = os.path.join(os.path.dirname(__file__), "temp_audio")
        if not os.path.exists(self.temp_dir):
            try:
                os.makedirs(self.temp_dir, exist_ok=True)
            except Exception:
                pass
            
        self.voice_map = {
            "english": "en-US-ChristopherNeural", # Deep, Professional Male Tone
            "hindi": "hi-IN-MadhurNeural",
            "chinese": "zh-CN-YunxiNeural",
            "french": "fr-FR-HenriNeural",
            "german": "de-DE-ConradNeural",
            "spanish": "es-ES-AlvaroNeural",
            "japanese": "ja-JP-KeitaNeural"
        }
        self._is_stopped = False

    async def speak(self, text, language_name="english"):
        """Synthesizes text and streams it back via the on_audio_chunk callback."""
        if not text or not text.strip():
            return
            
        self._is_stopped = False
        voice = self.voice_map.get(language_name.lower(), "en-US-ChristopherNeural")
        
        # Split into sentences for near-instant parallelism
        sentences = re.split(r'(?<=[.!?])\s+|\n', text)
        
        for sentence in sentences:
            if self._is_stopped:
                break
            clean_sentence = sentence.strip()
            if not clean_sentence:
                continue
            
            try:
                # 1. Synthesize MP3 to memory via edge-tts
                communicate = edge_tts.Communicate(clean_sentence, voice)
                audio_data = b""
                async for chunk in communicate.stream():
                    if chunk.get("type") == "audio":
                        audio_data += chunk.get("data", b"")
                
                if self._is_stopped or not audio_data:
                    break
                
                pcm_data = b""
                
                # 2. Decode MP3 to 16kHz Mono 16-bit PCM using miniaudio
                if miniaudio:
                    try:
                        decoded = miniaudio.decode(
                            audio_data,
                            nchannels=1,
                            sample_rate=16000,
                            output_format=miniaudio.SampleFormat.SIGNED16
                        )
                        pcm_data = bytes(decoded.samples)
                    except Exception as me:
                        print(f"[TTS] miniaudio decode warning: {me}")
                
                # Fallback to pydub if miniaudio fails
                if not pcm_data and AudioSegment:
                    try:
                        audio_seg = AudioSegment.from_file(io.BytesIO(audio_data), format="mp3")
                        audio_seg = audio_seg.set_frame_rate(16000).set_channels(1).set_sample_width(2)
                        pcm_data = audio_seg.raw_data
                    except Exception as pe:
                        print(f"[TTS] pydub fallback warning: {pe}")

                if not pcm_data:
                    continue
                
                # 3. Stream to Main Audio Loop
                if self.on_audio_chunk:
                    chunk_size = 2048
                    for i in range(0, len(pcm_data), chunk_size):
                        if self._is_stopped:
                            break
                        self.on_audio_chunk(pcm_data[i:i+chunk_size])
                        await asyncio.sleep(0.005)
                        
            except Exception as e:
                print(f"[TTS UNITY] Synthesis Error: {e}")

    def stop(self):
        """Emergency Silence Protocol."""
        self._is_stopped = True

    def shutdown(self):
        self.stop()
