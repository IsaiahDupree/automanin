"""
Video processing module for loading, analyzing, and manipulating video files.
Handles video keyframe detection, frame extraction, and preprocessing.
"""

import cv2
import numpy as np
from typing import List, Tuple, Optional, Dict, Any
from pathlib import Path
import logging
from dataclasses import dataclass

@dataclass
class VideoFrame:
    """Represents a single video frame with metadata."""
    frame_number: int
    timestamp: float
    image: np.ndarray
    is_keyframe: bool = False
    features: Optional[Dict[str, Any]] = None

@dataclass
class VideoMetadata:
    """Video file metadata."""
    filename: str
    duration: float
    fps: float
    frame_count: int
    width: int
    height: int
    codec: str

class VideoProcessor:
    """
    Handles video file processing including loading, keyframe detection,
    and frame analysis for animation synchronization.
    """
    
    def __init__(self, video_path: str):
        self.video_path = Path(video_path)
        self.cap = None
        self.metadata = None
        self.keyframes = []
        self.logger = logging.getLogger(__name__)
        
    def load_video(self) -> VideoMetadata:
        """Load video file and extract metadata."""
        if not self.video_path.exists():
            raise FileNotFoundError(f"Video file not found: {self.video_path}")
            
        self.cap = cv2.VideoCapture(str(self.video_path))
        
        if not self.cap.isOpened():
            raise ValueError(f"Could not open video file: {self.video_path}")
            
        # Extract metadata
        fps = self.cap.get(cv2.CAP_PROP_FPS)
        frame_count = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        duration = frame_count / fps if fps > 0 else 0
        
        # Get codec information
        fourcc = int(self.cap.get(cv2.CAP_PROP_FOURCC))
        codec = "".join([chr((fourcc >> 8 * i) & 0xFF) for i in range(4)])
        
        self.metadata = VideoMetadata(
            filename=self.video_path.name,
            duration=duration,
            fps=fps,
            frame_count=frame_count,
            width=width,
            height=height,
            codec=codec
        )
        
        self.logger.info(f"Loaded video: {self.metadata}")
        return self.metadata
        
    def detect_visual_keyframes(self, threshold: float = 0.3) -> List[VideoFrame]:
        """
        Detect visual keyframes using scene change detection.
        
        Args:
            threshold: Scene change detection threshold (0.0 - 1.0)
            
        Returns:
            List of VideoFrame objects representing keyframes
        """
        if not self.cap:
            raise ValueError("Video not loaded. Call load_video() first.")
            
        keyframes = []
        prev_frame = None
        frame_number = 0
        
        self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)  # Reset to beginning
        
        while True:
            ret, frame = self.cap.read()
            if not ret:
                break
                
            timestamp = frame_number / self.metadata.fps
            
            # Convert to grayscale for comparison
            gray_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            is_keyframe = False
            if prev_frame is not None:
                # Calculate structural similarity
                diff = cv2.absdiff(prev_frame, gray_frame)
                diff_score = np.mean(diff) / 255.0
                
                if diff_score > threshold:
                    is_keyframe = True
                    
            # First frame is always a keyframe
            if frame_number == 0:
                is_keyframe = True
                
            if is_keyframe:
                video_frame = VideoFrame(
                    frame_number=frame_number,
                    timestamp=timestamp,
                    image=frame.copy(),
                    is_keyframe=True,
                    features={"scene_change_score": diff_score if prev_frame is not None else 1.0}
                )
                keyframes.append(video_frame)
                
            prev_frame = gray_frame
            frame_number += 1
            
        self.keyframes = keyframes
        self.logger.info(f"Detected {len(keyframes)} visual keyframes")
        return keyframes
        
    def extract_frames_at_times(self, timestamps: List[float]) -> List[VideoFrame]:
        """
        Extract frames at specific timestamps.
        
        Args:
            timestamps: List of timestamps in seconds
            
        Returns:
            List of VideoFrame objects
        """
        if not self.cap:
            raise ValueError("Video not loaded. Call load_video() first.")
            
        frames = []
        
        for timestamp in timestamps:
            frame_number = int(timestamp * self.metadata.fps)
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, frame_number)
            
            ret, frame = self.cap.read()
            if ret:
                video_frame = VideoFrame(
                    frame_number=frame_number,
                    timestamp=timestamp,
                    image=frame.copy(),
                    is_keyframe=False
                )
                frames.append(video_frame)
                
        return frames
        
    def get_frame_at_time(self, timestamp: float) -> Optional[VideoFrame]:
        """Get a single frame at a specific timestamp."""
        frames = self.extract_frames_at_times([timestamp])
        return frames[0] if frames else None
        
    def analyze_motion(self, start_time: float, end_time: float) -> Dict[str, float]:
        """
        Analyze motion between two timestamps.
        
        Args:
            start_time: Start timestamp in seconds
            end_time: End timestamp in seconds
            
        Returns:
            Dictionary with motion analysis results
        """
        start_frame_num = int(start_time * self.metadata.fps)
        end_frame_num = int(end_time * self.metadata.fps)
        
        motion_vectors = []
        prev_gray = None
        
        for frame_num in range(start_frame_num, end_frame_num + 1):
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, frame_num)
            ret, frame = self.cap.read()
            
            if not ret:
                break
                
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            if prev_gray is not None:
                # Calculate optical flow
                flow = cv2.calcOpticalFlowPyrLK(
                    prev_gray, gray, 
                    np.array([[x, y] for x in range(0, gray.shape[1], 20) 
                             for y in range(0, gray.shape[0], 20)], dtype=np.float32).reshape(-1, 1, 2),
                    None
                )
                
                if flow[0] is not None:
                    motion_magnitude = np.mean(np.linalg.norm(flow[0] - flow[1], axis=2))
                    motion_vectors.append(motion_magnitude)
                    
            prev_gray = gray
            
        return {
            "average_motion": np.mean(motion_vectors) if motion_vectors else 0.0,
            "max_motion": np.max(motion_vectors) if motion_vectors else 0.0,
            "motion_variance": np.var(motion_vectors) if motion_vectors else 0.0
        }
        
    def close(self):
        """Release video capture resources."""
        if self.cap:
            self.cap.release()
            self.cap = None
