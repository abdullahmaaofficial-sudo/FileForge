const InputTag = document.getElementById('input-tag');
const ShowFilesbox = document.getElementById('selected-files-box');
const handleToolSection = document.getElementById('handle-tool-section');
const handleToolName = document.getElementById('handle-tool-name');
const DragDropArea = document.getElementById('drag-drop-area');
const closebtn = document.getElementById('close-btn');
const ProcessNeedsBox = document.getElementById('process-needs-box');
const DownloadSection = document.getElementById('download-section');
const DisplayFilenameBox = document.getElementById('filename-box');
const DownloadAllButton = document.getElementById('download-all-btn')
const main = document.querySelector('main');
const header = document.querySelector('header');

// Progress Bar Elements
const progressContainer = document.getElementById('progress-container');
const progressBarFill = document.getElementById('progress-bar-fill');
const progressPercentage = document.getElementById('progress-percentage');
const progressStatus = document.getElementById('progress-status');

// File extension validation for specific tools
const TOOL_FILE_REQUIREMENTS = {
    // PDF Tools
    "Combine PDFs": {
        allowed: ['pdf'],
        message: "Only PDF files are allowed for this tool"
    },
    "Images to PDF": {
        allowed: ['jpg', 'jpeg', 'png', 'gif', 'bmp', 'tiff'],
        message: "Only image files (JPG, PNG, GIF, BMP, TIFF) are allowed"
    },
    "Pdf to Images": {
        allowed: ['pdf'],
        message: "Only PDF files are allowed for this tool"
    },
    "PDF to Docx": {
        allowed: ['pdf'],
        message: "Only PDF files are allowed for this tool"
    },
    "PDF to Text": {
        allowed: ['pdf'],
        message: "Only PDF files are allowed for this tool"
    },

    // Document Tools
    "Docx to PDF": {
        allowed: ['docx', 'doc'],
        message: "Only Word documents (DOCX, DOC) are allowed"
    },
    "Text to PDF": {
        allowed: ['txt'],
        message: "Only text files (TXT) are allowed"
    },
    "Markdown to HTML": {
        allowed: ['md'],
        message: "Only Markdown files (MD) are allowed"
    },
    "JSON to CSV": {
        allowed: ['json', 'jsonl'],
        message: "Only JSON files are allowed"
    },
    "CSV to JSON": {
        allowed: ['csv'],
        message: "Only CSV files are allowed"
    },
    "CSV to JSONL": {
        allowed: ['csv'],
        message: "Only CSV files are allowed"
    },

    // Video Tools
    "Video to Audio": {
        allowed: ['mp4', 'mkv', 'mov', 'avi', 'webm', 'flv', 'mpeg', 'mpg', '3gp', 'wmv', 'm4v', 'ogv'],
        message: "Only video files are allowed"
    },
    "Combine Video Clips": {
        allowed: ['mp4', 'mkv', 'mov', 'avi', 'webm', 'flv', 'mpeg', 'mpg', '3gp', 'wmv', 'm4v', 'ogv'],
        message: "Only video files are allowed"
    },
    "Change Video Format": {
        allowed: ['mp4', 'mkv', 'mov', 'avi', 'webm', 'flv', 'mpeg', 'mpg', '3gp', 'wmv', 'm4v', 'ogv'],
        message: "Only video files are allowed"
    },
    "Change Video Resolution": {
        allowed: ['mp4', 'mkv', 'mov', 'avi', 'webm', 'flv', 'mpeg', 'mpg', '3gp', 'wmv', 'm4v', 'ogv'],
        message: "Only video files are allowed"
    },

    // Audio Tools
    "Combine Audio": {
        allowed: ['mp3', 'wav', 'aac', 'm4a', 'ogg', 'flac', 'wma', 'opus', 'oga'],
        message: "Only audio files are allowed"
    },
    "Change Audio Format": {
        allowed: ['mp3', 'wav', 'aac', 'm4a', 'ogg', 'flac', 'wma', 'opus', 'oga'],
        message: "Only audio files are allowed"
    },
    "Change Audio Volume": {
        allowed: ['mp3', 'wav', 'aac', 'm4a', 'ogg', 'flac', 'wma', 'opus', 'oga', 'mp4', 'mkv', 'mov', 'avi', 'webm'],
        message: "Only audio files or videos with audio are allowed"
    }
};

