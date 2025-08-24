// Global variables
let currentFile = null;
let currentDatasetInfo = null;
const API_BASE_URL = 'http://localhost:8000';

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
    setupEventListeners();
    checkBackendConnection();
});

function initializeApp() {
    // Initialize Bootstrap tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
}

function setupEventListeners() {
    // File input change
    document.getElementById('fileInput').addEventListener('change', handleFileSelect);
    
    // Drag and drop
    const uploadArea = document.getElementById('fileUploadArea');
    uploadArea.addEventListener('dragover', handleDragOver);
    uploadArea.addEventListener('drop', handleDrop);
    uploadArea.addEventListener('click', () => document.getElementById('fileInput').click());
    
    // Operation toggles
    document.getElementById('missingValuesToggle').addEventListener('change', toggleOperationConfig);
    document.getElementById('encodingToggle').addEventListener('change', toggleOperationConfig);
    document.getElementById('typoFixToggle').addEventListener('change', toggleOperationConfig);
    document.getElementById('normalizationToggle').addEventListener('change', toggleOperationConfig);
}

function checkBackendConnection() {
    fetch(`${API_BASE_URL}/health`)
        .then(response => response.json())
        .then(data => {
            if (data.status === 'healthy') {
                updateConnectionStatus('Connected', 'success');
            } else {
                updateConnectionStatus('Error', 'danger');
            }
        })
        .catch(error => {
            console.error('Backend connection failed:', error);
            updateConnectionStatus('Disconnected', 'danger');
        });
}

function updateConnectionStatus(status, type) {
    const statusElement = document.getElementById('connection-status');
    const iconElement = statusElement.previousElementSibling;
    
    statusElement.textContent = status;
    statusElement.className = `text-${type}`;
    iconElement.className = `fas fa-circle text-${type} me-1`;
}

function handleFileSelect(event) {
    const file = event.target.files[0];
    if (file) {
        uploadFile(file);
    }
}

function handleDragOver(event) {
    event.preventDefault();
    event.currentTarget.classList.add('dragover');
}

function handleDrop(event) {
    event.preventDefault();
    event.currentTarget.classList.remove('dragover');
    
    const files = event.dataTransfer.files;
    if (files.length > 0) {
        uploadFile(files[0]);
    }
}

function uploadFile(file) {
    if (!file.name.endsWith('.csv')) {
        showNotification('Error', 'Please select a CSV file.', 'danger');
        return;
    }
    
    const formData = new FormData();
    formData.append('file', file);
    
    // Show upload progress
    document.getElementById('uploadProgress').style.display = 'block';
    const progressBar = document.querySelector('#uploadProgress .progress-bar');
    progressBar.style.width = '0%';
    
    // Simulate progress
    let progress = 0;
    const progressInterval = setInterval(() => {
        progress += Math.random() * 20;
        if (progress > 90) progress = 90;
        progressBar.style.width = progress + '%';
    }, 100);
    
    fetch(`${API_BASE_URL}/upload`, {
        method: 'POST',
        body: formData
    })
    .then(response => response.json())
    .then(data => {
        clearInterval(progressInterval);
        progressBar.style.width = '100%';
        
        if (data.status === 'success') {
            currentFile = data.file_path;
            currentDatasetInfo = data.dataset_info;
            
            setTimeout(() => {
                document.getElementById('uploadProgress').style.display = 'none';
                showDatasetInfo(data.dataset_info);
                showNotification('Success', 'File uploaded successfully!', 'success');
            }, 500);
        } else {
            throw new Error(data.error || 'Upload failed');
        }
    })
    .catch(error => {
        clearInterval(progressInterval);
        document.getElementById('uploadProgress').style.display = 'none';
        showNotification('Error', `Upload failed: ${error.message}`, 'danger');
    });
}

function showDatasetInfo(datasetInfo) {
    if (!datasetInfo) return;
    
    // Update statistics
    document.getElementById('rowCount').textContent = datasetInfo.shape[0];
    document.getElementById('colCount').textContent = datasetInfo.shape[1];
    document.getElementById('missingCount').textContent = Object.values(datasetInfo.missing_values).reduce((a, b) => a + b, 0);
    document.getElementById('duplicateCount').textContent = datasetInfo.duplicates;
    
    // Update sample data table
    updateSampleTable(datasetInfo.sample_data);
    
    // Show sections
    document.getElementById('datasetInfo').style.display = 'block';
    document.getElementById('pipelineOperations').style.display = 'block';
}

function updateSampleTable(sampleData) {
    if (!sampleData || sampleData.length === 0) return;
    
    const tableHead = document.getElementById('sampleTableHead');
    const tableBody = document.getElementById('sampleTableBody');
    
    // Clear existing content
    tableHead.innerHTML = '';
    tableBody.innerHTML = '';
    
    // Create header
    const headerRow = document.createElement('tr');
    Object.keys(sampleData[0]).forEach(key => {
        const th = document.createElement('th');
        th.textContent = key;
        headerRow.appendChild(th);
    });
    tableHead.appendChild(headerRow);
    
    // Create body rows
    sampleData.forEach(row => {
        const tr = document.createElement('tr');
        Object.values(row).forEach(value => {
            const td = document.createElement('td');
            td.textContent = value !== null ? value : 'N/A';
            tr.appendChild(td);
        });
        tableBody.appendChild(tr);
    });
}

