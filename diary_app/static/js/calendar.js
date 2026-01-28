// 日历页面JavaScript功能
class DiaryCalendar {
    constructor() {
        this.currentDate = new Date();
        this.calendarData = {};
        this.init();
    }

    init() {
        this.bindEvents();
        this.renderCalendar();
        this.loadCalendarData();
    }

    bindEvents() {
        // 上一月按钮
        document.getElementById('prevMonth').addEventListener('click', () => {
            this.currentDate.setMonth(this.currentDate.getMonth() - 1);
            this.renderCalendar();
            this.loadCalendarData();
        });

        // 下一月按钮
        document.getElementById('nextMonth').addEventListener('click', () => {
            this.currentDate.setMonth(this.currentDate.getMonth() + 1);
            this.renderCalendar();
            this.loadCalendarData();
        });
    }

    renderCalendar() {
        const year = this.currentDate.getFullYear();
        const month = this.currentDate.getMonth();
        
        // 更新月份标题
        const monthNames = [
            '1月', '2月', '3月', '4月', '5月', '6月',
            '7月', '8月', '9月', '10月', '11月', '12月'
        ];
        document.getElementById('currentMonth').textContent = `${year}年${monthNames[month]}`;

        // 获取当月第一天和最后一天
        const firstDay = new Date(year, month, 1);
        const lastDay = new Date(year, month + 1, 0);
        const firstDayWeek = firstDay.getDay(); // 0=周日, 1=周一, ...
        const daysInMonth = lastDay.getDate();

        // 获取上月最后几天
        const prevMonth = new Date(year, month - 1, 0);
        const daysInPrevMonth = prevMonth.getDate();

        const calendarDays = document.getElementById('calendarGrid');
        // 清除之前的日期格子，但保留星期标题（前7个元素）
        const headers = calendarDays.querySelectorAll('.calendar-day-header');
        calendarDays.innerHTML = '';
        // 重新添加星期标题
        headers.forEach(header => calendarDays.appendChild(header));

        let dayCount = 1;
        let nextMonthDay = 1;

        // 生成6周的日历格子
        for (let week = 0; week < 6; week++) {
            for (let day = 0; day < 7; day++) {
                const dayElement = document.createElement('div');
                dayElement.className = 'calendar-day';
                
                const dayIndex = week * 7 + day;
                
                if (dayIndex < firstDayWeek) {
                    // 上个月的日期
                    const prevMonthDate = daysInPrevMonth - firstDayWeek + dayIndex + 1;
                    dayElement.classList.add('other-month');
                    dayElement.innerHTML = `<div class="day-number">${prevMonthDate}</div>`;
                } else if (dayCount <= daysInMonth) {
                    // 当前月的日期
                    const currentDateStr = `${year}-${String(month + 1).padStart(2, '0')}-${String(dayCount).padStart(2, '0')}`;
                    
                    dayElement.innerHTML = `<div class="day-number">${dayCount}</div><div class="diary-preview" id="preview-${currentDateStr}"></div>`;
                    dayElement.dataset.date = currentDateStr;
                    
                    // 检查是否是今天
                    const today = new Date();
                    if (year === today.getFullYear() && 
                        month === today.getMonth() && 
                        dayCount === today.getDate()) {
                        dayElement.classList.add('today');
                    }
                    
                    // 添加点击事件
                    dayElement.addEventListener('click', () => {
                        this.showDiaryDetails(currentDateStr);
                    });
                    
                    dayCount++;
                } else {
                    // 下个月的日期
                    dayElement.classList.add('other-month');
                    dayElement.innerHTML = `<div class="day-number">${nextMonthDay}</div>`;
                    nextMonthDay++;
                }
                
                calendarDays.appendChild(dayElement);
            }
            
            // 如果已经显示完当月所有日期，且下个月日期已经显示了一些，就停止
            if (dayCount > daysInMonth && nextMonthDay > 7) {
                break;
            }
        }
    }

    async loadCalendarData() {
        try {
            const year = this.currentDate.getFullYear();
            const month = this.currentDate.getMonth() + 1;
            
            const response = await fetch(`/api/calendar/${year}/${month}`);
            const data = await response.json();
            
            if (data.success) {
                this.calendarData = data.calendar_data;
                this.updateCalendarDisplay();
            } else {
                console.error('加载日历数据失败:', data.message);
            }
        } catch (error) {
            console.error('加载日历数据出错:', error);
        }
    }