const TOOL_CONFIG = {
    "Video to Audio": {
        route: "video_to_audio",
        optionType: "extension"
    },
    "Change Video Format": {
        route: "change_video_format",
        optionType: "video-extension"
    },
    "Change Video Resolution": {
        route: "change_video_resolution",
        optionType: "resolution"
    },
    "Combine Video Clips": {
        route: "combine_video_clips",
        optionType: "resolution"
    },

    // Audio Tools
    "Change Audio Format": {
        route: "change_audio_format",
        optionType: "extension"
    },
    "Change Audio Volume": {
        route: "change_audio_volume",
        optionType: "factor"
    },
    "Combine Audio": {
        route: "combine_audio",
        optionType: "factor"
    },

    // PDF Tools
    "Combine PDFs": {
        route:"combine_pdf",
        optionType: null,
    },
    "Images to PDF": {
        route:"images_to_pdf",
        optionType: null,
    },
    "Pdf to Images": {
        route:"pdf_to_images",
        optionType: null,
    },
    "PDF to Docx": {
        route:"pdf_to_docx",
        optionType: null,
    },
    "PDF to Text": {
        route:"pdf_to_text",
        optionType: null,
    },

    // Document Tools
    "Docx to PDF": {
        route:"docx_to_pdf",
        optionType: null,
    },
    "Text to PDF": {
        route:"text_to_pdf",
        optionType: null,
    },
    "Markdown to HTML": {
        route:"markdown_to_html",
        optionType: null,
    },
    "JSON to CSV": {
        route:"json_to_csv",
        optionType: null,
    },
    "CSV to JSON": {
        route:"csv_to_json",
        optionType: null,
    },
    "CSV to JSONL": {
        route:"csv_to_jsonl",
        optionType: null,
    },
};

const SpecificTools = [
    "Video to Audio",
    "Change Video Format",
    "Change Video Resolution",
    "Change Audio Format",
    "Change Audio Volume"
]

const ErrorBox = document.createElement('div');
ErrorBox.className = 'error-box';
ErrorBox.innerHTML = "";

let formData = new FormData();
let filesArray = [];
let toolToProcess = "";
let ProcessedFiles;
let previousToolName = "";

// Function to get file extension
function getFileExtension(filename) {
    return filename.split('.').pop().toLowerCase();
}

// Function to validate files for current tool
function validateFilesForTool(files, toolName) {
    const requirements = TOOL_FILE_REQUIREMENTS[toolName];
    
    if (!requirements) {
        // No specific requirements for this tool, allow all
        return { valid: true, invalidFiles: [] };
    }

    const invalidFiles = [];
    const validFiles = [];

    for (let file of files) {
        const extension = getFileExtension(file.name);
        
        if (requirements.allowed.includes(extension)) {
            validFiles.push(file);
        } else {
            invalidFiles.push({
                name: file.name,
                extension: extension,
                reason: requirements.message
            });
        }
    }

    return {
        valid: invalidFiles.length === 0,
        validFiles: validFiles,
        invalidFiles: invalidFiles,
        message: requirements.message
    };
}

// Function to show validation error
function showValidationError(invalidFiles, message) {
    const errorBox = document.createElement('div');
    errorBox.className = 'error-box validation-error';
    
    let fileList = invalidFiles.map(f => `• ${f.name} (.${f.extension})`).join('<br>');
    
    errorBox.innerHTML = `
        <p id="error-message" style="margin-bottom: 0.5rem;"><strong>Invalid Files Detected</strong></p>
        <p style="margin-bottom: 0.5rem;">${message}</p>
        <div style="margin-top: 0.5rem; font-size: 0.9rem; color: #ff6b6b;">
            ${fileList}
        </div>
    `;
    
    // Remove any existing error boxes
    const existingError = document.querySelector('.validation-error');
    if (existingError) {
        existingError.remove();
    }
    
    // Insert error box
    const uploadArea = document.querySelector('.upload-area');
    uploadArea.insertBefore(errorBox, uploadArea.firstChild);
    
    // Auto-remove after 10 seconds
    setTimeout(() => {
        errorBox.style.transition = 'opacity 0.5s';
        errorBox.style.opacity = '0';
        setTimeout(() => errorBox.remove(), 500);
    }, 10000);
}

