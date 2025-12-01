// ===== Configuration =====
// Use localhost for development, otherwise use the backend URL
const isLocal = window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1';
// In production on Railway/Vercel, point to your backend URL
// For this simple setup, we'll assume backend runs on same domain or specific URL
const API_BASE = isLocal ? 'http://localhost:8000' : 'https://your-backend-app.up.railway.app';

// ===== State =====
let csvFile = null;
let resumeFile = null;
let csvData = { valid: 0, recipients: [] };
let resumeData = { summary: '', skills: [] };
let generatedEmails = [];
let currentStep = 1;

// ===== DOM Elements =====
const csvDropZone = document.getElementById('csvDropZone');
const csvInput = document.getElementById('csvInput');
const resumeDropZone = document.getElementById('resumeDropZone');
const resumeInput = document.getElementById('resumeInput');

// ===== Initialize =====
document.addEventListener('DOMContentLoaded', () => {
    setupDropZone(csvDropZone, csvInput, handleCSVSelect);
    setupDropZone(resumeDropZone, resumeInput, handleResumeSelect);
});

// ===== Drop Zone Setup =====
function setupDropZone(dropZone, input, handler) {
    dropZone.addEventListener('click', () => input.click());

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
        const file = e.dataTransfer.files[0];
        if (file) handler(file);
    });

    input.addEventListener('change', (e) => {
        const file = e.target.files[0];
        if (file) handler(file);
    });
}

// ===== File Handlers =====
function handleCSVSelect(file) {
    if (!file.name.endsWith('.csv')) {
        alert('Please select a CSV file');
        return;
    }

    csvFile = file;
    document.getElementById('csvInfo').style.display = 'flex';
    document.getElementById('csvFileName').textContent = file.name;
    document.getElementById('csvDropZone').style.display = 'none';
    document.getElementById('btnStep1Next').disabled = false;

    // Parse CSV locally to count rows
    const reader = new FileReader();
    reader.onload = (e) => {
        const text = e.target.result;
        const lines = text.trim().split('\n');
        csvData.valid = Math.max(0, lines.length - 1); // Subtract header
        document.getElementById('csvCount').textContent = csvData.valid;
        document.getElementById('recipientCount').textContent = csvData.valid;
    };
    reader.readAsText(file);
}

function removeCSV() {
    csvFile = null;
    csvData = { valid: 0, recipients: [] };
    document.getElementById('csvInfo').style.display = 'none';
    document.getElementById('csvDropZone').style.display = 'block';
    document.getElementById('btnStep1Next').disabled = true;
    csvInput.value = '';
}

function handleResumeSelect(file) {
    if (!file.name.endsWith('.pdf')) {
        alert('Please select a PDF file');
        return;
    }

    resumeFile = file;
    document.getElementById('resumeInfo').style.display = 'flex';
    document.getElementById('resumeFileName').textContent = file.name;
    document.getElementById('resumeDropZone').style.display = 'none';
    document.getElementById('btnStep2Next').disabled = false;
}

function removeResume() {
    resumeFile = null;
    resumeData = { summary: '', skills: [] };
    document.getElementById('resumeInfo').style.display = 'none';
    document.getElementById('resumeDropZone').style.display = 'block';
    document.getElementById('btnStep2Next').disabled = true;
    resumeInput.value = '';
}

// ===== Step Navigation =====
function goToStep(step) {
    // Update current step
    currentStep = step;

    // Update step indicators
    document.querySelectorAll('.step').forEach((el, idx) => {
        el.classList.remove('active', 'completed');
        if (idx + 1 < step) el.classList.add('completed');
        if (idx + 1 === step) el.classList.add('active');
    });

    // Update content visibility
    document.querySelectorAll('.step-content').forEach((el, idx) => {
        el.classList.remove('active');
        if (idx + 1 === step) el.classList.add('active');
    });

    // Step-specific logic
    if (step === 3) {
        uploadFilesAndPrepare();
    }
}