    updateCalendarDisplay() {
        // 清除所有日记指示器和预览内容
        document.querySelectorAll('.calendar-day').forEach(day => {
            day.classList.remove('has-diary');
            const indicator = day.querySelector('.diary-indicator');
            if (indicator) {
                indicator.remove();
            }
            // 清除预览内容
            const previewElement = day.querySelector('.diary-preview');
            if (previewElement) {
                previewElement.textContent = '';
            }
        });

        // 更新有日记的日期
        Object.keys(this.calendarData).forEach(date => {
            const dayElement = document.querySelector(`[data-date="${date}"]`);
            if (dayElement) {
                dayElement.classList.add('has-diary');
                
                // 添加日记指示器
                const indicator = document.createElement('div');
                indicator.className = 'diary-indicator';
                dayElement.appendChild(indicator);
                
                // 显示日记预览
                const entries = this.calendarData[date];
                const previewElement = dayElement.querySelector('.diary-preview');
                if (previewElement && entries.length > 0) {
                    previewElement.textContent = entries[0].content;
                    if (entries.length > 1) {
                        previewElement.textContent += ` (共${entries.length}篇)`;
                    }
                }
            }
        });
    }

    async showDiaryDetails(date) {
        const modal = new bootstrap.Modal(document.getElementById('diaryModal'));
        const modalTitle = document.getElementById('diaryModalTitle');
        const modalContent = document.getElementById('diaryModalContent');
        const addDiaryBtn = document.getElementById('addDiaryBtn');
        const editDiaryBtn = document.getElementById('editDiaryBtn');
        const exportWordBtn = document.getElementById('exportWordBtn');
        const exportPngBtn = document.getElementById('exportPngBtn');
        
        modalTitle.textContent = `${date} 的日记`;
        modalContent.innerHTML = `
            <div class="text-center">
                <div class="spinner-border" role="status">
                    <span class="visually-hidden">加载中...</span>
                </div>
            </div>
        `;
        
        // 隐藏所有按钮
        addDiaryBtn.style.display = 'none';
        editDiaryBtn.style.display = 'none';
        exportWordBtn.style.display = 'none';
        exportPngBtn.style.display = 'none';
        
        modal.show();
        
        try {
            const response = await fetch(`/api/diary/date/${date}`);
            const data = await response.json();
            
            if (data.success && data.entries.length > 0) {
                this.renderDiaryDetails(data.entries, modalContent);
                
                // 显示编辑和导出按钮
                const firstEntry = data.entries[0];
                editDiaryBtn.style.display = 'inline-block';
                exportWordBtn.style.display = 'inline-block';
                exportPngBtn.style.display = 'inline-block';
                
                // 绑定按钮事件
                editDiaryBtn.onclick = () => this.showEditDiaryModal(firstEntry, date);
                exportWordBtn.onclick = () => this.exportDiary(firstEntry.id, 'word');
                exportPngBtn.onclick = () => this.exportDiary(firstEntry.id, 'png');
            } else {
                modalContent.innerHTML = `
                    <div class="alert alert-info">
                        <i class="fas fa-info-circle"></i> ${data.message || '这一天还没有日记'}
                    </div>
                `;
                // 显示补充日记按钮
                addDiaryBtn.style.display = 'inline-block';
                addDiaryBtn.onclick = () => this.showAddDiaryModal(date);
            }
        } catch (error) {
            console.error('加载日记详情出错:', error);
            modalContent.innerHTML = `
                <div class="alert alert-danger">
                    <i class="fas fa-exclamation-triangle"></i> 加载失败，请稍后重试
                </div>
            `;
        }
    }