// Function to show file requirements for selected tool
function showFileRequirements(toolName) {
    const requirements = TOOL_FILE_REQUIREMENTS[toolName];
    
    if (requirements) {
        const requirementBox = document.createElement('div');
        requirementBox.className = 'file-requirements-box';
        requirementBox.style.cssText = `
            padding: 0.8rem;
            background: rgba(9, 71, 226, 0.1);
            border: 1px solid rgba(9, 71, 226, 0.3);
            border-radius: 8px;
            margin-bottom: 1rem;
        `;
        
        const allowedExtensions = requirements.allowed.map(ext => ext.toUpperCase()).join(', ');
        
        requirementBox.innerHTML = `
            <p style="color: var(--text-color); font-weight: 600; margin-bottom: 0.3rem; font-size: 0.9rem;">
                📎 Accepted File Types:
            </p>
            <p style="color: var(--secondary-color); font-size: 0.85rem;">
                ${allowedExtensions}
            </p>
        `;
        
        const uploadBox = document.querySelector('.upload-box');
        uploadBox.insertBefore(requirementBox, uploadBox.firstChild);
    }
}

main.addEventListener('click', (event) => {
    const ClickedTool = event.target.closest('.open-tool-btn');

    if (ClickedTool){
        const toolname = ClickedTool.dataset.toolname;
        
        // Clear files if switching to a different tool
        if (previousToolName !== "" && previousToolName !== toolname) {
            filesArray = [];
            formData = new FormData();
            ShowFilesbox.innerHTML = `<p class="no-files-text">No files selected</p>`;
            
            // Remove any validation errors
            const existingError = document.querySelector('.validation-error');
            if (existingError) {
                existingError.remove();
            }
        }
        
        previousToolName = toolname;
        toolToProcess = toolname;

        header.style.display = 'none';
        main.style.position = 'fixed';
        handleToolName.textContent = toolname;
        handleToolSection.style.display = 'flex';

        // Show file requirements
        showFileRequirements(toolname);

        if (SpecificTools.includes(toolname)){
            handleExtraElements(TOOL_CONFIG[toolname].optionType);
        }
        else{
            ProcessNeedsBox.innerHTML = `<p>No extra options needed.</p>`;
        }
    }
});

closebtn.onclick = function(){
    handleToolSection.style.display = 'none';
    header.style.display = 'flex';
    main.style.position = 'relative';
    hideProgressBar();
    resetProgress();
    
    // Clear files when closing
    filesArray = [];
    formData = new FormData();
    ShowFilesbox.innerHTML = `<p class="no-files-text">No files selected</p>`;
    
    // Remove validation errors and requirements
    const validationError = document.querySelector('.validation-error');
    const requirementsBox = document.querySelector('.file-requirements-box');
    if (validationError) validationError.remove();
    if (requirementsBox) requirementsBox.remove();
};

InputTag.addEventListener('change', () => {
    const SelectedFiles = InputTag.files;
    handleFiles(SelectedFiles);
});

function handleExtraElements(optiontype){
    ProcessNeedsBox.innerHTML = '';

    if (optiontype === 'extension'){
        ProcessNeedsBox.innerHTML = `
            <h1 id="selection-heading">Audio Extension</h1>
            <div class="options-box" id="option-box">
                <input type="radio" name="extension" id="ext-mp3" value="mp3">
                <label for="ext-mp3">mp3</label>
                <input type="radio" name="extension" id="ext-wav" value="wav">
                <label for="ext-wav">wav</label>
                <input type="radio" name="extension" id="ext-aac" value="aac">
                <label for="ext-aac">aac</label>
                <input type="radio" name="extension" id="ext-m4a" value="m4a">
                <label for="ext-m4a">m4a</label>
                <input type="radio" name="extension" id="ext-ogg" value="ogg">
                <label for="ext-ogg">ogg</label>
                <input type="radio" name="extension" id="ext-flac" value="flac">
                <label for="ext-flac">flac</label>
            </div>
        `;
    }

    else if (optiontype === 'video-extension'){
        ProcessNeedsBox.innerHTML = `
        <h1 id="selection-heading">Video Extension</h1>
        <div class="options-box" id="option-box">
                <input type="radio" name="extension" id="ext-mp4" value="mp4">
                <label for="ext-mp4">mp4</label>
                <input type="radio" name="extension" id="ext-avi" value="avi">
                <label for="ext-avi">avi</label>
                <input type="radio" name="extension" id="ext-webm" value="webm">
                <label for="ext-webm">webm</label>
                <input type="radio" name="extension" id="ext-mov" value="mov">
                <label for="ext-mov">mov</label>
                <input type="radio" name="extension" id="ext-mkv" value="mkv">
                <label for="ext-mkv">mkv</label>
            </div>
        `;
    }

    else if (optiontype === 'resolution'){
        ProcessNeedsBox.innerHTML = `
        <h1 id="selection-heading">Resolution</h1>
        <div class="options-box" id="option-box">
                <input type="radio" name="resolution" id="res-480p" value="480p">
                <label for="res-480p">480p</label>
                <input type="radio" name="resolution" id="res-720p" value="720p">
                <label for="res-720p">720p</label>
                <input type="radio" name="resolution" id="res-1080p" value="1080p">
                <label for="res-1080p">1080p</label>
                <input type="radio" name="resolution" id="res-4k" value="4k">
                <label for="res-4k">4k</label>
            </div>
        `;
    }

    else if (optiontype === 'factor'){
        ProcessNeedsBox.innerHTML = `
        <h1 id="selection-heading">Volume Amount</h1>
        <div class="options-box" id="option-box">
                <input type="radio" name="factor" id="dpi-0.5" value="0.5">
                <label for="dpi-0.5">Half - 0.5</label>
                <input type="radio" name="factor" id="dpi-1" value="1">
                <label for="dpi-1">Original - 1</label>
                <input type="radio" name="factor" id="dpi-2" value="2">
                <label for="dpi-2">Double - 2</label>
                <input type="radio" name="factor" id="dpi-3" value="3">
                <label for="dpi-3">Triple - 3</label>
                <input type="radio" name="factor" id="dpi-4" value="4">
                <label for="dpi-4">Quadruple - 4</label>
                <input type="radio" name="factor" id="dpi-5" value="5">
                <label for="dpi-5">Quintuple - 5</label>
            </div>
        `;
    }

    else {
        console.error(`Error: Tool does not exits: ${optiontype}`)
    }
    
};

