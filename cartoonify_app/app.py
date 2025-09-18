from flask import Flask, request, jsonify, render_template, send_from_directory
import os
import uuid
import threading
import time
from cartoon_filter import cartoonify_image, cartoonify_video
import cv2
import numpy as np
import base64

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['RESULT_FOLDER'] = 'results'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['RESULT_FOLDER'], exist_ok=True)

processing_status = {}

def process_image(file_path, result_path, task_id):
    img = cv2.imread(file_path)
    cartoon = cartoonify_image(img)
    cv2.imwrite(result_path, cartoon)
    processing_status[task_id] = 'completed'

def process_video(file_path, result_path, task_id):
    cartoonify_video(file_path, result_path)
    processing_status[task_id] = 'completed'

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload-image', methods=['POST'])
def upload_image():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    if file:
        task_id = str(uuid.uuid4())
        filename = f"{task_id}_{file.filename}"
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        result_filename = f"cartoon_{filename}"
        result_path = os.path.join(app.config['RESULT_FOLDER'], result_filename)
        processing_status[task_id] = 'processing'
        thread = threading.Thread(target=process_image, args=(file_path, result_path, task_id))
        thread.start()
        return jsonify({'task_id': task_id, 'result_path': f'/results/{result_filename}'})

@app.route('/upload-video', methods=['POST'])
def upload_video():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    if file:
        task_id = str(uuid.uuid4())
        filename = f"{task_id}_{file.filename}"
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        result_filename = f"cartoon_{filename}"
        result_path = os.path.join(app.config['RESULT_FOLDER'], result_filename)
        processing_status[task_id] = 'processing'
        thread = threading.Thread(target=process_video, args=(file_path, result_path, task_id))
        thread.start()
        return jsonify({'task_id': task_id, 'result_path': f'/results/{result_filename}'})

@app.route('/capture-webcam', methods=['POST'])
def capture_webcam():
    data = request.get_json()
    image_data = data['image']
    # Decode base64
    header, encoded = image_data.split(",", 1)
    img_bytes = base64.b64decode(encoded)
    nparr = np.frombuffer(img_bytes, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    cartoon = cartoonify_image(img)
    task_id = str(uuid.uuid4())
    result_filename = f"webcam_cartoon_{task_id}.png"
    result_path = os.path.join(app.config['RESULT_FOLDER'], result_filename)
    cv2.imwrite(result_path, cartoon)
    processing_status[task_id] = 'completed'
    return jsonify({'task_id': task_id, 'result_path': f'/results/{result_filename}'})

@app.route('/process-status/<task_id>')
def process_status(task_id):
    status = processing_status.get(task_id, 'not found')
    return jsonify({'status': status})

@app.route('/results/<filename>')
def get_result(filename):
    return send_from_directory(app.config['RESULT_FOLDER'], filename)

if __name__ == '__main__':
    app.run(debug=True)