    renderDiaryDetails(entries, container) {
        let html = '';
        
        entries.forEach((entry, index) => {
            html += `
                <div class="diary-entry mb-4 ${index > 0 ? 'border-top pt-4' : ''}">
                    <div class="d-flex justify-content-between align-items-center mb-3">
                        <h6 class="mb-0">📝 日记 #${entry.id}</h6>
                        <div class="d-flex align-items-center gap-2">
                            <small class="text-muted">${entry.datetime}</small>
                            <button class="btn btn-sm btn-outline-danger" onclick="diaryCalendar.deleteDiary(${entry.id}, '${entry.date}')">
                                <i class="fas fa-trash"></i> 删除
                            </button>
                        </div>
                    </div>
                    
                    <div class="diary-content mb-3">
                        <h6>📖 日记内容</h6>
                        <div class="p-3 bg-light rounded">
                            ${entry.content.replace(/\n/g, '<br>')}
                        </div>
                    </div>
                    
                    ${entry.attachments && entry.attachments.length > 0 ? `
                        <div class="attachments-section mb-3">
                            <h6>📎 附件</h6>
                            <div class="attachments-list">
                                ${entry.attachments.map(attachment => `
                                    <div class="attachment-item d-flex align-items-center justify-content-between p-2 border rounded mb-2">
                                        <div class="d-flex align-items-center">
                                            <i class="fas ${this.getFileIcon(attachment.filename)} me-2"></i>
                                            <span class="attachment-name">${attachment.filename}</span>
                                            <small class="text-muted ms-2">(${this.formatFileSize(attachment.size)})</small>
                                        </div>
                                        <div class="attachment-actions">
                                            ${this.isImageFile(attachment.filename) ? `
                                                <button class="btn btn-sm btn-outline-primary me-1" onclick="diaryCalendar.previewAttachment('${attachment.filename}')">
                                                    <i class="fas fa-eye"></i> 预览
                                                </button>
                                            ` : ''}
                                            <button class="btn btn-sm btn-outline-success" onclick="diaryCalendar.downloadAttachment('${attachment.filename}')">
                                                <i class="fas fa-download"></i> 下载
                                            </button>
                                        </div>
                                    </div>
                                `).join('')}
                            </div>
                        </div>
                    ` : ''}
                    
                    <div class="reflection-summary mb-3">
                        <h6>🤔 反思总结</h6>
                        <div class="p-3 bg-info bg-opacity-10 rounded">
                            ${entry.reflection.replace(/\n/g, '<br>')}
                        </div>
                    </div>
                    
                    <div class="plan-summary mb-3">
                        <h6>📋 计划总结</h6>
                        <div class="p-3 bg-success bg-opacity-10 rounded">
                            ${entry.plan.replace(/\n/g, '<br>')}
                        </div>
                    </div>
                    
                    ${entry.grid_data && entry.grid_data.length > 0 ? `
                        <div class="nine-square-grid">
                            <h6>🎯 九宫格关键词</h6>
                            <div class="grid-container">
                                ${entry.grid_data.map(item => `
                                    <div class="grid-item">
                                        <div class="keyword">${item || '暂无'}</div>
                                    </div>
                                `).join('')}
                            </div>
                        </div>
                    ` : ''}
                </div>
            `;
        });
        
        container.innerHTML = html;
    }

    // 删除日记
    async deleteDiary(diaryId, date) {
        // 创建自定义确认对话框
        const result = await this.showConfirmDialog(
            '确认删除', 
            `确定要删除 ${date} 的日记吗？此操作不可撤销。`
        );
        
        if (!result) {
            return; // 用户点击取消，直接返回
        }

        try {
            const response = await fetch(`/api/diary/${diaryId}`, {
                method: 'DELETE'
            });
            const data = await response.json();

            if (data.success) {
                alert('日记删除成功！');
                
                // 重新加载日历数据
                await this.loadCalendarData();
                this.updateCalendarDisplay();
                
                // 重新加载当前模态框的内容
                const modalContent = document.getElementById('diaryModalContent');
                modalContent.innerHTML = `
                    <div class="text-center">
                        <div class="spinner-border" role="status">
                            <span class="visually-hidden">加载中...</span>
                        </div>
                    </div>
                `;
                
                try {
                    const refreshResponse = await fetch(`/api/diary/date/${date}`);
                    const refreshData = await refreshResponse.json();
                    
                    if (refreshData.success && refreshData.entries.length > 0) {
                        this.renderDiaryDetails(refreshData.entries, modalContent);
                    } else {
                        modalContent.innerHTML = `
                            <div class="alert alert-info">
                                <i class="fas fa-info-circle"></i> 该日期没有日记记录
                            </div>
                        `;
                    }
                } catch (error) {
                    console.error('刷新日记详情出错:', error);
                    modalContent.innerHTML = `
                        <div class="alert alert-danger">
                            <i class="fas fa-exclamation-triangle"></i> 刷新失败，请稍后重试
                        </div>
                    `;
                }
            } else {
                alert('删除失败: ' + (data.message || '未知错误'));
            }
        } catch (error) {
            console.error('删除日记出错:', error);
            alert('网络错误，请稍后重试');
        }
    }