function GetSelectedRadio(){
    const SelectedRadio = ProcessNeedsBox.querySelector("input[type='radio']:checked")
    return SelectedRadio ? SelectedRadio.value: null;
};

['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
    document.addEventListener(eventName, (e) => {
        e.preventDefault();
        e.stopPropagation();
    }, false);
});

DragDropArea.addEventListener('dragover', (e) => {
    e.preventDefault()
    DragDropArea.classList.add('highlight');
});

DragDropArea.addEventListener('drop', (e) => {
    e.preventDefault()
    DragDropArea.classList.remove('highlight')
    const files = e.dataTransfer.files;
    handleFiles(files);
});

DragDropArea.addEventListener('dragleave', () => {
    DragDropArea.classList.remove('highlight')
})

DragDropArea.addEventListener('click', () =>{
    InputTag.click();
});

ShowFilesbox.addEventListener('click', (e) => {
    const clickedbutton = e.target.closest('.del-btn');
    
    if (clickedbutton){
        const fileNum = parseInt(clickedbutton.dataset.filenum);
        
        removefile(fileNum);
    };
});

// Updated handleFiles function with validation
function handleFiles(files){
    // Remove any existing validation errors
    const existingError = document.querySelector('.validation-error');
    if (existingError) {
        existingError.remove();
    }

    // Validate file size
    if (!validateFileSize(files)) {
        return;
    }
    
    // Validate files for current tool
    const validation = validateFilesForTool(files, toolToProcess);
    
    if (!validation.valid) {
        showValidationError(validation.invalidFiles, validation.message);
        
        // Only add valid files
        if (validation.validFiles.length > 0) {
            for (let file of validation.validFiles) {
                filesArray.push(file);
            }
        } else {
            // No valid files, don't proceed
            return;
        }
    } else {
        // All files are valid
        for (let i = 0; i < files.length; i++){
            filesArray.push(files[i]);     
        }
    }

    // Update form data
    formData = new FormData();
    filesArray.forEach(file => {
        formData.append('user-files', file);
    });

    // Display files
    ShowFilesbox.innerHTML = ``;
    filesArray.forEach((file, ind) => {
        displayFiles(file, ind);
    });
}

function removefile(index){
    filesArray.splice(index,1);

    formData = new FormData();
    filesArray.forEach(file =>{
        formData.append('user-files', file);
    })

    ShowFilesbox.innerHTML = ``;
    filesArray.forEach((file, i) => {
        displayFiles(file,i);
    }) 
};

// Enhanced displayFiles to show file type badge
function displayFiles(file, index){
    const filebox = document.createElement('div');
    filebox.className = 'file-box';
    
    const extension = getFileExtension(file.name);
    const extensionBadge = `<span class="file-extension-badge">${extension.toUpperCase()}</span>`;

    filebox.innerHTML = `
            <div style="display: flex; align-items: center; gap: 0.5rem; flex: 1; overflow: hidden;">
                ${extensionBadge}
                <p class="file-name">${file.name}</p>
            </div>
            <div class="size-btn-box"> 
                <span class="file-size">${(file.size / 1024).toFixed(0)} KB</span>
                <span class="del-btn" id="del" data-filenum="${index}">+</span>
            </div>
    `;
    ShowFilesbox.appendChild(filebox);
}

