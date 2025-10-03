from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS
import yt_dlp
import os
import uuid
import tempfile
import glob
import re
from datetime import datetime

app = Flask(__name__)
CORS(app)

DOWNLOAD_FOLDER = tempfile.gettempdir()

def sanitize_filename(filename):
    filename = re.sub(r'[^\w\s-]', '', filename)
    filename = re.sub(r'[-\s]+', '-', filename)
    filename = filename.strip('-_')
    return filename[:100]

def get_video_info(url):
    ydl_opts = {
        'quiet': True,
        'no_warnings': True,
        'extract_flat': False,
    }
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            return info
    except Exception as e:
        raise Exception(f"Failed to extract video info: {str(e)}")

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')

@app.route('/privacy')
def privacy():
    return render_template('privacy.html')

@app.route('/terms')
def terms():
    return render_template('terms.html')

@app.route('/dmca')
def dmca():
    return render_template('dmca.html')

@app.route('/api/info', methods=['POST'])
def get_info():
    try:
        data = request.get_json()
        url = data.get('url')
        
        if not url:
            return jsonify({'error': 'URL is required'}), 400
        
        info = get_video_info(url)
        
        if not info:
            return jsonify({'error': 'Failed to extract video info'}), 500
        
        formats = []
        if 'formats' in info and info['formats']:
            seen_qualities = set()
            for f in info['formats']:
                if f.get('vcodec') != 'none':
                    quality = f.get('format_note', f.get('height', 'unknown'))
                    if quality not in seen_qualities:
                        formats.append({
                            'format_id': f.get('format_id'),
                            'quality': quality,
                            'ext': f.get('ext'),
                            'filesize': f.get('filesize') or f.get('filesize_approx', 0)
                        })
                        seen_qualities.add(quality)
        
        thumbnail = info.get('thumbnail', '')
        
        response = {
            'title': info.get('title', 'Unknown'),
            'thumbnail': thumbnail,
            'duration': info.get('duration', 0),
            'formats': formats[:5],
            'has_video': any(f.get('vcodec') != 'none' for f in info.get('formats', [])),
            'has_audio': any(f.get('acodec') != 'none' for f in info.get('formats', []))
        }
        
        return jsonify(response)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/download', methods=['POST'])
def download():
    try:
        data = request.get_json()
        url = data.get('url')
        download_type = data.get('type', 'video')
        format_id = data.get('format_id')
        
        if not url:
            return jsonify({'error': 'URL is required'}), 400
        
        unique_id = str(uuid.uuid4())[:8]
        
        if download_type == 'audio':
            ydl_opts = {
                'format': 'bestaudio/best',
                'outtmpl': os.path.join(DOWNLOAD_FOLDER, f'{unique_id}.%(ext)s'),
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
                'quiet': True,
                'no_warnings': True,
            }
        elif download_type == 'image':
            ydl_opts = {
                'skip_download': True,
                'writethumbnail': True,
                'outtmpl': os.path.join(DOWNLOAD_FOLDER, f'{unique_id}'),
                'quiet': True,
                'no_warnings': True,
            }
        else:
            if format_id:
                format_string = f'{format_id}+bestaudio/best'
            else:
                format_string = 'best'
            
            ydl_opts = {
                'format': format_string,
                'outtmpl': os.path.join(DOWNLOAD_FOLDER, f'{unique_id}.%(ext)s'),
                'quiet': True,
                'no_warnings': True,
            }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            
            if not info:
                return jsonify({'error': 'Failed to download media'}), 500
            
            title = sanitize_filename(info.get('title', 'download'))
            
            if download_type == 'image':
                base_filename = ydl.prepare_filename(info)
                thumbnail_files = glob.glob(f"{base_filename}.*")
                
                if thumbnail_files:
                    thumbnail_file = thumbnail_files[0]
                    if os.path.exists(thumbnail_file):
                        ext = thumbnail_file.split('.')[-1]
                        return send_file(
                            thumbnail_file,
                            as_attachment=True,
                            download_name=f"{title}.{ext}"
                        )
                
                return jsonify({'error': 'Thumbnail file not found'}), 404
            
            filename = ydl.prepare_filename(info)
            
            if download_type == 'audio':
                filename = filename.rsplit('.', 1)[0] + '.mp3'
                download_name = f"{title}.mp3"
            else:
                ext = filename.split('.')[-1]
                download_name = f"{title}.{ext}"
            
            if os.path.exists(filename):
                return send_file(
                    filename,
                    as_attachment=True,
                    download_name=download_name
                )
            else:
                return jsonify({'error': 'File not found after download'}), 404
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True)
