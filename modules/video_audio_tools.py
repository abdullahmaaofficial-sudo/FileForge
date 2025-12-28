from moviepy import VideoFileClip,concatenate_videoclips,AudioFileClip,concatenate_audioclips
from moviepy.audio.fx.MultiplyVolume import MultiplyVolume 
import uuid
import os

def get_user_friendly_error(exception):
    """Convert technical exceptions to user-friendly messages"""
    error_str = str(exception).lower()
    
    # Permission errors
    if 'permission' in error_str or 'access' in error_str:
        return "File access denied. Please check file permissions."
    
    # File format errors
    elif 'decode' in error_str or 'invalid' in error_str or 'corrupt' in error_str:
        return "Invalid or corrupted file format."
    
    # Codec errors
    elif 'codec' in error_str:
        return "Unsupported video/audio codec."
    
    # Memory errors
    elif 'memory' in error_str or 'size' in error_str:
        return "File is too large to process."
    
    # File not found
    elif 'not found' in error_str or 'no such file' in error_str:
        return "File not found on server."
    
    # Audio/video specific
    elif 'audio' in error_str and 'stream' in error_str:
        return "No audio stream found in video."
    
    # Generic fallback with limited technical details
    else:
        # Limit error message length and remove sensitive paths
        clean_error = str(exception).split('\n')[0][:100]
        return f"Processing failed: {clean_error}"