// ===== API Calls =====
async function uploadFilesAndPrepare() {
    const btn = document.getElementById('btnGenerate');
    btn.disabled = true;
    btn.innerHTML = '<span class="spinner"></span> Uploading...';

    try {
        // First create a campaign
        const campaignRes = await fetch(`${API_BASE}/api/campaigns`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ name: `Campaign ${new Date().toLocaleDateString()}` })
        });

        if (!campaignRes.ok) throw new Error('Failed to create campaign');
        const campaign = await campaignRes.json();
        window.campaignId = campaign.id;

        // Upload CSV
        const csvFormData = new FormData();
        csvFormData.append('file', csvFile);

        const csvRes = await fetch(`${API_BASE}/api/campaigns/${campaign.id}/csv`, {
            method: 'POST',
            body: csvFormData
        });

        if (!csvRes.ok) throw new Error('Failed to upload CSV');
        const csvResult = await csvRes.json();
        csvData.valid = csvResult.valid_rows;
        document.getElementById('recipientCount').textContent = csvData.valid;

        // Upload Resume
        const resumeFormData = new FormData();
        resumeFormData.append('file', resumeFile);

        const resumeRes = await fetch(`${API_BASE}/api/campaigns/${campaign.id}/resume`, {
            method: 'POST',
            body: resumeFormData
        });

        if (!resumeRes.ok) throw new Error('Failed to upload resume');
        resumeData = await resumeRes.json();

        // Update UI with resume data
        document.getElementById('summaryText').textContent = resumeData.summary;
        document.getElementById('skillsCount').textContent = resumeData.skills.length;

        const skillsContainer = document.getElementById('skillsTags');
        skillsContainer.innerHTML = resumeData.skills.slice(0, 8)
            .map(skill => `<span class="skill-tag">${skill}</span>`)
            .join('');

        btn.disabled = false;
        btn.innerHTML = '✨ Generate Emails';

    } catch (error) {
        console.error('Upload error:', error);
        alert('Upload failed: ' + error.message);
        btn.disabled = false;
        btn.innerHTML = '✨ Generate Emails';
    }
}

async function generateEmails() {
    const btn = document.getElementById('btnGenerate');
    btn.disabled = true;
    btn.innerHTML = '<span class="spinner"></span> Generating...';

    document.getElementById('progressSection').style.display = 'block';
    document.getElementById('emailPreviews').style.display = 'none';

    // Simulate progress
    let progress = 0;
    const progressInterval = setInterval(() => {
        progress += Math.random() * 15;
        if (progress > 90) progress = 90;
        document.getElementById('progressFill').style.width = progress + '%';
    }, 300);

    try {
        const res = await fetch(`${API_BASE}/api/campaigns/${window.campaignId}/generate`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ regenerate: false })
        });

        if (!res.ok) throw new Error('Failed to generate emails');
        generatedEmails = await res.json();

        clearInterval(progressInterval);
        document.getElementById('progressFill').style.width = '100%';
        document.getElementById('progressText').textContent = 'Complete!';

        setTimeout(() => {
            document.getElementById('progressSection').style.display = 'none';
            displayEmails();
        }, 500);

    } catch (error) {
        clearInterval(progressInterval);
        console.error('Generate error:', error);
        alert('Failed to generate emails: ' + error.message);
        document.getElementById('progressSection').style.display = 'none';
        btn.disabled = false;
        btn.innerHTML = '✨ Generate Emails';
    }
}

function displayEmails() {
    document.getElementById('emailPreviews').style.display = 'block';
    document.getElementById('emailCount').textContent = `(${generatedEmails.length})`;
    document.getElementById('btnGenerate').style.display = 'none';

    const emailsList = document.getElementById('emailsList');
    emailsList.innerHTML = generatedEmails.map(email => `
        <div class="email-card">
            <div class="email-header">
                <div>
                    <div class="email-to">${email.recipient_name}</div>
                    <div class="email-company">${email.company || 'Unknown Company'}</div>
                </div>
            </div>
            <div class="email-subject"><strong>Subject:</strong> ${email.subject}</div>
            <div class="email-body">${email.body}</div>
        </div>
    `).join('');
}

async function sendEmails() {
    const btn = document.getElementById('btnSend');
    btn.disabled = true;
    btn.innerHTML = '<span class="spinner"></span> Sending...';

    try {
        const res = await fetch(`${API_BASE}/api/campaigns/${window.campaignId}/send`, {
            method: 'POST'
        });

        if (!res.ok) {
            const error = await res.json();
            throw new Error(error.detail || 'Failed to send emails');
        }

        const result = await res.json();

        document.getElementById('emailPreviews').style.display = 'none';
        document.getElementById('resultsSection').style.display = 'block';
        document.getElementById('sentCount').textContent = result.sent;

    } catch (error) {
        console.error('Send error:', error);
        alert('Failed to send emails: ' + error.message);
        btn.disabled = false;
        btn.innerHTML = '🚀 Send All Emails';
    }
}