document.getElementById('proceed-btn').onclick = () => {
    if (SpecificTools.includes(toolToProcess)){
        if(ProcessNeedsBox.querySelector("input[type='radio']:checked")){
            SendAndProcessFiles();
        }else{
            ErrorBox.innerHTML = `<p id="error-message">Please Select an option to process.</p>`;
            ProcessNeedsBox.appendChild(ErrorBox)
        }
    }else{
        SendAndProcessFiles();
    }
};

// Progress Bar Functions
let progressInterval = null;
let currentProgress = 0;
let targetProgress = 0;

function showProgressBar() {
    if (progressContainer) {
        progressContainer.style.display = 'block';
    }
}

function hideProgressBar() {
    if (progressContainer) {
        progressContainer.style.display = 'none';
    }
    stopProgressAnimation();
}

function updateProgress(percent, status) {
    if (progressBarFill) {
        progressBarFill.style.width = percent + '%';
    }
    if (progressPercentage) {
        progressPercentage.textContent = Math.round(percent) + '%';
    }
    if (progressStatus && status) {
        progressStatus.textContent = status;
    }
}

function resetProgress() {
    currentProgress = 0;
    targetProgress = 0;
    updateProgress(0, 'Ready to process...');
    stopProgressAnimation();
}

function stopProgressAnimation() {
    if (progressInterval) {
        clearInterval(progressInterval);
        progressInterval = null;
    }
}

// Smooth progress animation
function animateProgress(target, status, speed = 50) {
    targetProgress = target;
    if (status) {
        updateProgress(currentProgress, status);
    }
    
    stopProgressAnimation();
    
    progressInterval = setInterval(() => {
        if (currentProgress < targetProgress) {
            currentProgress += 1;
            updateProgress(currentProgress, status);
        } else {
            stopProgressAnimation();
        }
    }, speed);
}

// Simulate realistic progress for long operations
function simulateProcessingProgress(startPercent, endPercent, durationMs, status) {
    currentProgress = startPercent;
    targetProgress = endPercent;
    
    const steps = endPercent - startPercent;
    const intervalTime = durationMs / steps;
    
    updateProgress(currentProgress, status);
    stopProgressAnimation();
    
    progressInterval = setInterval(() => {
        if (currentProgress < targetProgress - 5) {
            currentProgress += 1;
            updateProgress(currentProgress, status);
        } else {
            stopProgressAnimation();
        }
    }, intervalTime);
}