class video_tools:

    def __init__(self,paths,output_folder,extension = None):
        self.multiple_paths = paths
        self.extension = extension
        self.temp_folder = output_folder
        os.makedirs(self.temp_folder,exist_ok=True)
        
    def video_to_audio(self):
        videos_output = {}
        failed_files = []
        error = []

        
        for path , original_filename in self.multiple_paths.items():
            if not os.path.exists(path):
                print(f"Path doesn't exists!: {path}")
                error.append(f"File path does not exist: {original_filename}")
                continue

            filename = os.path.splitext(os.path.basename(original_filename))[0]
            if self.extension is None:
                output_path = os.path.join(self.temp_folder, f"{filename}.mp3")
            else:
                output_path = os.path.join(self.temp_folder, f"{filename}.{self.extension}")

            try:
                video = VideoFileClip(path)
                if video.audio is None:
                    print(f"⚠️ No audio track found in: {path}")
                    failed_files.append({
                        'file': original_filename, 
                        'error': "No audio track found in video."
                    })
                    video.close()
                    continue

                audio = video.audio

                ext = os.path.splitext(output_path)[1]
                codec_map = {
                    '.mp3': 'libmp3lame',
                    '.wav': 'pcm_s16le',
                    '.aac': 'aac',
                    '.m4a': 'aac',
                    '.ogg': 'libvorbis',
                    '.flac': 'flac'
                }
                codec = codec_map.get(ext , "libmp3lame")

                audio.write_audiofile(output_path, codec = codec , bitrate = '192k')

                video.close()
                audio.close()

                print(f"✅ File Successfully converted: {output_path}")

                id = uuid.uuid4().hex
                videos_output.update({id:output_path})

            except Exception as e:
                print(f"An error occurred during conversion {path}: {e}")
                failed_files.append({
                    'file': original_filename, 
                    'error': get_user_friendly_error(e)
                })
        
        if videos_output:
            print(f"\nTotal converted: {len(videos_output)} file(s)")
            return {
                    "status": 'success',
                    "successful_files": videos_output,
                    "failed_files": failed_files,
                    "error": error
                }
        else:
            print("No file were converted!")
            error.append("No files were converted.")
            return {
                    "status": 'failed',
                    "successful_files": videos_output,
                    "failed_files": failed_files,
                    "error": error
                }
        
    def combined_clips(self):
        valid_clips = []
        failed_files = []
        error = []

        for val , original_filename in self.multiple_paths.items():
            if not os.path.exists(val):
                print(f"Path doesn't exists {val}")
                error.append(f"File path does not exist: {original_filename}")
                continue

            try:
                clip = VideoFileClip(val)
                if clip.duration > 0.5:
                    clip = clip.subclipped(0, clip.duration - 0.5)

                if valid_clips:
                    clip = clip.resized(valid_clips[0].size)
                valid_clips.append(clip)
            except Exception as e:
                print(f"Failed to load video '{val}': {e}")
                failed_files.append({
                    'file': original_filename, 
                    'error': get_user_friendly_error(e)
                })

        if len(valid_clips) >= 2:
            video_num = uuid.uuid4().hex
            output_path = os.path.join(self.temp_folder, f'merged_video_{video_num}.mp4')

            max_fps = max(clip.fps for clip in valid_clips)
            try:
                final_clip = concatenate_videoclips(valid_clips, method = 'compose')
                final_clip.write_videofile(
                    output_path,
                    codec='libx264',
                    audio_codec='aac',
                    fps=max_fps,  # Set consistent FPS
                    preset='slow',
                    bitrate='10000k'
                )

                print(f"Video merged successfully ✅ at {max_fps}fps ")
                id = uuid.uuid4().hex
                return {
                        "status": 'success',
                        "successful_files": {id:output_path},
                        "failed_files": failed_files,
                        "error": error
                    }
            
            except Exception as e:
                print(f"Something happen try again: {e}")
                error.append(get_user_friendly_error(e))
                return {
                        "status": 'failed',
                        "successful_files": {},
                        "failed_files": failed_files,
                        "error": error
                    }
            finally:
                # Clean up resources
                final_clip.close()
                for clip in valid_clips:
                    clip.close()
        else:
            print("Need at least 2 valid video paths to merge!")
            error.append("At least 2 valid video clips are required to merge.")
            return {
                    "status": 'failed',
                    "successful_files": [],
                    "failed_files": failed_files,
                    "error": error
                }
        
    def change_videoFormat(self):
        converted_video = {}
        failed_files = []
        error = []
       
        for path , original_filename in self.multiple_paths.items():
            if not os.path.exists(path):
                print(f"Path doesn't exists!: {path}")
                error.append(f"File path does not exist: {original_filename}")
                continue

            filename = os.path.splitext(os.path.basename(original_filename))[0]
            output_path = os.path.join(self.temp_folder, f"{filename}.{self.extension}")

            try:
                video = VideoFileClip(path)

                codec_map = {
                "mp4": "libx264",
                "avi": "png",
                "webm": "libvpx",
                "mov": "libx264",
                "mkv": "libx264"
                }
                codec = codec_map.get(self.extension, "libx264")

                video.write_videofile(output_path , codec = codec)
                video.close()

                print(f"✅ File converted successfully: {output_path}")

                id = uuid.uuid4().hex
                converted_video.update({id:output_path})
            except Exception as e:
                print(f"Error occured while changing format {path}: {e}")
                failed_files.append({
                    'file': original_filename, 
                    'error': get_user_friendly_error(e)
                })
        
        if converted_video:
            print(f"\nTotal converted: {len(converted_video)} file(s)")
            return {
                    "status": 'success',
                    "successful_files": converted_video,
                    "failed_files": failed_files,
                    "error": error
                }
        else:
            print("No file were converted!")
            error.append("No files were converted.")
            return {
                    "status": 'failed',
                    "successful_files": converted_video,
                    "failed_files": failed_files,
                    "error": error
                }
        
    def change_videoResolution(self, resolution):
        output_files = {}
        failed_files = []
        error = []

        presets = {
            "480p": (854, 480),
            "720p": (1280, 720),
            "1080p": (1920, 1080),
            "4k": (3840, 2160)
        }

        if resolution.lower() in presets:
            width,height = presets[resolution.lower()]

        
        for path , original_filename in self.multiple_paths.items():
            if not os.path.exists(path):
                print(f"Path does not exist: {path}")
                error.append(f"File path does not exist: {original_filename}")
                continue
            base,ext = os.path.splitext(original_filename)
            filename = os.path.basename(base)
            output_path = os.path.join(self.temp_folder,f"{filename}_{resolution}{ext}")

            try:
                video = VideoFileClip(path)
                resized = video.resized(new_size=(width, height))

                resized.write_videofile(
                    output_path,
                    codec="libx264",
                    audio_codec="aac"
                )

                video.close()
                resized.close()

                print(f"✅ Resolution changed: {output_path}")

                id = uuid.uuid4().hex
                output_files.update({id:output_path})

            except Exception as e:
                print(f"Error processing {path}: {e}")
                failed_files.append({
                    'file': original_filename, 
                    'error': get_user_friendly_error(e)
                })
                
        if output_files:
            print(f"\n✅ Total resized videos: {len(output_files)}")
            return {
                    "status": 'success',
                    "successful_files": output_files,
                    "failed_files": failed_files,
                    "error": error
                }
        else:
            print("\nNo video changed!")
            error.append("No videos were processed.")
            return {
                    "status": 'failed',
                    "successful_files": output_files,
                    "failed_files": failed_files,
                    "error": error
                }

