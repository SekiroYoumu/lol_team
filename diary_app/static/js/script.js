// 初始化语音识别
let recognition;
let currentTextarea = null;
let currentStartButton = null;
let currentStopButton = null;
let currentStatus = null;

// 附件管理
let attachments = [];
const MAX_ATTACHMENTS = 3;

// 检查浏览器是否支持语音识别
if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
    console.log("浏览器支持语音识别API");
    // 创建语音识别对象
    recognition = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
    
    // 配置语音识别
    recognition.lang = 'zh-CN'; // 设置语言为中文
    recognition.continuous = false; // 设置为非连续模式，每次识别一段话
    recognition.interimResults = false; // 不需要中间结果
    
    // 设置事件处理程序
    recognition.onresult = function(event) {
        console.log("收到语音识别结果");
        const result = event.results[0][0].transcript;
        console.log("识别结果:", result);
        
        if (currentTextarea) {
            // 将识别结果添加到文本框
            const currentValue = currentTextarea.value;
            const cursorPos = currentTextarea.selectionStart;
            
            // 在光标位置插入文本
            currentTextarea.value = 
                currentValue.substring(0, cursorPos) + 
                result + 
                currentValue.substring(cursorPos);
            
            // 更新光标位置
            currentTextarea.selectionStart = cursorPos + result.length;
            currentTextarea.selectionEnd = cursorPos + result.length;
            
            // 更新状态
            if (currentStatus) {
                currentStatus.textContent = '识别完成';
            }
        }
    };
    
    recognition.onerror = function(event) {
        console.error("语音识别错误:", event.error);
        if (currentStatus) {
            currentStatus.textContent = '错误: ' + event.error;
        }
        
        // 重置按钮状态
        if (currentStartButton && currentStopButton) {
            currentStartButton.classList.remove('d-none');
            currentStopButton.classList.add('d-none');
        }
    };
    
    recognition.onend = function() {
        console.log("语音识别结束");
        // 重置按钮状态
        if (currentStartButton && currentStopButton) {
            currentStartButton.classList.remove('d-none');
            currentStopButton.classList.add('d-none');
        }
        
        if (currentTextarea) {
            currentTextarea.classList.remove('recording');
        }
    };
} else {
    console.error("浏览器不支持语音识别API");
}

// 开始录音
function startRecording(textarea, startBtn, stopBtn, status) {
    // 如果已经在录制，先停止
    if (currentTextarea) {
        stopRecording();
    }
    
    currentTextarea = textarea;
    currentStartButton = startBtn;
    currentStopButton = stopBtn;
    currentStatus = status;
    
    try {
        recognition.start();
        console.log("开始语音识别");
        currentStatus.textContent = '正在录音...请说话';
        currentStartButton.classList.add('d-none');
        currentStopButton.classList.remove('d-none');
        currentTextarea.classList.add('recording');
    } catch (error) {
        console.error('启动语音识别失败:', error);
        currentStatus.textContent = '启动失败: ' + error.message;
    }
}

// 停止录音
function stopRecording() {
    if (currentTextarea) {
        try {
            recognition.stop();
            console.log("停止语音识别");
        } catch (error) {
            console.error('停止语音识别失败:', error);
        }
        
        currentTextarea.classList.remove('recording');
        currentStartButton.classList.remove('d-none');
        currentStopButton.classList.add('d-none');
        
        currentTextarea = null;
        currentStartButton = null;
        currentStopButton = null;
    }
}