    // 显示自定义确认对话框
    showConfirmDialog(title, message) {
        return new Promise((resolve) => {
            // 创建模态框HTML
            const modalHtml = `
                <div class="modal fade" id="confirmModal" tabindex="-1" data-bs-backdrop="static" data-bs-keyboard="false">
                    <div class="modal-dialog">
                        <div class="modal-content">
                            <div class="modal-header">
                                <h5 class="modal-title">${title}</h5>
                            </div>
                            <div class="modal-body">
                                <p>${message}</p>
                            </div>
                            <div class="modal-footer">
                                <button type="button" class="btn btn-secondary" id="confirmCancel">取消</button>
                                <button type="button" class="btn btn-danger" id="confirmOk">确认</button>
                            </div>
                        </div>
                    </div>
                </div>
            `;
            
            // 移除已存在的确认模态框
            const existingModal = document.getElementById('confirmModal');
            if (existingModal) {
                existingModal.remove();
            }
            
            // 添加新的模态框到页面
            document.body.insertAdjacentHTML('beforeend', modalHtml);
            
            const modal = new bootstrap.Modal(document.getElementById('confirmModal'));
            const cancelBtn = document.getElementById('confirmCancel');
            const okBtn = document.getElementById('confirmOk');
            
            // 绑定事件
            cancelBtn.addEventListener('click', () => {
                modal.hide();
                resolve(false); // 返回false表示取消
            });
            
            okBtn.addEventListener('click', () => {
                modal.hide();
                resolve(true); // 返回true表示确认
            });
            
            // 模态框关闭时清理
            document.getElementById('confirmModal').addEventListener('hidden.bs.modal', () => {
                document.getElementById('confirmModal').remove();
            });
            
            modal.show();
        });
    }

    // 显示补充日记模态框
    showAddDiaryModal(date) {
        const addModal = new bootstrap.Modal(document.getElementById('addDiaryModal'));
        const addDiaryDate = document.getElementById('addDiaryDate');
        const addDiaryContent = document.getElementById('addDiaryContent');
        const confirmAddBtn = document.getElementById('confirmAddDiary');

        addDiaryDate.value = date;
        addDiaryContent.value = '';

        // 绑定保存事件
        confirmAddBtn.onclick = () => this.addDiary(date);

        addModal.show();
    }