class audio_tools:

    def __init__(self,paths,output_folder,extension = None):
        self.multiple_paths = paths
        self.extension = extension
        self.temp_folder = output_folder
        os.makedirs(self.temp_folder,exist_ok=True)

    def combined_audio(self):
        valid_audio = []
        failed_files = []
        error = []

        for val , original_filename in self.multiple_paths.items():
            if not os.path.exists(val):
                print(f"Path didn't exists {val}")
                error.append(f"File path does not exist: {original_filename}")
                continue

            try:
                audio = AudioFileClip(val)
                valid_audio.append(audio)
            except Exception as e:
                print(f"Failed to load audio '{val}': {e}")
                failed_files.append({
                    'file': original_filename, 
                    'error': get_user_friendly_error(e)
                })              

        if len(valid_audio) >= 2:
            audio_num = uuid.uuid4().hex
            output_path = os.path.join(self.temp_folder, f'merged_audio_{audio_num}.mp3')

            try:
                final_audio = concatenate_audioclips(valid_audio)
                final_audio.write_audiofile(output_path)
                print("Audio merged successfully ✅")
                id = uuid.uuid4().hex
                return {
                    "status": 'success',
                    "successful_files": {id:output_path},
                    "failed_files": failed_files,
                    "error": error
                }
                
            except Exception as e:
                print(f"Merging failed try again: {e}")
                error.append(get_user_friendly_error(e))
                return {
                    "status": 'failed',
                    "successful_files": {},
                    "failed_files": failed_files,
                    "error": error
                }
                
            finally:
                # Clean up resources
                final_audio.close()
                for clip in valid_audio:
                    clip.close()
        else:
            print("Need at least 2 valid audio paths to merge!")
            error.append("At least 2 valid audio files are required to merge.")
            return {
                    "status": 'failed',
                    "successful_files": {},
                    "failed_files": failed_files,
                    "error": error
                }

    def change_audioFormat(self):
        converted_audio = {}
        failed_files = []
        error = []
  
        for path , origianl_filename in self.multiple_paths.items():
            if not os.path.exists(path):
                print(f"Path doesn't exists!: {path}")
                error.append(f"File path does not exist: {origianl_filename}")
                continue

            filename = os.path.splitext(os.path.basename(origianl_filename))[0]
            output_path = os.path.join(self.temp_folder,f"{filename}.{self.extension}")

            try:
                audio = AudioFileClip(path)

                codec_map = {
                '.mp3': 'libmp3lame',
                '.wav': 'pcm_s16le',
                '.aac': 'aac',
                '.m4a': 'aac',
                '.ogg': 'libvorbis',
                '.flac': 'flac'
                }
                codec = codec_map.get(self.extension.lower(), 'libmp3lame')
                audio.write_audiofile(output_path, codec = codec , bitrate = "192k")
                audio.close()
                    
                print(f"✅ File converted successfully: {output_path}")

                id = uuid.uuid4().hex
                converted_audio.update({id:output_path})
            except Exception as e:
                print(f"Error occured while changing format {path}: {e}")
                failed_files.append({
                    'file': origianl_filename, 
                    'error': get_user_friendly_error(e)
                })
        
        if converted_audio:
            print(f"\nTotal converted: {len(converted_audio)} file(s)")
            return {
                    "status": 'success',
                    "successful_files": converted_audio,
                    "failed_files": failed_files,
                    "error": error
                }
        else:
            print("No file were converted!")
            error.append("No files were converted.")
            return {
                    "status": 'failed',
                    "successful_files": converted_audio,
                    "failed_files": failed_files,
                    "error": error
                }

    def change_audioVolume(self, volume_factor=1.0):
        """
        Change the volume of audio in audio/video files.
        volume_factor = 1.0 (original), 2.0 (double volume), 0.5 (half volume)
        """
        
        if volume_factor <= 0:
            print("❌ Error: Volume factor must be a positive number!")
            return {
                "status": 'failed',
                "successful_files": [],
                "failed_files": [],
                "error": ["Volume factor must be a positive number."]
            }

        volume_changed_files = {}
        failed_files = []
        error = []

        audio_exts = [".mp3", ".wav", ".aac", ".m4a", ".ogg", ".flac"]
        video_exts = [".mp4", ".avi", ".mov", ".mkv", ".webm"]

        for path , original_filename in self.multiple_paths.items():
            if not os.path.exists(path):
                print(f"❌ Path doesn't exist: {path}")
                error.append(f"File path does not exist: {original_filename}")
                continue

            filename, ext = os.path.splitext(os.path.basename(original_filename))
            ext = ext.lower()
            output_path = os.path.join(self.temp_folder, f"{filename}_vol{volume_factor}{ext}")

            try:
                if ext in audio_exts:
                    # Process audio file
                    audio = AudioFileClip(path)
                    new_audio = audio.with_effects([MultiplyVolume(volume_factor)])
                        
                    codec_map = {
                        '.mp3': 'libmp3lame',
                        '.wav': 'pcm_s16le',
                        '.aac': 'aac',
                        '.m4a': 'aac',
                        '.ogg': 'libvorbis',
                        '.flac': 'flac'
                    }
                    codec = codec_map.get(ext, 'libmp3lame')
                        
                    new_audio.write_audiofile(output_path, codec=codec)
                    audio.close()
                    new_audio.close()
                        
                    print(f"🔊 Audio volume changed: {output_path}")
                    id = uuid.uuid4().hex
                    volume_changed_files.update({id:output_path})

                elif ext in video_exts:
                    # Process video file
                    video = VideoFileClip(path)

                    if video.audio is None:
                        print(f"⚠️ No audio found in video: {path}")
                        failed_files.append({
                            'file': original_filename, 
                            'error': 'No audio track found in video.'
                        })
                        video.close()
                        continue

                    # Change audio volume
                    new_audio = video.audio.with_effects([MultiplyVolume(volume_factor)])
                        
                    # Create new video with modified audio
                    new_video = video.with_audio(new_audio)
                    new_video.write_videofile(
                        output_path,
                        codec='libx264',
                        audio_codec='aac'
                    )
                    
                    video.close()
                    new_video.close()

                    print(f"🔊 Video audio volume changed: {output_path}")
                    id = uuid.uuid4().hex
                    volume_changed_files.update({id:output_path})

                else:
                    print(f"❌ Unsupported file type: {path}")
                    failed_files.append({
                        'file': original_filename, 
                        'error': 'Unsupported file type.'
                    })
                    continue

            except Exception as e:
                print(f"❌ Error processing {path}: {e}")
                failed_files.append({
                    'file': original_filename, 
                    'error': get_user_friendly_error(e)
                })

        if volume_changed_files:
            print(f"\n✅ Total files processed: {len(volume_changed_files)}")
            return {
                    "status": 'success',
                    "successful_files": volume_changed_files,
                    "failed_files": failed_files,
                    "error": error
                }
        else:
            print("\n⚠️ No files were processed.")
            error.append("No files were processed.")
            return {
                    "status": 'failed',
                    "successful_files": volume_changed_files,
                    "failed_files": failed_files,
                    "error": error
                }