// 生成九宫格
function generateGrid() {
    const diaryContent = document.getElementById('diaryContent').value.trim();
    
    if (!diaryContent) {
        alert('请输入日记内容');
        return;
    }
    
    // 显示加载指示器
    document.getElementById('loadingIndicator').classList.remove('d-none');
    document.getElementById('gridContainer').classList.add('d-none');
    
    // 发送请求到后端
    fetch('/api/process', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ diary_content: diaryContent }),
    })
    .then(response => {
        if (!response.ok) {
            throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }
        return response.json();
    })
    .then(data => {
        if (data.success) {
            // 隐藏加载指示器
            document.getElementById('loadingIndicator').classList.add('d-none');
            document.getElementById('gridContainer').classList.remove('d-none');
            
            // 存储原始数据，用于放弃修改时恢复
            window.originalData = {
                reflection_summary: data.result.reflection_summary || '',
                grid_data: data.result.grid_data || [],
                plan_summary: data.result.plan_summary || ''
            };
            
            // 填充今日复盘摘要
            document.getElementById('reflectionSummary').value = data.result.reflection_summary || '';
            
            // 填充九宫格
            const gridData = data.result.grid_data;
            for (let i = 0; i < 9; i++) {
                document.getElementById(`cell-${i}`).value = gridData[i] || '';
            }
            
            // 填充明日计划
            document.getElementById('planSummary').value = data.result.plan_summary || '';
        } else {
            // 显示具体的错误信息
            const errorMsg = data.message || '生成内容失败，请稍后重试';
            alert(errorMsg);
            document.getElementById('loadingIndicator').classList.add('d-none');
        }
    })
    .catch(error => {
        console.error('请求错误:', error);
        
        // 根据错误类型提供更友好的提示
        let errorMessage = '网络错误，请稍后重试';
        if (error.message.includes('timeout')) {
            errorMessage = 'AI服务响应超时，请稍后重试';
        } else if (error.message.includes('500')) {
            errorMessage = 'AI服务暂时不可用，请稍后重试';
        } else if (error.message.includes('404')) {
            errorMessage = '服务接口异常，请联系技术支持';
        }
        
        alert(errorMessage);
        document.getElementById('loadingIndicator').classList.add('d-none');
    });
}

// 保存为图片
function saveAsImage() {
    const gridContainer = document.getElementById('gridContainer');
    
    html2canvas(gridContainer).then(canvas => {
        const link = document.createElement('a');
        link.download = `日记分析_${new Date().toLocaleDateString()}.png`;
        link.href = canvas.toDataURL('image/png');
        link.click();
    });
}

// 加载历史记录
function loadHistory() {
    fetch('/api/history')
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                const historyList = document.getElementById('historyList');
                historyList.innerHTML = '';
                
                if (data.entries.length === 0) {
                    historyList.innerHTML = '<div class="list-group-item">暂无历史记录</div>';
                    return;
                }
                
                data.entries.forEach(entry => {
                    const date = new Date(entry.date).toLocaleDateString();
                    const item = document.createElement('a');
                    item.href = '#';
                    item.className = 'list-group-item list-group-item-action history-item';
                    item.innerHTML = `
                        <div class="d-flex w-100 justify-content-between">
                            <h5 class="mb-1">日记 - ${date}</h5>
                        </div>
                        <p class="mb-1">${entry.reflection.substring(0, 50)}${entry.reflection.length > 50 ? '...' : ''}</p>
                    `;
                    
                    item.addEventListener('click', (e) => {
                        e.preventDefault();
                        loadEntry(entry.id);
                    });
                    
                    historyList.appendChild(item);
                });
            } else {
                alert('加载历史记录失败: ' + (data.message || '未知错误'));
            }
        })
        .catch(error => {
            console.error('请求错误:', error);
            alert('网络错误，请稍后重试');
        });
}

// 加载单个日记
function loadEntry(entryId) {
    fetch(`/api/entry/${entryId}`)
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                const entry = data.entry;
                
                // 填充表单
                document.getElementById('reflection').value = entry.reflection;
                document.getElementById('plan').value = entry.plan;
                
                // 显示九宫格
                document.getElementById('gridContainer').classList.remove('d-none');
                
                // 填充九宫格
                const gridData = entry.grid_data;
                for (let i = 0; i < 9; i++) {
                    document.getElementById(`cell-${i}`).textContent = gridData[i] || '';
                }
                
                // 关闭模态框
                const historyModal = bootstrap.Modal.getInstance(document.getElementById('historyModal'));
                historyModal.hide();
            } else {
                alert('加载日记失败: ' + (data.message || '未知错误'));
            }
        })
        .catch(error => {
            console.error('请求错误:', error);
            alert('网络错误，请稍后重试');
        });
}