    // 添加日记
    async addDiary(date) {
        const content = document.getElementById('addDiaryContent').value.trim();
        
        if (!content) {
            alert('请输入日记内容');
            return;
        }

        try {
            const response = await fetch('/api/diary/add', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    date: date,
                    content: content
                })
            });
            const data = await response.json();

            if (data.success) {
                alert('日记添加成功！');
                // 关闭模态框
                const addModal = bootstrap.Modal.getInstance(document.getElementById('addDiaryModal'));
                addModal.hide();
                // 重新加载日历数据
                await this.loadCalendarData();
                this.updateCalendarDisplay();
            } else {
                alert('添加失败: ' + (data.message || '未知错误'));
            }
        } catch (error) {
            console.error('添加日记出错:', error);
            alert('网络错误，请稍后重试');
        }
    }

    showEditDiaryModal(entry, date) {
        const modal = new bootstrap.Modal(document.getElementById('editDiaryModal'));
        const modalTitle = document.getElementById('editDiaryModalTitle');
        
        modalTitle.textContent = `编辑 ${date} 的日记`;
        
        // 填充表单数据
        document.getElementById('editDiaryDate').value = date;
        document.getElementById('editDiaryContent').value = entry.content || '';
        document.getElementById('editReflectionSummary').value = entry.reflection_summary || '';
        document.getElementById('editPlanSummary').value = entry.plan_summary || '';
        
        // 绑定保存按钮事件
        const confirmBtn = document.getElementById('confirmEditDiary');
        confirmBtn.onclick = () => this.editDiary(entry.id, date);
        
        modal.show();
    }

    async editDiary(diaryId, date) {
        const content = document.getElementById('editDiaryContent').value.trim();
        const reflectionSummary = document.getElementById('editReflectionSummary').value.trim();
        const planSummary = document.getElementById('editPlanSummary').value.trim();
        
        if (!content) {
            alert('日记内容不能为空');
            return;
        }
        
        try {
            const response = await fetch('/api/diary/save', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    diary_id: diaryId,
                    diary_content: content,
                    reflection_summary: reflectionSummary,
                    plan_summary: planSummary,
                    grid_data: null,
                    attachments: []
                })
            });
            const data = await response.json();

            if (data.success) {
                alert('日记修改成功！');
                // 关闭模态框
                const editModal = bootstrap.Modal.getInstance(document.getElementById('editDiaryModal'));
                editModal.hide();
                // 关闭详情模态框
                const detailModal = bootstrap.Modal.getInstance(document.getElementById('diaryModal'));
                detailModal.hide();
                // 重新加载日历数据
                this.loadCalendarData();
            } else {
                alert('修改失败：' + data.message);
            }
        } catch (error) {
            console.error('修改日记出错:', error);
            alert('修改日记失败，请稍后重试');
        }
    }

    exportDiary(diaryId, format) {
        const url = `/api/export/${format}/${diaryId}`;
        
        // 创建一个临时的a标签来触发下载
        const link = document.createElement('a');
        link.href = url;
        link.download = `diary_${diaryId}.${format === 'word' ? 'docx' : 'png'}`;
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
    }

    // 获取文件图标
    getFileIcon(filename) {
        const ext = filename.toLowerCase().split('.').pop();
        const iconMap = {
            'pdf': 'fa-file-pdf',
            'doc': 'fa-file-word',
            'docx': 'fa-file-word',
            'txt': 'fa-file-alt',
            'png': 'fa-file-image',
            'jpg': 'fa-file-image',
            'jpeg': 'fa-file-image',
            'gif': 'fa-file-image'
        };
        return iconMap[ext] || 'fa-file';
    }

    // 格式化文件大小
    formatFileSize(bytes) {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    }

    // 判断是否为图片文件
    isImageFile(filename) {
        const ext = filename.toLowerCase().split('.').pop();
        return ['png', 'jpg', 'jpeg', 'gif'].includes(ext);
    }

    // 预览附件（图片）
    previewAttachment(filename) {
        const modal = document.createElement('div');
        modal.className = 'modal fade';
        modal.innerHTML = `
            <div class="modal-dialog modal-lg">
                <div class="modal-content">
                    <div class="modal-header">
                        <h5 class="modal-title">预览: ${filename}</h5>
                        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                    </div>
                    <div class="modal-body text-center">
                        <img src="/uploads/${filename}" class="img-fluid" alt="${filename}" style="max-height: 70vh;">
                    </div>
                    <div class="modal-footer">
                        <button type="button" class="btn btn-success" onclick="diaryCalendar.downloadAttachment('${filename}')">
                            <i class="fas fa-download"></i> 下载
                        </button>
                        <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">关闭</button>
                    </div>
                </div>
            </div>
        `;
        
        document.body.appendChild(modal);
        const bsModal = new bootstrap.Modal(modal);
        bsModal.show();
        
        // 模态框关闭后移除DOM元素
        modal.addEventListener('hidden.bs.modal', () => {
            document.body.removeChild(modal);
        });
    }

    // 下载附件
    downloadAttachment(filename) {
        const link = document.createElement('a');
        link.href = `/uploads/${filename}`;
        link.download = filename;
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
    }
}

// 全局变量存储日历实例
let diaryCalendar;

// 页面加载完成后初始化日历
document.addEventListener('DOMContentLoaded', function() {
    diaryCalendar = new DiaryCalendar();
});