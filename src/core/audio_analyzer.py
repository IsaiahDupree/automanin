"""
Audio analysis module for beat detection, tempo estimation, and audio keyframe extraction.
Uses librosa and essentia for advanced audio processing.
"""

import librosa
import numpy as np
from typing import List, Dict, Tuple, Optional, Any
from pathlib import Path
import logging
from dataclasses import dataclass
import soundfile as sf

@dataclass
class AudioKeyframe:
    """Represents an audio keyframe with timing and features."""
    timestamp: float
    keyframe_type: str  # 'beat', 'onset', 'tempo_change', 'silence', 'peak'
    confidence: float
    features: Dict[str, Any]

@dataclass
class AudioMetadata:
    """Audio file metadata."""
    filename: str
    duration: float
    sample_rate: int
    channels: int
    tempo: float
    key: Optional[str] = None

class AudioAnalyzer:
    """
    Handles audio analysis including beat detection, tempo estimation,
    onset detection, and audio keyframe extraction.
    """
    
    def __init__(self, audio_path: str):
        self.audio_path = Path(audio_path)
        self.audio_data = None
        self.sample_rate = None
        self.metadata = None
        self.keyframes = []
        self.logger = logging.getLogger(__name__)
        
    def load_audio(self) -> AudioMetadata:
        """Load audio file and extract metadata."""
        if not self.audio_path.exists():
            raise FileNotFoundError(f"Audio file not found: {self.audio_path}")
            
        # Load audio with librosa
        self.audio_data, self.sample_rate = librosa.load(
            str(self.audio_path), 
            sr=None,  # Keep original sample rate
            mono=True  # Convert to mono for analysis
        )
        
        # Get file info
        info = sf.info(str(self.audio_path))
        duration = len(self.audio_data) / self.sample_rate
        
        # Estimate tempo
        tempo, _ = librosa.beat.beat_track(
            y=self.audio_data, 
            sr=self.sample_rate
        )
        
        # Estimate key (basic implementation)
        chroma = librosa.feature.chroma_stft(y=self.audio_data, sr=self.sample_rate)
        key_profile = np.mean(chroma, axis=1)
        key_idx = np.argmax(key_profile)
        key_names = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
        estimated_key = key_names[key_idx]
        
        self.metadata = AudioMetadata(
            filename=self.audio_path.name,
            duration=duration,
            sample_rate=self.sample_rate,
            channels=info.channels,
            tempo=float(tempo),
            key=estimated_key
        )
        
        self.logger.info(f"Loaded audio: {self.metadata}")
        return self.metadata
        
    def detect_beats(self) -> List[AudioKeyframe]:
        """
        Detect beat positions in the audio.
        
        Returns:
            List of AudioKeyframe objects representing beats
        """
        if self.audio_data is None:
            raise ValueError("Audio not loaded. Call load_audio() first.")
            
        # Beat tracking with librosa
        tempo, beats = librosa.beat.beat_track(
            y=self.audio_data,
            sr=self.sample_rate,
            units='time'
        )
        
        beat_keyframes = []
        for i, beat_time in enumerate(beats):
            # Calculate beat strength
            onset_strength = librosa.onset.onset_strength(
                y=self.audio_data,
                sr=self.sample_rate
            )
            
            # Get frame index for this beat
            frame_idx = librosa.time_to_frames(beat_time, sr=self.sample_rate)
            if frame_idx < len(onset_strength):
                strength = onset_strength[frame_idx]
            else:
                strength = 0.5
                
            keyframe = AudioKeyframe(
                timestamp=float(beat_time),
                keyframe_type='beat',
                confidence=float(strength),
                features={
                    'beat_number': i,
                    'tempo': float(tempo),
                    'strength': float(strength)
                }
            )
            beat_keyframes.append(keyframe)
            
        self.logger.info(f"Detected {len(beat_keyframes)} beats")
        return beat_keyframes
        
    def detect_onsets(self, threshold: float = 0.5) -> List[AudioKeyframe]:
        """
        Detect onset events (note beginnings, percussive hits, etc.).
        
        Args:
            threshold: Onset detection threshold
            
        Returns:
            List of AudioKeyframe objects representing onsets
        """
        if self.audio_data is None:
            raise ValueError("Audio not loaded. Call load_audio() first.")
            
        # Onset detection
        onset_frames = librosa.onset.onset_detect(
            y=self.audio_data,
            sr=self.sample_rate,
            units='time',
            threshold=threshold
        )
        
        # Get onset strengths
        onset_strength = librosa.onset.onset_strength(
            y=self.audio_data,
            sr=self.sample_rate
        )
        
        onset_keyframes = []
        for i, onset_time in enumerate(onset_frames):
            # Get strength at this onset
            frame_idx = librosa.time_to_frames(onset_time, sr=self.sample_rate)
            if frame_idx < len(onset_strength):
                strength = onset_strength[frame_idx]
            else:
                strength = threshold
                
            keyframe = AudioKeyframe(
                timestamp=float(onset_time),
                keyframe_type='onset',
                confidence=float(strength),
                features={
                    'onset_number': i,
                    'strength': float(strength)
                }
            )
            onset_keyframes.append(keyframe)
            
        self.logger.info(f"Detected {len(onset_keyframes)} onsets")
        return onset_keyframes
        
    def detect_tempo_changes(self, window_size: float = 4.0) -> List[AudioKeyframe]:
        """
        Detect tempo changes throughout the audio.
        
        Args:
            window_size: Analysis window size in seconds
            
        Returns:
            List of AudioKeyframe objects representing tempo changes
        """
        if self.audio_data is None:
            raise ValueError("Audio not loaded. Call load_audio() first.")
            
        tempo_changes = []
        hop_length = 512
        window_frames = int(window_size * self.sample_rate / hop_length)
        
        # Analyze tempo in overlapping windows
        for start_frame in range(0, len(self.audio_data) - window_frames * hop_length, 
                                window_frames * hop_length // 2):
            end_frame = start_frame + window_frames * hop_length
            window_audio = self.audio_data[start_frame:end_frame]
            
            if len(window_audio) < window_frames * hop_length:
                break
                
            tempo, _ = librosa.beat.beat_track(y=window_audio, sr=self.sample_rate)
            timestamp = start_frame / self.sample_rate
            
            # Check if this is a significant tempo change
            if tempo_changes:
                prev_tempo = tempo_changes[-1].features['tempo']
                tempo_diff = abs(tempo - prev_tempo) / prev_tempo
                
                if tempo_diff > 0.1:  # 10% change threshold
                    keyframe = AudioKeyframe(
                        timestamp=timestamp,
                        keyframe_type='tempo_change',
                        confidence=tempo_diff,
                        features={
                            'tempo': float(tempo),
                            'previous_tempo': float(prev_tempo),
                            'change_ratio': float(tempo_diff)
                        }
                    )
                    tempo_changes.append(keyframe)
            else:
                # First tempo measurement
                keyframe = AudioKeyframe(
                    timestamp=timestamp,
                    keyframe_type='tempo_change',
                    confidence=1.0,
                    features={
                        'tempo': float(tempo),
                        'previous_tempo': None,
                        'change_ratio': 0.0
                    }
                )
                tempo_changes.append(keyframe)
                
        self.logger.info(f"Detected {len(tempo_changes)} tempo changes")
        return tempo_changes
        
    def detect_silence_segments(self, threshold_db: float = -40.0, 
                              min_duration: float = 0.5) -> List[AudioKeyframe]:
        """
        Detect silence segments in the audio.
        
        Args:
            threshold_db: Silence threshold in dB
            min_duration: Minimum silence duration in seconds
            
        Returns:
            List of AudioKeyframe objects representing silence segments
        """
        if self.audio_data is None:
            raise ValueError("Audio not loaded. Call load_audio() first.")
            
        # Convert to dB
        audio_db = librosa.amplitude_to_db(np.abs(self.audio_data))
        
        # Find silence regions
        silence_mask = audio_db < threshold_db
        
        # Find contiguous silence segments
        silence_segments = []
        in_silence = False
        silence_start = 0
        
        for i, is_silent in enumerate(silence_mask):
            timestamp = i / self.sample_rate
            
            if is_silent and not in_silence:
                # Start of silence
                silence_start = timestamp
                in_silence = True
            elif not is_silent and in_silence:
                # End of silence
                silence_duration = timestamp - silence_start
                if silence_duration >= min_duration:
                    keyframe = AudioKeyframe(
                        timestamp=silence_start,
                        keyframe_type='silence',
                        confidence=1.0,
                        features={
                            'duration': silence_duration,
                            'end_time': timestamp,
                            'threshold_db': threshold_db
                        }
                    )
                    silence_segments.append(keyframe)
                in_silence = False
                
        self.logger.info(f"Detected {len(silence_segments)} silence segments")
        return silence_segments
        
    def extract_spectral_features(self, timestamps: List[float]) -> List[Dict[str, Any]]:
        """
        Extract spectral features at specific timestamps.
        
        Args:
            timestamps: List of timestamps in seconds
            
        Returns:
            List of feature dictionaries
        """
        if self.audio_data is None:
            raise ValueError("Audio not loaded. Call load_audio() first.")
            
        features_list = []
        
        for timestamp in timestamps:
            # Get audio segment around timestamp (±0.1 seconds)
            start_sample = max(0, int((timestamp - 0.1) * self.sample_rate))
            end_sample = min(len(self.audio_data), int((timestamp + 0.1) * self.sample_rate))
            segment = self.audio_data[start_sample:end_sample]
            
            if len(segment) == 0:
                continue
                
            # Extract features
            mfccs = librosa.feature.mfcc(y=segment, sr=self.sample_rate, n_mfcc=13)
            spectral_centroid = librosa.feature.spectral_centroid(y=segment, sr=self.sample_rate)
            spectral_rolloff = librosa.feature.spectral_rolloff(y=segment, sr=self.sample_rate)
            zero_crossing_rate = librosa.feature.zero_crossing_rate(segment)
            
            features = {
                'timestamp': timestamp,
                'mfccs': np.mean(mfccs, axis=1).tolist(),
                'spectral_centroid': float(np.mean(spectral_centroid)),
                'spectral_rolloff': float(np.mean(spectral_rolloff)),
                'zero_crossing_rate': float(np.mean(zero_crossing_rate)),
                'rms_energy': float(np.sqrt(np.mean(segment**2)))
            }
            features_list.append(features)
            
        return features_list
        
    def get_all_keyframes(self) -> List[AudioKeyframe]:
        """
        Get all detected audio keyframes sorted by timestamp.
        
        Returns:
            Combined list of all keyframes
        """
        all_keyframes = []
        
        # Collect all keyframe types
        all_keyframes.extend(self.detect_beats())
        all_keyframes.extend(self.detect_onsets())
        all_keyframes.extend(self.detect_tempo_changes())
        all_keyframes.extend(self.detect_silence_segments())
        
        # Sort by timestamp
        all_keyframes.sort(key=lambda x: x.timestamp)
        
        self.keyframes = all_keyframes
        return all_keyframes
