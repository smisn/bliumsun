// ===== 获取我的工单（维修人员） =====
async function getMyTickets(page = 1, pageSize = 10) {
    return await get(`/repairs/my-tickets?page=${page}&page_size=${pageSize}`);
}

// ===== 获取所有工单（管理员） =====
async function getAllTickets(page = 1, pageSize = 10, status = '', deviceId = '') {
    let url = `/repairs?page=${page}&page_size=${pageSize}`;
    if (status) url += `&status=${status}`;
    if (deviceId) url += `&device_id=${deviceId}`;
    return await get(url);
}

// ===== 创建工单（管理员） =====
async function createTicket(ticketData) {
    return await post('/repairs', ticketData);
}

// ===== 分配维修人员（管理员） =====
async function assignRepairer(ticketId, repairerId) {
    return await put(`/repairs/${ticketId}/assign`, {
        repairer_id: repairerId
    });
}

// ===== 更新维修状态（维修人员） =====
async function updateRepairStatus(ticketId, statusData) {
    return await put(`/repairs/${ticketId}/status`, statusData);
}

// ===== 确认维修完成（管理员） =====
async function confirmRepair(ticketId) {
    return await put(`/repairs/${ticketId}/confirm`);
}