function toggleOperationConfig(event) {
    const operationName = event.target.id.replace('Toggle', '');
    const configDiv = document.getElementById(operationName + 'Config');
    
    if (event.target.checked) {
        configDiv.style.display = 'block';
    } else {
        configDiv.style.display = 'none';
    }
}

function runPipeline() {
    if (!currentFile) {
        showNotification('Error', 'Please upload a file first.', 'danger');
        return;
    }
    
    // Build operations configuration
    const operations = {};
    
    if (document.getElementById('missingValuesToggle').checked) {
        operations.missing_values = {
            enabled: true,
            strategy: document.getElementById('missingValuesStrategy').value,
            threshold: parseFloat(document.getElementById('missingValuesThreshold').value)
        };
    }
    
    if (document.getElementById('duplicatesToggle').checked) {
        operations.duplicates = { enabled: true };
    }
    
    if (document.getElementById('encodingToggle').checked) {
        operations.encoding = {
            enabled: true,
            method: document.getElementById('encodingMethod').value,
            drop_first: document.getElementById('dropFirst').checked
        };
    }
    
    if (document.getElementById('typoFixToggle').checked) {
        operations.typo_fix = {
            enabled: true,
            method: document.getElementById('typoFixMethod').value,
            similarity_threshold: parseInt(document.getElementById('similarityThreshold').value)
        };
    }
    
    if (document.getElementById('normalizationToggle').checked) {
        operations.normalization = {
            enabled: true,
            method: document.getElementById('normalizationMethod').value,
            with_mean: document.getElementById('withMean').checked,
            with_std: true
        };
    }
    
    if (Object.keys(operations).length === 0) {
        showNotification('Warning', 'Please select at least one operation.', 'warning');
        return;
    }
    
    // Show progress section
    document.getElementById('pipelineProgress').style.display = 'block';
    document.getElementById('pipelineOperations').style.display = 'none';
    
    // Update progress
    updatePipelineProgress(0, 'Starting pipeline...');
    
    // Prepare form data
    const formData = new FormData();
    formData.append('file_path', currentFile);
    formData.append('operations', JSON.stringify(operations));
    
    // Run pipeline
    fetch(`${API_BASE_URL}/clean-data`, {
        method: 'POST',
        body: formData
    })
    .then(response => response.json())
    .then(data => {
        if (data.status === 'success') {
            updatePipelineProgress(100, 'Pipeline completed successfully!');
            showResults(data.result, data.download_url);
        } else {
            throw new Error(data.detail || 'Pipeline failed');
        }
    })
    .catch(error => {
        let errorMessage = error.message;
        if (error.message === 'Failed to fetch') {
            errorMessage = 'Pipeline execution failed. Please check the backend logs for details.';
        }
        updatePipelineProgress(0, `Pipeline failed: ${errorMessage}`);
        showNotification('Error', `Pipeline failed: ${errorMessage}`, 'danger');
        
        // Show operations section again
        setTimeout(() => {
            document.getElementById('pipelineProgress').style.display = 'none';
            document.getElementById('pipelineOperations').style.display = 'block';
        }, 3000);
    });
}

function updatePipelineProgress(percentage, status) {
    const progressBar = document.getElementById('pipelineProgressBar');
    const statusElement = document.getElementById('pipelineStatus');
    
    progressBar.style.width = percentage + '%';
    statusElement.innerHTML = `<p class="text-muted">${status}</p>`;
}

function showResults(result, downloadUrl) {
    const resultsSection = document.getElementById('resultsSection');
    const resultsSummary = document.getElementById('resultsSummary');
    const downloadBtn = document.getElementById('downloadBtn');
    
    // Clear previous results
    resultsSummary.innerHTML = '';
    
    // Add operation results
    if (result.operations) {
        result.operations.forEach((op, index) => {
            const li = document.createElement('li');
            li.className = 'list-group-item d-flex justify-content-between align-items-center';
            
            const operationName = Object.keys(op)[0] || `Operation ${index + 1}`;
            const status = op.status === 'success' ? 'success' : 'danger';
            
            li.innerHTML = `
                <span>${operationName}</span>
                <span class="badge bg-${status} rounded-pill">${op.status}</span>
            `;
            resultsSummary.appendChild(li);
        });
    }
    
    // Add final data shape
    if (result.final_data_shape) {
        const li = document.createElement('li');
        li.className = 'list-group-item d-flex justify-content-between align-items-center';
        li.innerHTML = `
            <span>Final Dataset Shape</span>
            <span class="badge bg-info rounded-pill">${result.final_data_shape[0]} × ${result.final_data_shape[1]}</span>
        `;
        resultsSummary.appendChild(li);
    }
    
    // Setup download button
    downloadBtn.onclick = () => {
        window.open(`${API_BASE_URL}${downloadUrl}`, '_blank');
    };
    
    // Show results
    resultsSection.style.display = 'block';
    document.getElementById('pipelineProgress').style.display = 'none';
}

function showNotification(title, message, type = 'info') {
    const toast = document.getElementById('notificationToast');
    const toastTitle = document.getElementById('toastTitle');
    const toastBody = document.getElementById('toastBody');
    
    toastTitle.textContent = title;
    toastBody.textContent = message;
    
    // Update toast classes
    toast.className = `toast bg-${type} text-white`;
    
    // Show toast
    const bsToast = new bootstrap.Toast(toast);
    bsToast.show();
}

// Utility functions
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}
