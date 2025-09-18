document.addEventListener('DOMContentLoaded', function() {
    const imageUpload = document.getElementById('image-upload');
    const uploadImageBtn = document.getElementById('upload-image-btn');
    const videoUpload = document.getElementById('video-upload');
    const uploadVideoBtn = document.getElementById('upload-video-btn');
    const webcam = document.getElementById('webcam');
    const startWebcamBtn = document.getElementById('start-webcam-btn');
    const captureBtn = document.getElementById('capture-btn');
    const loading = document.getElementById('loading');
    const result = document.getElementById('result');
    const resultContent = document.getElementById('result-content');
    const downloadLink = document.getElementById('download-link');

    let stream;

    uploadImageBtn.addEventListener('click', function() {
        const file = imageUpload.files[0];
        if (!file) return;
        uploadFile(file, '/upload-image');
    });

    uploadVideoBtn.addEventListener('click', function() {
        const file = videoUpload.files[0];
        if (!file) return;
        uploadFile(file, '/upload-video');
    });

    startWebcamBtn.addEventListener('click', async function() {
        try {
            stream = await navigator.mediaDevices.getUserMedia({ video: true });
            webcam.srcObject = stream;
            captureBtn.disabled = false;
        } catch (err) {
            console.error('Error accessing webcam:', err);
        }
    });

    captureBtn.addEventListener('click', function() {
        const canvas = document.createElement('canvas');
        canvas.width = webcam.videoWidth;
        canvas.height = webcam.videoHeight;
        const ctx = canvas.getContext('2d');
        ctx.drawImage(webcam, 0, 0);
        const imageData = canvas.toDataURL('image/png');
        fetch('/capture-webcam', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ image: imageData })
        })
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                alert(data.error);
            } else {
                pollStatus(data.task_id, data.result_path);
            }
        });
    });

    function uploadFile(file, endpoint) {
        const formData = new FormData();
        formData.append('file', file);
        fetch(endpoint, {
            method: 'POST',
            body: formData
        })
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                alert(data.error);
            } else {
                pollStatus(data.task_id, data.result_path);
            }
        });
    }

    function pollStatus(taskId, resultPath) {
        loading.classList.remove('hidden');
        result.classList.add('hidden');
        const interval = setInterval(() => {
            fetch(`/process-status/${taskId}`)
            .then(response => response.json())
            .then(data => {
                if (data.status === 'completed') {
                    clearInterval(interval);
                    loading.classList.add('hidden');
                    result.classList.remove('hidden');
                    if (resultPath.endsWith('.png') || resultPath.endsWith('.jpg')) {
                        resultContent.innerHTML = `<img src="${resultPath}" alt="Cartoon Result">`;
                    } else {
                        resultContent.innerHTML = `<video controls><source src="${resultPath}" type="video/mp4"></video>`;
                    }
                    downloadLink.href = resultPath;
                } else if (data.status === 'not found') {
                    clearInterval(interval);
                    alert('Processing failed');
                }
            });
        }, 1000);
    }
});
