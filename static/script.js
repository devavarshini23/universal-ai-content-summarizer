document.addEventListener('DOMContentLoaded', () => {
    // Tabs Logic
    const tabs = document.querySelectorAll('.tab');
    const tabContents = document.querySelectorAll('.tab-content');

    tabs.forEach(tab => {
        tab.addEventListener('click', () => {
            tabs.forEach(t => t.classList.remove('active'));
            tabContents.forEach(tc => tc.classList.remove('active'));

            tab.classList.add('active');
            document.getElementById(tab.dataset.target).classList.add('active');
        });
    });

    // Summary Tabs Logic
    const sTabs = document.querySelectorAll('.s-tab');
    const sContents = document.querySelectorAll('.s-content');

    sTabs.forEach(tab => {
        tab.addEventListener('click', () => {
            sTabs.forEach(t => t.classList.remove('active'));
            sContents.forEach(tc => tc.classList.add('hidden'));

            tab.classList.add('active');
            document.getElementById(tab.dataset.target).classList.remove('hidden');
        });
    });

    // File Upload Area Logic
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');
    let selectedFile = null;

    dropZone.addEventListener('click', () => fileInput.click());

    dropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropZone.classList.add('dragover');
    });

    dropZone.addEventListener('dragleave', () => {
        dropZone.classList.remove('dragover');
    });

    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropZone.classList.remove('dragover');
        if (e.dataTransfer.files.length) {
            selectedFile = e.dataTransfer.files[0];
            updateDropZoneText(selectedFile.name);
        }
    });

    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length) {
            selectedFile = e.target.files[0];
            updateDropZoneText(selectedFile.name);
        }
    });

    function updateDropZoneText(name) {
        dropZone.querySelector('p').innerHTML = `Selected: <span class="highlight">${name}</span>`;
    }

    // Process Logic
    const processBtn = document.getElementById('process-btn');
    const progressContainer = document.getElementById('progress-container');
    const progressFill = document.getElementById('progress-fill');
    const statusText = document.getElementById('status-text');
    const ytInput = document.getElementById('youtube-url');
    const resultsSection = document.getElementById('results-section');

    processBtn.addEventListener('click', async () => {
        const activeTab = document.querySelector('.tab.active').dataset.target;
        const formData = new FormData();

        if (activeTab === 'file-upload' && selectedFile) {
            formData.append('file', selectedFile);
        } else if (activeTab === 'url-upload' && ytInput.value.trim() !== '') {
            formData.append('youtube_url', ytInput.value.trim());
        } else {
            alert('Please select a file or enter a YouTube URL.');
            return;
        }

        // UI Reset
        processBtn.disabled = true;
        progressContainer.classList.remove('hidden');
        resultsSection.classList.add('hidden');
        progressFill.style.width = '5%';
        statusText.innerText = 'Initializing...';

        try {
            const res = await fetch('/api/upload', {
                method: 'POST',
                body: formData
            });
            const data = await res.json();

            if (data.error) {
                throw new Error(data.error);
            }

            pollStatus(data.job_id);
        } catch (err) {
            handleError(err.message);
        }
    });

    async function pollStatus(jobId) {
        try {
            const res = await fetch(`/api/status/${jobId}`);
            const job = await res.json();

            if (job.status === 'error') {
                throw new Error(job.error || 'Unknown processing error');
            }

            // Update Progress
            progressFill.style.width = `${job.progress}%`;
            statusText.innerText = formatStatusText(job.status);

            if (job.status === 'completed') {
                setTimeout(() => {
                    progressContainer.classList.add('hidden');
                    processBtn.disabled = false;
                    renderResults(job.result);
                }, 500);
            } else {
                setTimeout(() => pollStatus(jobId), 1500);
            }
        } catch (err) {
            handleError(err.message);
        }
    }

    function formatStatusText(status) {
        const textMap = {
            'pending': 'Pending...',
            'extracting_audio': 'Extracting Audio...',
            'preprocessing_audio': 'Preprocessing Audio...',
            'transcribing': 'Transcribing Speech to Text (this may take a while)...',
            'chunking': 'Segmenting and Analyzing...',
            'summarizing': 'Generating Summaries...',
            'fusing': 'Fusing Final Summaries...',
            'completed': 'Done!'
        };
        return textMap[status] || 'Processing...';
    }

    function handleError(msg) {
        statusText.innerText = `Error: ${msg}`;
        statusText.style.color = '#ef4444'; // Red
        processBtn.disabled = false;
        progressFill.style.backgroundColor = '#ef4444';
    }

    // Results Rendering
    function renderResults(result) {
        resultsSection.classList.remove('hidden');

        document.getElementById('short-summary-content').innerHTML = result.final_summary.short || 'N/A';
        document.getElementById('medium-summary-content').innerHTML = result.final_summary.medium || 'N/A';

        // Detailed Sider-style Layout
        let detailedHtml = `<div class="sider-summary">`;
        detailedHtml += `<p class="summary-para">${result.final_summary.detailed || 'N/A'}</p>`;

        detailedHtml += `</div>`;
        document.getElementById('detailed-summary-content').innerHTML = detailedHtml;

        document.getElementById('detected-lang').innerText = `Lang: ${result.language.toUpperCase()}`;
        document.getElementById('word-count').innerText = `Words: ${result.transcript.split(/\s+/).length}`;

        // Render transcript with basic span splitting for clicking
        const transcriptDiv = document.getElementById('transcript-content');
        transcriptDiv.innerHTML = '';
        const words = result.transcript.split(' ');
        words.forEach((w, i) => {
            const span = document.createElement('span');
            span.innerText = w + ' ';
            span.onclick = () => alert(`Timestamp integration advanced. Word index: ${i}`);
            transcriptDiv.appendChild(span);
        });

        setupDownload(result);
    }

    function formatTime(seconds) {
        const min = Math.floor(seconds / 60);
        const sec = Math.floor(seconds % 60);
        return `${min}:${sec < 10 ? '0' : ''}${sec}`;
    }

    function setupDownload(result) {
        const btn = document.getElementById('download-txt');
        btn.onclick = () => {
            const content = `U-ACS Generated Summary\n\nShort Summary:\n${result.final_summary.short}\n\nMedium Summary:\n${result.final_summary.medium}\n\nDetailed Summary:\n${result.final_summary.detailed}\n\nTranscript:\n${result.transcript}`;

            const blob = new Blob([content], { type: 'text/plain' });
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = 'summary.txt';
            a.click();
            URL.revokeObjectURL(url);
        };
    }
});
