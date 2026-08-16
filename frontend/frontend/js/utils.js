// ===== 日期格式化 =====
function formatDate(dateStr) {
    if (!dateStr) return '-';
    const date = new Date(dateStr);
    if (isNaN(date.getTime())) return dateStr;
    return date.toLocaleString('zh-CN', {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit'
    });
}

// ===== 获取默认归还日期（7天后） =====
function getDefaultReturnDate() {
    const date = new Date();
    date.setDate(date.getDate() + 7);
    return date.toISOString().slice(0, 16);
}

// ===== 状态标签映射 =====
function getStatusLabel(status) {
    const map = {
        'available': '可借用',
        'pending_borrow': '待审核',
        'borrowed': '已借出',
        'pending_return': '待确认归还',
        'damaged': '已损坏',
        'repair_pending': '待维修',
        'repairing': '维修中',
        'repaired': '已维修',
        'scrapped': '已报废',
        'offline': '已下架',
        'pending': '待审核',
        'approved': '已批准',
        'rejected': '已驳回',
        'returned': '已归还',
        'unrepairable': '无法维修'
    };
    return map[status] || status;
}

// ===== HTML 转义 =====
function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// ===== 渲染分页 =====
function renderPagination(data, containerId, onPageChange) {
    const container = document.getElementById(containerId);
    if (!container) return;

    if (!data || data.pages <= 1) {
        container.innerHTML = '';
        return;
    }

    let html = '';
    const current = data.page;
    const total = data.pages;

    html += `<button onclick="goToPage(${current - 1})" ${current <= 1 ? 'disabled' : ''}>上一页</button>`;

    for (let i = 1; i <= total; i++) {
        if (i === current) {
            html += `<button class="active">${i}</button>`;
        } else if (i <= 3 || i > total - 3 || Math.abs(i - current) <= 2) {
            html += `<button onclick="goToPage(${i})">${i}</button>`;
        } else if (i === 4 || i === total - 3) {
            html += `<button disabled>...</button>`;
        }
    }

    html += `<button onclick="goToPage(${current + 1})" ${current >= total ? 'disabled' : ''}>下一页</button>`;

    container.innerHTML = html;

    // 全局函数用于分页跳转
    window.goToPage = function(page) {
        if (page < 1 || page > total) return;
        // 更新当前页码（由调用方维护）
        if (typeof onPageChange === 'function') {
            // 需要由调用方维护 currentPage 变量
            onPageChange(page);
        }
    };
}