// 页面加载完成后初始化事件监听
document.addEventListener('DOMContentLoaded', () => {
    // 日记内容语音输入
    const diaryTextarea = document.getElementById('diaryContent');
    const startVoiceBtn = document.getElementById('startVoice');
    const stopVoiceBtn = document.getElementById('stopVoice');
    const voiceStatus = document.getElementById('voiceStatus');
    
    if (startVoiceBtn) {
        console.log("找到语音按钮，添加事件监听器");
        startVoiceBtn.addEventListener('click', () => {
            console.log("点击开始语音按钮");
            startRecording(diaryTextarea, startVoiceBtn, stopVoiceBtn, voiceStatus);
        });
    } else {
        console.error("未找到开始语音按钮");
    }
    
    if (stopVoiceBtn) {
        stopVoiceBtn.addEventListener('click', () => {
            console.log("点击停止语音按钮");
            stopRecording();
        });
    }
    
    // 生成九宫格
    const generateBtn = document.getElementById('generateGrid');
    if (generateBtn) {
        generateBtn.addEventListener('click', generateGrid);
    }
    
    // 保存为图片
    const saveBtn = document.getElementById('saveAsImage');
    if (saveBtn) {
        saveBtn.addEventListener('click', saveAsImage);
    }
    
    // 查看历史
    const historyBtn = document.getElementById('viewHistory');
    if (historyBtn) {
        historyBtn.addEventListener('click', () => {
            loadHistory();
            const historyModal = new bootstrap.Modal(document.getElementById('historyModal'));
            historyModal.show();
        });
    }
    
    // 保存日记
    const saveDiaryBtn = document.getElementById('saveDiary');
    if (saveDiaryBtn) {
        saveDiaryBtn.addEventListener('click', saveDiary);
    }
    
    // 放弃修改
    const discardChangesBtn = document.getElementById('discardChanges');
    if (discardChangesBtn) {
        discardChangesBtn.addEventListener('click', discardChanges);
    }
    
    // 附件上传
    const attachmentInput = document.getElementById('attachmentInput');
    const attachmentUploadArea = document.querySelector('.attachment-upload-area');
    
    if (attachmentInput) {
        attachmentInput.addEventListener('change', handleFileSelect);
    }
    
    if (attachmentUploadArea) {
        // 拖拽上传
        attachmentUploadArea.addEventListener('dragover', (e) => {
            e.preventDefault();
            attachmentUploadArea.classList.add('border-primary');
        });
        
        attachmentUploadArea.addEventListener('dragleave', (e) => {
            e.preventDefault();
            attachmentUploadArea.classList.remove('border-primary');
        });
        
        attachmentUploadArea.addEventListener('drop', (e) => {
            e.preventDefault();
            attachmentUploadArea.classList.remove('border-primary');
            const files = e.dataTransfer.files;
            handleFiles(files);
        });
        
        // 点击上传
        attachmentUploadArea.addEventListener('click', (e) => {
            if (e.target.tagName !== 'BUTTON') {
                attachmentInput.click();
            }
        });
    }
});

// 保存日记功能
function saveDiary() {
    // 获取当前编辑的内容
    const reflectionSummaryEl = document.getElementById('reflectionSummary');
    const planSummaryEl = document.getElementById('planSummary');
    const diaryContentEl = document.getElementById('diaryContent');
    
    // 检查元素是否存在
    if (!reflectionSummaryEl || !planSummaryEl || !diaryContentEl) {
        alert('页面元素未找到，请刷新页面后重试');
        return;
    }
    
    const reflectionSummary = reflectionSummaryEl.value;
    const planSummary = planSummaryEl.value;
    const gridData = [];
    
    for (let i = 0; i < 9; i++) {
        const cellEl = document.getElementById(`cell-${i}`);
        if (cellEl) {
            gridData.push(cellEl.value || '');
        } else {
            gridData.push('');
        }
    }
    
    // 获取原始日记内容
    const diaryContent = diaryContentEl.value;
    
    // 发送保存请求
    fetch('/api/diary/save', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            diary_content: diaryContent,
            reflection_summary: reflectionSummary,
            grid_data: gridData,
            plan_summary: planSummary,
            attachments: attachments
        }),
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            alert('日记保存成功！');
            // 更新原始数据
            window.originalData = {
                reflection_summary: reflectionSummary,
                grid_data: gridData,
                plan_summary: planSummary
            };
        } else {
            alert('保存失败: ' + (data.message || '未知错误'));
        }
    })
    .catch(error => {
        console.error('保存错误:', error);
        alert('网络错误，请稍后重试');
    });
}

// 放弃修改功能
function discardChanges() {
    // 清空所有内容
    document.getElementById('diaryContent').value = '';
    document.getElementById('reflectionSummary').value = '';
    document.getElementById('planSummary').value = '';
    
    // 清空九宫格
    const gridItems = document.querySelectorAll('.grid-item textarea');
    gridItems.forEach(item => {
        item.value = '';
    });
    
    // 清空附件
    attachments = [];
    updateAttachmentPreview();
    
    // 隐藏结果区域
    document.getElementById('gridContainer').classList.add('d-none');
}

