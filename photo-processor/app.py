from flask import Flask, render_template, request, jsonify, send_file, session
import os
import json
from datetime import datetime
from pathlib import Path
from werkzeug.utils import secure_filename
import secrets
import shutil

# Import our custom processors
from processors.basic import BasicProcessor
from processors.ai_enhance import AIEnhancer
from processors.instagram import InstagramOptimizer

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB max file size

# Configuration
UPLOAD_FOLDER = Path('static/uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'tiff', 'webp', 'dng', 'raw'}
DROPBOX_BASE = Path.home() / 'Dropbox/DroneFootage'

# Ensure upload directory exists
UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    """Main UI page"""
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    """Handle file uploads via drag-drop or file input"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    if file and allowed_file(file.filename):
        # Generate unique filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = secure_filename(file.filename)
        name, ext = os.path.splitext(filename)
        unique_filename = f"{name}_{timestamp}{ext}"

        # Save file
        filepath = UPLOAD_FOLDER / unique_filename
        file.save(str(filepath))

        # Store in session for tracking
        if 'uploaded_files' not in session:
            session['uploaded_files'] = []
        session['uploaded_files'].append(unique_filename)
        session.modified = True

        return jsonify({
            'success': True,
            'filename': unique_filename,
            'url': f'/static/uploads/{unique_filename}'
        })

    return jsonify({'error': 'Invalid file type'}), 400

@app.route('/process', methods=['POST'])
def process_image():
    """Apply manual adjustments to image"""
    data = request.json
    filename = data.get('filename')
    adjustments = data.get('adjustments', {})

    if not filename:
        return jsonify({'error': 'No filename provided'}), 400

    filepath = UPLOAD_FOLDER / filename
    if not filepath.exists():
        return jsonify({'error': 'File not found'}), 404

    try:
        processor = BasicProcessor()

        # Apply adjustments
        processed_path = processor.process(
            str(filepath),
            brightness=adjustments.get('brightness', 0),
            contrast=adjustments.get('contrast', 0),
            saturation=adjustments.get('saturation', 0),
            sharpness=adjustments.get('sharpness', 0),
            highlights=adjustments.get('highlights', 0),
            shadows=adjustments.get('shadows', 0),
            temperature=adjustments.get('temperature', 0),
            tint=adjustments.get('tint', 0)
        )

        # Generate processed filename
        name, ext = os.path.splitext(filename)
        processed_filename = f"{name}_processed{ext}"
        processed_url = f'/static/uploads/{processed_filename}'

        return jsonify({
            'success': True,
            'processed_url': processed_url,
            'filename': processed_filename
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/ai-enhance', methods=['POST'])
def ai_enhance():
    """Process image based on AI text prompt"""
    data = request.json
    filename = data.get('filename')
    prompt = data.get('prompt')

    if not filename or not prompt:
        return jsonify({'error': 'Filename and prompt required'}), 400

    filepath = UPLOAD_FOLDER / filename
    if not filepath.exists():
        return jsonify({'error': 'File not found'}), 404

    try:
        enhancer = AIEnhancer()

        # Process with AI
        adjustments, processed_path = enhancer.enhance_from_prompt(
            str(filepath),
            prompt
        )

        # Generate processed filename
        name, ext = os.path.splitext(filename)
        processed_filename = f"{name}_ai_enhanced{ext}"
        processed_url = f'/static/uploads/{processed_filename}'

        return jsonify({
            'success': True,
            'processed_url': processed_url,
            'filename': processed_filename,
            'adjustments': adjustments,
            'message': f'Applied AI enhancements based on: "{prompt}"'
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/apply-preset', methods=['POST'])
def apply_preset():
    """Apply Instagram optimization preset"""
    data = request.json
    filename = data.get('filename')
    preset = data.get('preset', 'instagram_bright')

    if not filename:
        return jsonify({'error': 'No filename provided'}), 400

    filepath = UPLOAD_FOLDER / filename
    if not filepath.exists():
        return jsonify({'error': 'File not found'}), 404

    try:
        optimizer = InstagramOptimizer()

        # Apply preset
        processed_path = optimizer.apply_preset(str(filepath), preset)

        # Generate processed filename
        name, ext = os.path.splitext(filename)
        processed_filename = f"{name}_{preset}{ext}"
        processed_url = f'/static/uploads/{processed_filename}'

        return jsonify({
            'success': True,
            'processed_url': processed_url,
            'filename': processed_filename,
            'message': f'Applied {preset} preset'
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/export', methods=['POST'])
def export_image():
    """Export processed image to instagram-post folder"""
    data = request.json
    filename = data.get('filename')
    folder_date = data.get('folder_date')  # e.g., "2025-11-15_GAP_OF_DUNLOE"

    if not filename:
        return jsonify({'error': 'No filename provided'}), 400

    source_path = UPLOAD_FOLDER / filename
    if not source_path.exists():
        return jsonify({'error': 'File not found'}), 404

    try:
        # Construct destination path
        if folder_date:
            # Use specific date folder
            year = folder_date[:4]
            month = folder_date[5:7]
            month_name = datetime.strptime(folder_date[:7], '%Y-%m').strftime('%B')

            dest_folder = DROPBOX_BASE / year / f"{month}-{month_name}" / folder_date / 'PHOTOS' / 'instagram-post'
        else:
            # Use today's date as fallback
            today = datetime.now()
            year = today.strftime('%Y')
            month = today.strftime('%m')
            month_name = today.strftime('%B')
            date_str = today.strftime('%Y-%m-%d')

            dest_folder = DROPBOX_BASE / year / f"{month}-{month_name}" / f"{date_str}_DRONE_PHOTOS" / 'PHOTOS' / 'instagram-post'

        # Create destination folder if it doesn't exist
        dest_folder.mkdir(parents=True, exist_ok=True)

        # Also create instagram-pre folder for originals
        pre_folder = dest_folder.parent / 'instagram-pre'
        pre_folder.mkdir(exist_ok=True)

        # Copy file
        dest_path = dest_folder / filename
        shutil.copy2(source_path, dest_path)

        return jsonify({
            'success': True,
            'exported_to': str(dest_path),
            'message': f'Exported to {dest_folder.name}'
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/batch-upload', methods=['POST'])
def batch_upload():
    """Handle folder path input for batch processing"""
    data = request.json
    folder_path = data.get('folder_path')

    if not folder_path:
        return jsonify({'error': 'No folder path provided'}), 400

    folder = Path(folder_path)
    if not folder.exists() or not folder.is_dir():
        return jsonify({'error': 'Invalid folder path'}), 400

    uploaded_files = []

    try:
        # Process all images in folder
        for image_file in folder.iterdir():
            if allowed_file(image_file.name):
                # Copy to upload folder
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                name, ext = os.path.splitext(image_file.name)
                unique_filename = f"{name}_{timestamp}{ext}"
                dest_path = UPLOAD_FOLDER / unique_filename

                shutil.copy2(image_file, dest_path)
                uploaded_files.append({
                    'filename': unique_filename,
                    'url': f'/static/uploads/{unique_filename}',
                    'original_name': image_file.name
                })

        # Store in session
        session['uploaded_files'] = [f['filename'] for f in uploaded_files]
        session.modified = True

        return jsonify({
            'success': True,
            'files': uploaded_files,
            'count': len(uploaded_files)
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/clear-uploads', methods=['POST'])
def clear_uploads():
    """Clear uploaded files from session and disk"""
    try:
        if 'uploaded_files' in session:
            # Delete files
            for filename in session['uploaded_files']:
                filepath = UPLOAD_FOLDER / filename
                if filepath.exists():
                    filepath.unlink()

            # Clear session
            session.pop('uploaded_files')
            session.modified = True

        return jsonify({'success': True, 'message': 'Uploads cleared'})

    except Exception as e:
        return jsonify({'error': str(e)}), 500

def main():
    """Main entry point for the application"""
    import sys

    # Get port from command line or environment
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_DEBUG', 'True').lower() == 'true'

    print(f"Starting Drone Photo Processor on http://localhost:{port}")
    print(f"Debug mode: {debug}")

    app.run(debug=debug, port=port, host='0.0.0.0')

if __name__ == '__main__':
    main()