function SendAndProcessFiles(){
    showProgressBar();
    resetProgress();
    
    const proceedBtn = document.getElementById('proceed-btn');
    proceedBtn.disabled = true;
    proceedBtn.textContent = 'Processing...';
    
    animateProgress(15, 'Uploading files...', 30);
    
    fetch('/upload', {
        method: 'POST',
        body: formData
    })
    .then(response => {
        if (!response.ok) {
            throw new Error(`Upload failed with status: ${response.status}`);
        }
        animateProgress(30, 'Files uploaded successfully!', 20);
        return response.json();
    })
    .then(data => {
        if (data.status === 'success'){
            // Show rejected files warning if any
            if (data.invalid_files && data.invalid_files.length > 0) {
                const rejectedMsg = `Warning: ${data.invalid_files.length} file(s) were rejected due to invalid format.`;
                console.warn(rejectedMsg, data.invalid_files);
                // Optional: show toast notification
            }
            
            animateProgress(40, 'Preparing to process...', 25);
            
            const required_data = {
                'files_mapping': data.files_mapping, 
                'needed_arg': GetSelectedRadio()
            };
            
            setTimeout(() => {
                simulateProcessingProgress(40, 85, 3000, 'Processing files...');
            }, 500);
            
            return fetch(`/process/${TOOL_CONFIG[toolToProcess].route}`,{
                method: 'POST',
                headers:{
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(required_data)
            });
        } else {
            throw new Error(data.error || 'Upload failed');
        }
    })
    .then(res => {
        if (!res.ok) {
            return res.json().then(errData => {
                throw new Error(errData.error || `Processing failed with status: ${res.status}`);
            });
        }
        stopProgressAnimation();
        animateProgress(95, 'Finalizing...', 15);
        return res.json();
    })
    .then(process_data => {
        if (process_data.status === 'success'){
            console.log('Processing successful:', process_data);
            
            // Show failed files warning if any
            if (process_data.failed_files && process_data.failed_files.length > 0) {
                const failedMsg = `Note: ${process_data.failed_files.length} file(s) failed to process.`;
                console.warn(failedMsg, process_data.failed_files);
            }
            
            animateProgress(100, 'Processing complete!', 10);
            
            setTimeout(() => {
                handleDownload(process_data.successful_files);
                ProcessedFiles = process_data.successful_files;
                setTimeout(() => {
                    hideProgressBar();
                    resetProgress();
                }, 300);
            }, 800);
            
        } else {
            throw new Error(Array.isArray(process_data.error) ? process_data.error.join(', ') : process_data.error);
        }
        
        proceedBtn.disabled = false;
        proceedBtn.textContent = 'Process Files';
    })
    .catch(err => {
        console.error('Error:', err);
        stopProgressAnimation();
        currentProgress = 0;
        
        const errorMessage = err.message || 'An unexpected error occurred. Please try again.';
        updateProgress(0, 'Error occurred!');
        
        ErrorBox.innerHTML = `<p id="error-message">${errorMessage}</p>`;
        ProcessNeedsBox.appendChild(ErrorBox);
        
        setTimeout(() => {
            hideProgressBar();
            ErrorBox.remove();
        }, 5000);
        
        proceedBtn.disabled = false;
        proceedBtn.textContent = 'Process Files';
    });
}

// Enhanced download with error handling
function DownloadTheFiles(data, id) {
    if (!data?.[id]) {
        console.error('No file to download!');
        alert('File not found. It may have been deleted or expired.');
        return;
    }

    fetch(`/download-file/${id}`, {
        method: 'GET',
        credentials: 'same-origin'
    })
    .then(async res => {
        if (!res.ok) {
            const contentType = res.headers.get('content-type');
            if (contentType && contentType.includes('application/json')) {
                const json = await res.json();
                throw new Error(json.error || 'Download failed');
            }
            throw new Error(`Download failed with status: ${res.status}`);
        }
        return res.blob();
    })
    .then(blob => {
        if (blob.size === 0) {
            throw new Error('Downloaded file is empty');
        }
        
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = data[id].split(/[/\\]/).pop();
        document.body.appendChild(a);
        a.click();
        a.remove();
        window.URL.revokeObjectURL(url);
        
        console.log(`✓ Downloaded: ${a.download}`);
    })
    .catch(err => {
        console.error('Download error:', err);
        alert(`Download failed: ${err.message}`);
    });
}

// Enhanced download all with error handling
function DownloadAllAsZip(data) {
    if (!data) {
        console.error('No files to download!');
        alert('No files available for download.');
        return;
    }

    // Disable button during download
    const downloadBtn = document.getElementById('download-all-btn');
    if (downloadBtn) {
        downloadBtn.disabled = true;
        downloadBtn.textContent = 'Preparing download...';
    }

    fetch('/download-all', {
        method: 'GET',
        credentials: 'same-origin'
    })
    .then(res => {
        if (!res.ok) {
            return res.json().then(errData => {
                throw new Error(errData.error || `Download failed with status: ${res.status}`);
            }).catch(() => {
                throw new Error(`Download failed with status: ${res.status}`);
            });
        }
        return res.blob();
    })
    .then(blob => {
        if (blob.size === 0) {
            throw new Error('Downloaded zip file is empty');
        }
        
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = 'processed_files.zip';
        document.body.appendChild(a);
        a.click();
        a.remove();
        window.URL.revokeObjectURL(url);
        
        console.log('✓ Downloaded all files as zip');
    })
    .catch(err => {
        console.error('Download all error:', err);
        alert(`Failed to download files: ${err.message}`);
    })
    .finally(() => {
        if (downloadBtn) {
            downloadBtn.disabled = false;
            downloadBtn.textContent = 'Download All as ZIP';
        }
    });
}

// File size validation
function validateFileSize(files) {
    const MAX_FILE_SIZE = 500 * 1024 * 1024; // 500MB
    const oversizedFiles = [];
    
    for (let file of files) {
        if (file.size > MAX_FILE_SIZE) {
            oversizedFiles.push(file.name);
        }
    }
    
    if (oversizedFiles.length > 0) {
        alert(`The following files exceed the 500MB limit and cannot be uploaded:\n${oversizedFiles.join('\n')}`);
        return false;
    }
    
    return true;
}