// 附件处理函数
function handleFileSelect(event) {
    const files = event.target.files;
    handleFiles(files);
}

function handleFiles(files) {
    if (attachments.length >= MAX_ATTACHMENTS) {
        alert(`最多只能上传${MAX_ATTACHMENTS}个附件`);
        return;
    }
    
    for (let i = 0; i < files.length && attachments.length < MAX_ATTACHMENTS; i++) {
        const file = files[i];
        
        // 检查文件大小 (16MB)
        if (file.size > 16 * 1024 * 1024) {
            alert(`文件 "${file.name}" 太大，请选择小于16MB的文件`);
            continue;
        }
        
        // 检查文件类型
        const allowedTypes = ['image/png', 'image/jpeg', 'image/jpg', 'image/gif', 
                             'application/pdf', 'application/msword', 
                             'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
                             'text/plain'];
        
        if (!allowedTypes.includes(file.type)) {
            alert(`文件 "${file.name}" 格式不支持`);
            continue;
        }
        
        uploadFile(file);
    }
}

function uploadFile(file) {
    const formData = new FormData();
    formData.append('file', file);
    
    // 显示上传进度
    const progressId = 'progress_' + Date.now();
    addProgressIndicator(file.name, progressId);
    
    fetch('/api/upload', {
        method: 'POST',
        body: formData
    })
    .then(response => response.json())
    .then(data => {
        removeProgressIndicator(progressId);
        
        if (data.success) {
            attachments.push({
                filename: data.filename,
                original_name: data.original_name,
                url: data.url,
                size: data.size,
                type: file.type
            });
            updateAttachmentPreview();
        } else {
            alert('上传失败: ' + data.message);
        }
    })
    .catch(error => {
        removeProgressIndicator(progressId);
        console.error('上传错误:', error);
        alert('上传失败，请重试');
    });
}

function addProgressIndicator(filename, progressId) {
    const previewContainer = document.getElementById('attachmentPreview');
    const progressDiv = document.createElement('div');
    progressDiv.id = progressId;
    progressDiv.className = 'mb-2';
    progressDiv.innerHTML = `
        <div class="d-flex align-items-center">
            <div class="spinner-border spinner-border-sm me-2" role="status"></div>
            <span>正在上传: ${filename}</span>
        </div>
    `;
    previewContainer.appendChild(progressDiv);
}

function removeProgressIndicator(progressId) {
    const progressDiv = document.getElementById(progressId);
    if (progressDiv) {
        progressDiv.remove();
    }
}

function updateAttachmentPreview() {
    const previewContainer = document.getElementById('attachmentPreview');
    previewContainer.innerHTML = '';
    
    if (attachments.length === 0) {
        return;
    }
    
    const attachmentList = document.createElement('div');
    attachmentList.className = 'row g-2';
    
    attachments.forEach((attachment, index) => {
        const attachmentItem = document.createElement('div');
        attachmentItem.className = 'col-md-4';
        
        const isImage = attachment.type.startsWith('image/');
        const fileSize = formatFileSize(attachment.size);
        
        attachmentItem.innerHTML = `
            <div class="card">
                <div class="card-body p-2">
                    ${isImage ? 
                        `<img src="${attachment.url}" class="img-fluid rounded mb-2" style="max-height: 100px; width: 100%; object-fit: cover;" alt="${attachment.original_name}">` :
                        `<div class="text-center py-3">
                            <i class="bi bi-file-earmark fs-1 text-muted"></i>
                        </div>`
                    }
                    <h6 class="card-title small mb-1" title="${attachment.original_name}">${truncateFilename(attachment.original_name, 20)}</h6>
                    <p class="card-text small text-muted mb-2">${fileSize}</p>
                    <button class="btn btn-sm btn-outline-danger w-100" onclick="removeAttachment(${index})">
                        <i class="bi bi-trash"></i> 删除
                    </button>
                </div>
            </div>
        `;
        
        attachmentList.appendChild(attachmentItem);
    });
    
    previewContainer.appendChild(attachmentList);
}

function removeAttachment(index) {
    attachments.splice(index, 1);
    updateAttachmentPreview();
}

function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

function truncateFilename(filename, maxLength) {
    if (filename.length <= maxLength) return filename;
    const ext = filename.split('.').pop();
    const name = filename.substring(0, filename.lastIndexOf('.'));
    const truncatedName = name.substring(0, maxLength - ext.length - 4) + '...';
    return truncatedName + '.' + ext;
}