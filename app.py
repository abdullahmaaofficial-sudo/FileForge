from flask import Flask, session, render_template, send_file, request, jsonify
from modules.video_audio_tools import video_tools, audio_tools
from modules.pdf_doc_tools import pdf_tools, document_tools
from werkzeug.utils import secure_filename
from threading import Thread
from io import BytesIO
import zipfile
import secrets
import shutil
import time
import uuid
import os

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', secrets.token_hex(32))  # Better secret key handling

# Session configuration
app.config['PERMANENT_SESSION_LIFETIME'] = 3600 
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024  # 500MB max upload

UPLOAD_FOLDER = os.path.join('static', 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

ALLOWED_EXTENSIONS = {
    'video': {'mp4', 'mkv', 'mov', 'avi', 'webm', 'flv', 'mpeg', 'mpg', '3gp', 'wmv', 'm4v', 'ogv'},
    'audio': {'mp3', 'wav', 'aac', 'm4a', 'ogg', 'flac', 'wma', 'opus', 'oga'},
    'document': {'pdf', 'docx', 'doc', 'txt', 'md', 'csv', 'json', 'jsonl'},
    'image': {'jpg', 'jpeg', 'png', 'gif', 'bmp', 'tiff'}
}

def allowed_file(filename, file_type=None):
    """Check if file extension is allowed"""
    if '.' not in filename:
        return False
    
    ext = filename.rsplit('.', 1)[1].lower()
    
    if file_type:
        return ext in ALLOWED_EXTENSIONS.get(file_type, set())
    
    all_extensions = set()
    for extensions in ALLOWED_EXTENSIONS.values():
        all_extensions.update(extensions)
    
    return ext in all_extensions

def get_user_folders():
    if 'user-id' not in session:
        session['user-id'] = secrets.token_hex(16)
        session.permanent = True

    user_folder = os.path.join(UPLOAD_FOLDER, session['user-id'])
    input_folder = os.path.join(user_folder, 'input')
    output_folder = os.path.join(user_folder, 'output')

    os.makedirs(user_folder, exist_ok=True)
    os.makedirs(input_folder, exist_ok=True)
    os.makedirs(output_folder, exist_ok=True)

    session['input-folder'] = input_folder
    session['output-folder'] = output_folder
    
    return {
        'user-folder': user_folder,
        'input-folder': input_folder,
        'output-folder': output_folder
    }

@app.route('/')
def index_file():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_files():
    try:
        uploaded_files = {}
        rejected_files = []

        files = request.files.getlist('user-files')

        if not files or files[0].filename == '':
            return jsonify({
                'status': 'failed',
                'error': 'No files uploaded.'
            }), 400

        folders = get_user_folders()

        for file in files:
            if not file or file.filename == '':
                continue

            original_filename = secure_filename(file.filename)
            
            if not original_filename:
                rejected_files.append({'file': file.filename, 'error': 'Invalid filename'})
                continue
                
            extension = os.path.splitext(original_filename)[1]

            if not allowed_file(original_filename):
                rejected_files.append({'file': original_filename, 'ext': extension, 'error': 'File type not allowed'})
                continue
            
            try:
                unique_filename = f"{uuid.uuid4().hex}{extension}"
                file_path = os.path.join(folders['input-folder'], unique_filename)
                
                file.save(file_path)
                uploaded_files[unique_filename] = original_filename
            except Exception as e:
                print(f"Error saving file {original_filename}: {e}")
                rejected_files.append({'file': original_filename, 'error': 'Failed to save file'})

        if not uploaded_files:
            return jsonify({
                'status': 'failed',
                'error': 'No valid files were uploaded.',
                'invalid_files': rejected_files
            }), 400

        return jsonify({
            'status': 'success',
            'files_mapping': uploaded_files,
            'invalid_files': rejected_files
        })
        
    except Exception as e:
        print(f"Upload error: {e}")
        return jsonify({
            'status': 'failed',
            'error': 'An error occurred during upload. Please try again.'
        }), 500

@app.route('/process/<tool_name>', methods=["POST"])
def process_files(tool_name):
    try:
        notExists_files = []
        valid_files = {}

        ToProcessDic = request.get_json(silent=True)

        if not ToProcessDic or not isinstance(ToProcessDic, dict):
            return jsonify({'status': 'failed', 'error': 'Invalid request data'}), 400

        if 'input-folder' not in session:
            return jsonify({'status': 'failed', 'error': 'Session expired. Please upload files again.'}), 401
        
        files = ToProcessDic.get('files_mapping', {})
        needed_arg = ToProcessDic.get('needed_arg')

        if not files:
            return jsonify({'status': 'failed', 'error': 'No files provided'}), 400

        for unique_filename, original_filename in files.items():
            path_Inserver = os.path.join(session['input-folder'], unique_filename)

            if not os.path.exists(path_Inserver):
                notExists_files.append(original_filename)
                continue

            valid_files[path_Inserver] = original_filename
            
        if not valid_files:
            return jsonify({
                'status': 'failed',
                'error': 'No files exist on server. Please upload files again.',
                'files': notExists_files
            }), 404
        
        output_folder = session['output-folder']

        # Tool routing with error handling
        try:
            # PDF Tools
            if tool_name == 'combine_pdf':
                tool = pdf_tools(paths=valid_files, output_folder=output_folder)
                results = tool.merged_pdf()
            elif tool_name == 'images_to_pdf':
                tool = pdf_tools(paths=valid_files, output_folder=output_folder)
                results = tool.images_to_pdf()
            elif tool_name == 'pdf_to_images':
                tool = pdf_tools(paths=valid_files, output_folder=output_folder)
                results = tool.pdf_to_images()
            elif tool_name == 'pdf_to_docx':
                tool = pdf_tools(paths=valid_files, output_folder=output_folder)
                results = tool.pdf_to_docx()
            elif tool_name == 'pdf_to_text':
                tool = pdf_tools(paths=valid_files, output_folder=output_folder)
                results = tool.PDF_TO_TXT()
            # Document Tools
            elif tool_name == 'docx_to_pdf':
                tool = document_tools(paths=valid_files, output_folder=output_folder)
                results = tool.docx_to_pdf()
            elif tool_name == 'text_to_pdf':
                tool = document_tools(paths=valid_files, output_folder=output_folder)
                results = tool.TXT_to_PDF()
            elif tool_name == 'markdown_to_html':
                tool = document_tools(paths=valid_files, output_folder=output_folder)
                results = tool.markdown_to_html()
            elif tool_name == 'json_to_csv':
                tool = document_tools(paths=valid_files, output_folder=output_folder)
                results = tool.JSON_to_CSV()
            elif tool_name == 'csv_to_json':
                tool = document_tools(paths=valid_files, output_folder=output_folder)
                results = tool.CSV_to_JSON()
            elif tool_name == 'csv_to_jsonl':
                tool = document_tools(paths=valid_files, output_folder=output_folder)
                results = tool.CSV_to_JSONL()
            # Video Tools
            elif tool_name == 'video_to_audio':
                tool = video_tools(paths=valid_files, output_folder=output_folder, extension=needed_arg)
                results = tool.video_to_audio()
            elif tool_name == 'combine_video_clips':
                tool = video_tools(paths=valid_files, output_folder=output_folder)
                results = tool.combined_clips()
            elif tool_name == 'change_video_format':
                tool = video_tools(paths=valid_files, output_folder=output_folder, extension=needed_arg)
                results = tool.change_videoFormat()
            elif tool_name == 'change_video_resolution':
                tool = video_tools(paths=valid_files, output_folder=output_folder)
                results = tool.change_videoResolution(resolution=needed_arg)
            # Audio Tools
            elif tool_name == 'combine_audio':
                tool = audio_tools(paths=valid_files, output_folder=output_folder)
                results = tool.combined_audio()
            elif tool_name == 'change_audio_format':
                tool = audio_tools(paths=valid_files, output_folder=output_folder, extension=needed_arg)
                results = tool.change_audioFormat()
            elif tool_name == 'change_audio_volume':
                tool = audio_tools(paths=valid_files, output_folder=output_folder)
                results = tool.change_audioVolume(volume_factor=needed_arg)
            else:
                return jsonify({'status': 'failed', 'error': 'Tool does not exist'}), 404

        except Exception as tool_error:
            print(f"Tool processing error: {tool_error}")
            return jsonify({
                'status': 'failed',
                'error': f'Processing failed: {str(tool_error)[:100]}'
            }), 500

        session['indicator'] = results.get('indicator')
        session["processed-files"] = results.get('successful_files', {})
        
        return jsonify(results)
        
    except Exception as e:
        print(f"Process error: {e}")
        return jsonify({
            'status': 'failed',
            'error': 'An error occurred during processing. Please try again.'
        }), 500

@app.route('/download-file/<file_id>')
def download_file(file_id):
    try:
        if 'output-folder' not in session or 'processed-files' not in session:
            return jsonify({'status': 'failed', 'error': 'Session expired.'}), 401

        processed_files = session['processed-files']

        if file_id not in processed_files:
            return jsonify({'status': 'failed', 'error': 'File not found.'}), 404

        file_path = processed_files[file_id]
        
        if not os.path.exists(file_path):
            return jsonify({
                'status': 'failed',
                'error': "File does not exist on server."
            }), 404

        output_folder = os.path.abspath(session['output-folder'])
        file_path_abs = os.path.abspath(file_path)
        
        if not file_path_abs.startswith(output_folder):
            return jsonify({'error': 'Invalid file access'}), 403

        filename = os.path.basename(file_path)

        return send_file(
            file_path_abs,
            as_attachment=True,
            download_name=filename,
            mimetype='application/octet-stream'
        )
    except Exception as e:
        print(f"Download error: {e}")
        return jsonify({'status': 'failed', 'error': 'Download failed'}), 500

@app.route('/download-all')
def download_all_files():
    try:
        if 'processed-files' not in session or 'output-folder' not in session:
            return jsonify({'status': 'failed', 'error': 'Session expired'}), 401

        # Handle special case for pdf_to_images (folders)
        if session.get('indicator') == "tool-exception":
            folder_dic = session.get('processed-files', {})
            
            if not folder_dic:
                return jsonify({'status': 'failed', 'error': 'No files to download'}), 404

            zip_in_memory = BytesIO()

            with zipfile.ZipFile(zip_in_memory, 'w', zipfile.ZIP_DEFLATED) as zip_file:
                for folder_id, folder in folder_dic.items():
                    if not os.path.exists(folder):
                        continue

                    files = os.listdir(folder)
                    for filename in files:
                        file_path = os.path.join(folder, filename)
                        if os.path.exists(file_path) and os.path.isfile(file_path):
                            zip_file.write(file_path, arcname=filename)

            if zip_in_memory.tell() == 0:
                return jsonify({'status': 'failed', 'error': 'No files to download'}), 404

            zip_in_memory.seek(0)

            return send_file(
                zip_in_memory,
                mimetype='application/zip',
                as_attachment=True,
                download_name='processed_files.zip'
            )

        # Handle regular files
        files = session['processed-files']
        
        if not files:
            return jsonify({'status': 'failed', 'error': 'No files to download'}), 404

        zip_in_memory = BytesIO()

        with zipfile.ZipFile(zip_in_memory, 'w', zipfile.ZIP_DEFLATED) as zip_file:
            for file_id, file in files.items():
                if os.path.exists(file) and os.path.isfile(file):
                    zip_file.write(file, arcname=os.path.basename(file))

        if zip_in_memory.tell() == 0:
            return jsonify({'status': 'failed', 'error': 'No files to download'}), 404

        zip_in_memory.seek(0)

        return send_file(
            zip_in_memory,
            mimetype='application/zip',
            as_attachment=True,
            download_name='processed_files.zip'
        )
    except Exception as e:
        print(f"Download all error: {e}")
        return jsonify({'status': 'failed', 'error': 'Failed to create zip file'}), 500

def cleanup_old_files(upload_folder, retention_hours=1):
    """Delete user folders older than specified hours."""
    try:
        if not os.path.exists(upload_folder):
            print(f"Upload folder doesn't exist: {upload_folder}")
            return
        
        current_time = time.time()
        cutoff_time = current_time - (retention_hours * 3600)
        deleted_count = 0
        
        for user_folder in os.listdir(upload_folder):
            folder_path = os.path.join(upload_folder, user_folder)
            
            if not os.path.isdir(folder_path):
                continue
            
            try:
                folder_mtime = os.path.getmtime(folder_path)
                
                if folder_mtime < cutoff_time:
                    shutil.rmtree(folder_path)
                    deleted_count += 1
                    print(f"âœ“ Deleted old folder: {user_folder}")
            except Exception as e:
                print(f"Error deleting folder {user_folder}: {e}")
        
        if deleted_count > 0:
            print(f"Cleanup: Deleted {deleted_count} old user folders")
            
    except Exception as e:
        print(f"Cleanup error: {e}")

def start_cleanup_scheduler(upload_folder, retention_hours=1, interval_minutes=20):
    """Start background thread for periodic cleanup."""
    def cleanup_loop():
        while True:
            try:
                cleanup_old_files(upload_folder, retention_hours)
                time.sleep(interval_minutes * 60)
            except Exception as e:
                print(f"Cleanup loop error: {e}")
                time.sleep(60)  # Wait 1 minute before retrying
    
    cleanup_thread = Thread(target=cleanup_loop, daemon=True)
    cleanup_thread.start()
    print(f"âœ“ Cleanup scheduler started: Running every {interval_minutes} minutes")

@app.errorhandler(404)
def not_found(e):
    return jsonify({'status': 'failed', 'error': 'Resource not found'}), 404

@app.errorhandler(500)
def internal_error(e):
    return jsonify({'status': 'failed', 'error': 'Internal server error'}), 500

@app.errorhandler(413)
def request_entity_too_large(e):
    return jsonify({'status': 'failed', 'error': 'File too large. Maximum size is 500MB'}), 413

if __name__ == "__main__":
    # Start automatic cleanup
    start_cleanup_scheduler(UPLOAD_FOLDER, retention_hours=1, interval_minutes=20)
    app.run(host="0.0.0.0", port=5000, debug=True)