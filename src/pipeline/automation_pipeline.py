"""
Main automation pipeline that orchestrates the entire video enhancement process.
Handles loading media, analyzing keyframes, applying templates, and generating output.
"""

import sys
import numpy as np
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
import logging
from dataclasses import dataclass
import json
import subprocess
import tempfile

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.video_processor import VideoProcessor, VideoFrame
from core.audio_analyzer import AudioAnalyzer, AudioKeyframe
from core.animation_engine import AnimationEngine, AnimationCue, ManimAnimationScene
from templates.template_manager import TemplateManager
from templates.animation_template import AnimationTemplate, TriggerType
from cad.cad_animation import CADAssemblyScene, CADPartSpec

@dataclass
class ProcessingResult:
    """Result of the automation pipeline processing."""
    success: bool
    output_path: Optional[Path] = None
    animation_path: Optional[Path] = None
    error_message: Optional[str] = None
    processing_stats: Dict[str, Any] = None

class AutomationPipeline:
    """
    Main automation pipeline that processes video/audio files and generates
    enhanced videos with synchronized manim animations.
    """
    
    def __init__(self, output_dir: str = "output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        self.template_manager = TemplateManager()
        self.animation_engine = AnimationEngine(str(self.output_dir))
        
        self.logger = logging.getLogger(__name__)
        
        # Processing components
        self.video_processor: Optional[VideoProcessor] = None
        self.audio_analyzer: Optional[AudioAnalyzer] = None
        
    def process_media_file(self, 
                          media_path: str,
                          template_name: str = "Music Video",
                          output_name: Optional[str] = None) -> ProcessingResult:
        """
        Process a media file and generate enhanced video with animations.
        
        Args:
            media_path: Path to input video/audio file
            template_name: Name of animation template to use
            output_name: Custom output filename (optional)
            
        Returns:
            ProcessingResult with success status and output paths
        """
        media_path = Path(media_path)
        
        if not media_path.exists():
            return ProcessingResult(
                success=False,
                error_message=f"Media file not found: {media_path}"
            )
            
        # Get template
        template = self.template_manager.get_template(template_name)
        if not template:
            return ProcessingResult(
                success=False,
                error_message=f"Template not found: {template_name}"
            )
            
        try:
            self.logger.info(f"Starting processing of {media_path} with template '{template_name}'")
            
            # Step 1: Load and analyze media
            media_info = self._analyze_media(media_path)
            
            # Step 2: Extract keyframes
            keyframes = self._extract_keyframes(media_info)
            
            # Step 3: Apply template to generate animation cues
            animation_cues = self._apply_template(template, keyframes, media_info)
            
            # Step 4: Generate manim animation
            animation_path = self._generate_animation(animation_cues, media_info, output_name)
            
            # Step 5: Combine with original media
            final_output = self._combine_media_and_animation(
                media_path, animation_path, output_name
            )
            
            # Step 6: Generate processing stats
            stats = self._generate_stats(keyframes, animation_cues, media_info)
            
            return ProcessingResult(
                success=True,
                output_path=final_output,
                animation_path=animation_path,
                processing_stats=stats
            )
            
        except Exception as e:
            self.logger.error(f"Processing failed: {e}")
            return ProcessingResult(
                success=False,
                error_message=str(e)
            )

    def generate_animation_only(
        self,
        duration: float,
        template_name: str = "Music Video",
        output_name: Optional[str] = None,
        bpm: float = 120.0,
    ) -> ProcessingResult:
        """Generate a standalone animation (no input media).

        Synthesizes a simple timeline of beats and visual transitions using the
        selected template, then renders via Manim.

        Args:
            duration: Total duration in seconds.
            template_name: Name of template to drive cue types/params.
            output_name: Base filename for outputs.
            bpm: Synthetic beats per minute for timing.

        Returns:
            ProcessingResult with the animation video path.
        """
        try:
            template = self.template_manager.get_template(template_name)
            if not template:
                return ProcessingResult(
                    success=False,
                    error_message=f"Template not found: {template_name}"
                )

            # Build synthetic keyframes
            beat_interval = 60.0 / max(bpm, 1e-6)
            timestamps = np.arange(0.0, max(duration - 0.001, 0.0), beat_interval)

            # Minimal media_info stub
            media_info = {
                "path": Path(output_name or "standalone"),
                "type": "synthetic",
                "has_video": False,
                "has_audio": False,
                "audio_metadata": None,
                "video_metadata": None,
            }

            # Create simple keyframe dicts compatible with _apply_template()
            audio_keyframes = []
            for i, t in enumerate(timestamps):
                ak = AudioKeyframe(
                    timestamp=float(t),
                    keyframe_type="beat",
                    confidence=1.0,
                    features={"strength": 0.8, "beat_number": i, "tempo": bpm},
                )
                audio_keyframes.append(ak)

            # Periodic visual transitions every 5 seconds
            visual_keyframes = []
            step = 5.0
            for j, t in enumerate(np.arange(0.0, duration, step)):
                vf = VideoFrame(
                    timestamp=float(t),
                    frame_number=int(t * 30),
                    features={"scene_change_score": 0.6 if (j % 2 == 0) else 0.3},
                )
                visual_keyframes.append(vf)

            keyframes = {"audio": audio_keyframes, "visual": visual_keyframes}

            # Apply template to generate cues
            animation_cues = self._apply_template(template, keyframes, media_info)

            # Render
            animation_path = self._generate_animation(animation_cues, media_info, output_name or "standalone")

            stats = self._generate_stats(keyframes, animation_cues, media_info)
            stats["duration"] = duration

            return ProcessingResult(
                success=True,
                output_path=animation_path,
                animation_path=animation_path,
                processing_stats=stats,
            )
        except Exception as e:
            self.logger.error(f"Standalone generation failed: {e}")
            return ProcessingResult(success=False, error_message=str(e))

    def generate_cad_assembly(
        self,
        cad_files: List[str],
        output_name: str = "cad_assembly",
        mode: str = "assemble",
        duration: float = 10.0,
        part_names: Optional[List[str]] = None,
    ) -> ProcessingResult:
        """Render a standalone CAD assembly animation (no base media).

        Args:
            cad_files: List of paths to CAD files (e.g., stl/obj/ply/glb/gltf).
            output_name: Base name for the output video.
            mode: 'assemble' to converge parts, 'explode' to spread them.
            duration: Total animation duration in seconds.
            part_names: Optional names per part; falls back to file stems.
        """
        try:
            parts: List[CADPartSpec] = []
            for i, p in enumerate(cad_files):
                path = Path(p)
                name = None
                if part_names and i < len(part_names):
                    name = part_names[i]
                parts.append(CADPartSpec(path=path, name=name))

            # Render Manim scene to alpha webm for consistency
            file_stem = output_name + "_animation"
            out_path = self.output_dir / (file_stem + ".webm")
            scene = CADAssemblyScene(
                parts=parts,
                mode=mode,
                duration=duration,
                file_writer_config=dict(
                    write_to_movie=True,
                    output_directory=str(self.output_dir),
                    file_name=file_stem,
                    movie_file_extension=".webm",
                    video_codec="libvpx-vp9",
                    pixel_format="yuva420p",
                    quiet=True,
                ),
            )
            try:
                scene.set_background_color(background_color=(0, 0, 0), background_opacity=0)
            except Exception:
                pass
            scene.run()

            stats = {
                "type": "cad_assembly",
                "parts": [str(p) for p in cad_files],
                "mode": mode,
                "duration": duration,
            }
            return ProcessingResult(
                success=True,
                output_path=out_path,
                animation_path=out_path,
                processing_stats=stats,
            )
        except Exception as e:
            self.logger.error(f"CAD assembly generation failed: {e}")
            return ProcessingResult(success=False, error_message=str(e))
            
    def _analyze_media(self, media_path: Path) -> Dict[str, Any]:
        """Analyze media file and extract metadata."""
        media_info = {
            "path": media_path,
            "type": "unknown",
            "has_video": False,
            "has_audio": False
        }
        
        # Check file extension to determine type
        ext = media_path.suffix.lower()
        video_exts = {'.mp4', '.avi', '.mov', '.mkv', '.webm', '.flv'}
        audio_exts = {'.mp3', '.wav', '.flac', '.aac', '.ogg', '.m4a'}
        
        if ext in video_exts:
            media_info["type"] = "video"
            media_info["has_video"] = True
            media_info["has_audio"] = True  # Assume video has audio
        elif ext in audio_exts:
            media_info["type"] = "audio"
            media_info["has_audio"] = True
        else:
            # Try to determine by content
            try:
                # Try loading as video first
                self.video_processor = VideoProcessor(str(media_path))
                video_metadata = self.video_processor.load_video()
                media_info["type"] = "video"
                media_info["has_video"] = True
                media_info["has_audio"] = True
                media_info["video_metadata"] = video_metadata
            except:
                try:
                    # Try loading as audio
                    self.audio_analyzer = AudioAnalyzer(str(media_path))
                    audio_metadata = self.audio_analyzer.load_audio()
                    media_info["type"] = "audio"
                    media_info["has_audio"] = True
                    media_info["audio_metadata"] = audio_metadata
                except Exception as e:
                    raise ValueError(f"Could not determine media type: {e}")
                    
        # Load processors based on detected type
        if media_info["has_video"] and not self.video_processor:
            self.video_processor = VideoProcessor(str(media_path))
            media_info["video_metadata"] = self.video_processor.load_video()
            
        if media_info["has_audio"] and not self.audio_analyzer:
            # For video files, extract audio first
            if media_info["type"] == "video":
                audio_path = self._extract_audio_from_video(media_path)
                self.audio_analyzer = AudioAnalyzer(str(audio_path))
            else:
                self.audio_analyzer = AudioAnalyzer(str(media_path))
            media_info["audio_metadata"] = self.audio_analyzer.load_audio()
            
        return media_info
        
    def _extract_audio_from_video(self, video_path: Path) -> Path:
        """Extract audio track from video file."""
        audio_path = self.output_dir / f"{video_path.stem}_audio.wav"
        
        # Use ffmpeg to extract audio
        cmd = [
            "ffmpeg", "-i", str(video_path),
            "-vn", "-acodec", "pcm_s16le",
            "-ar", "44100", "-ac", "2",
            "-y", str(audio_path)
        ]
        
        try:
            subprocess.run(cmd, check=True, capture_output=True)
            return audio_path
        except subprocess.CalledProcessError as e:
            raise RuntimeError(f"Failed to extract audio: {e}")
            
    def _extract_keyframes(self, media_info: Dict[str, Any]) -> Dict[str, List]:
        """Extract keyframes from media."""
        keyframes = {
            "audio": [],
            "visual": []
        }
        
        # Extract audio keyframes
        if media_info["has_audio"] and self.audio_analyzer:
            audio_keyframes = self.audio_analyzer.get_all_keyframes()
            keyframes["audio"] = audio_keyframes
            self.logger.info(f"Extracted {len(audio_keyframes)} audio keyframes")
            
        # Extract visual keyframes
        if media_info["has_video"] and self.video_processor:
            visual_keyframes = self.video_processor.detect_visual_keyframes()
            keyframes["visual"] = visual_keyframes
            self.logger.info(f"Extracted {len(visual_keyframes)} visual keyframes")
            
        return keyframes
        
    def _apply_template(self, template: AnimationTemplate, 
                       keyframes: Dict[str, List], 
                       media_info: Dict[str, Any]) -> List[AnimationCue]:
        """Apply animation template to generate animation cues."""
        animation_cues = []
        
        # Process audio keyframes
        for audio_keyframe in keyframes["audio"]:
            trigger_type = self._map_audio_keyframe_to_trigger(audio_keyframe)
            context = self._create_audio_context(audio_keyframe)
            
            matching_rules = template.get_matching_rules(trigger_type, context)
            
            for rule in matching_rules:
                cue = self._create_animation_cue_from_rule(
                    rule, audio_keyframe.timestamp, context
                )
                if cue:
                    animation_cues.append(cue)
                    
        # Process visual keyframes
        for visual_keyframe in keyframes["visual"]:
            trigger_type = TriggerType.VISUAL_KEYFRAME
            context = self._create_visual_context(visual_keyframe)
            
            matching_rules = template.get_matching_rules(trigger_type, context)
            
            for rule in matching_rules:
                cue = self._create_animation_cue_from_rule(
                    rule, visual_keyframe.timestamp, context
                )
                if cue:
                    animation_cues.append(cue)
                    
        # Sort cues by timestamp
        animation_cues.sort(key=lambda x: x.timestamp)
        
        self.logger.info(f"Generated {len(animation_cues)} animation cues")
        return animation_cues
        
    def _map_audio_keyframe_to_trigger(self, keyframe: AudioKeyframe) -> TriggerType:
        """Map audio keyframe type to trigger type."""
        mapping = {
            "beat": TriggerType.BEAT,
            "onset": TriggerType.ONSET,
            "tempo_change": TriggerType.TEMPO_CHANGE,
            "silence": TriggerType.SILENCE
        }
        return mapping.get(keyframe.keyframe_type, TriggerType.BEAT)
        
    def _create_audio_context(self, keyframe: AudioKeyframe) -> Dict[str, Any]:
        """Create context dictionary for audio keyframe."""
        context = {
            "timestamp": keyframe.timestamp,
            "confidence": keyframe.confidence,
            "keyframe_type": keyframe.keyframe_type
        }
        
        # Add specific features based on keyframe type
        if keyframe.keyframe_type == "beat":
            context["strength"] = keyframe.features.get("strength", 0.5)
            context["min_strength"] = keyframe.features.get("strength", 0.5)
        elif keyframe.keyframe_type == "tempo_change":
            context["tempo"] = keyframe.features.get("tempo", 120)
        elif keyframe.keyframe_type == "silence":
            context["duration"] = keyframe.features.get("duration", 1.0)
            context["min_duration"] = keyframe.features.get("duration", 1.0)
            
        return context
        
    def _create_visual_context(self, keyframe: VideoFrame) -> Dict[str, Any]:
        """Create context dictionary for visual keyframe."""
        context = {
            "timestamp": keyframe.timestamp,
            "frame_number": keyframe.frame_number
        }
        
        if keyframe.features:
            context["change_score"] = keyframe.features.get("scene_change_score", 0.5)
            context["min_change_score"] = keyframe.features.get("scene_change_score", 0.5)
            
        return context
        
    def _create_animation_cue_from_rule(self, rule, timestamp: float, 
                                      context: Dict[str, Any]) -> Optional[AnimationCue]:
        """Create animation cue from template rule."""
        # Merge rule parameters with context-specific adjustments
        parameters = rule.parameters.copy()
        
        # Adjust parameters based on context
        if rule.trigger_type == TriggerType.BEAT:
            strength = context.get("strength", 0.5)
            if "scale_factor" in parameters:
                parameters["scale_factor"] *= (0.5 + strength)
            if "opacity" in parameters:
                parameters["opacity"] = min(1.0, parameters["opacity"] * (0.5 + strength))
                
        elif rule.trigger_type == TriggerType.VISUAL_KEYFRAME:
            change_score = context.get("change_score", 0.5)
            if "intensity" in parameters:
                parameters["intensity"] *= change_score
                
        # Create animation cue
        return AnimationCue(
            timestamp=timestamp,
            duration=parameters.get("duration", 1.0),
            animation_type=rule.animation_type.value,
            parameters=parameters,
            priority=rule.priority
        )
        
    def _generate_animation(self, animation_cues: List[AnimationCue], 
                          media_info: Dict[str, Any], 
                          output_name: Optional[str]) -> Path:
        """Generate manim animation from cues."""
        # Determine total duration
        if media_info["has_video"]:
            duration = media_info["video_metadata"].duration
        elif media_info["has_audio"]:
            duration = media_info["audio_metadata"].duration
        else:
            duration = max([cue.timestamp + cue.duration for cue in animation_cues])
            
        # Create output filename
        if output_name:
            animation_filename = f"{output_name}_animation.mp4"
        else:
            media_name = media_info["path"].stem
            animation_filename = f"{media_name}_animation.mp4"
            
        animation_path = self.output_dir / animation_filename
        
        # Render ManimGL scene with alpha channel using VP9 (webm) for overlay
        try:
            # Prefer a format with alpha for compositing
            file_stem = animation_path.stem
            animation_path = animation_path.with_suffix('.webm')
            scene = ManimAnimationScene(
                animation_cues, duration,
                file_writer_config=dict(
                    write_to_movie=True,
                    output_directory=str(self.output_dir),
                    file_name=file_stem,
                    movie_file_extension=".webm",
                    video_codec="libvpx-vp9",
                    pixel_format="yuva420p",
                    quiet=True,
                ),
            )
            # Transparent background for overlay
            try:
                scene.set_background_color(background_color=(0, 0, 0), background_opacity=0)
            except Exception:
                pass
            scene.run()
            self.logger.info(f"Rendered animation to {animation_path}")
        except Exception as e:
            raise RuntimeError(f"Manim rendering failed: {e}")
        
        return animation_path
        
    def _combine_media_and_animation(self, media_path: Path, 
                                   animation_path: Path,
                                   output_name: Optional[str]) -> Path:
        """Combine original media with generated animation."""
        # If the input has no video (audio-only), just return the animation (or consider adding audio later)
        if self.video_processor is None:
            return animation_path
        
        if output_name:
            output_filename = f"{output_name}_enhanced.mp4"
        else:
            output_filename = f"{media_path.stem}_enhanced.mp4"
            
        output_path = self.output_dir / output_filename
        
        # Compose using ffmpeg overlay filter (animation has alpha)
        # Keep original audio, overlay animation video on top
        cmd = [
            "ffmpeg",
            "-i", str(media_path),
            "-i", str(animation_path),
            "-filter_complex", "[0:v][1:v]overlay=shortest=1:format=auto",
            "-map", "0:a?",
            "-map", "[v]",
        ]
        # The above needs label [v], so adjust filter to name output
        cmd = [
            "ffmpeg",
            "-i", str(media_path),
            "-i", str(animation_path),
            "-filter_complex", "[0:v][1:v]overlay=shortest=1:format=auto[v]",
            "-map", "[v]",
            "-map", "0:a?",
            "-c:v", "libx264",
            "-pix_fmt", "yuv420p",
            "-y", str(output_path)
        ]
        try:
            subprocess.run(cmd, check=True, capture_output=True)
            self.logger.info(f"Combined output written to {output_path}")
        except subprocess.CalledProcessError as e:
            raise RuntimeError(f"FFmpeg overlay failed: {e.stderr.decode(errors='ignore') if e.stderr else e}")
        
        return output_path
        
    def _generate_stats(self, keyframes: Dict[str, List], 
                       animation_cues: List[AnimationCue],
                       media_info: Dict[str, Any]) -> Dict[str, Any]:
        """Generate processing statistics."""
        stats = {
            "media_type": media_info["type"],
            "duration": 0,
            "keyframes": {
                "audio": len(keyframes["audio"]),
                "visual": len(keyframes["visual"]),
                "total": len(keyframes["audio"]) + len(keyframes["visual"])
            },
            "animation_cues": {
                "total": len(animation_cues),
                "by_type": {}
            }
        }
        
        # Get duration
        if media_info["has_video"]:
            stats["duration"] = media_info["video_metadata"].duration
        elif media_info["has_audio"]:
            stats["duration"] = media_info["audio_metadata"].duration
            
        # Count animation cues by type
        for cue in animation_cues:
            cue_type = cue.animation_type
            stats["animation_cues"]["by_type"][cue_type] = \
                stats["animation_cues"]["by_type"].get(cue_type, 0) + 1
                
        return stats
        
    def batch_process(self, media_files: List[str], 
                     template_name: str = "Music Video") -> List[ProcessingResult]:
        """Process multiple media files with the same template."""
        results = []
        
        for media_file in media_files:
            self.logger.info(f"Processing {media_file}")
            result = self.process_media_file(media_file, template_name)
            results.append(result)
            
            # Reset processors for next file
            self.video_processor = None
            self.audio_analyzer = None
            
        return results
        
    def get_available_templates(self) -> List[str]:
        """Get list of available templates."""
        return self.template_manager.list_templates()
        
    def create_preview(self, media_path: str, 
                      template_name: str,
                      duration: float = 30.0) -> ProcessingResult:
        """Create a preview of the first 30 seconds."""
        # This would create a shortened version for quick preview
        self.logger.info(f"Creating preview for {media_path}")
        return self.process_media_file(media_path, template_name)
