// ===== 申请借用 =====
async function applyBorrow(deviceId, expectedReturnDate, purpose = '') {
    return await post('/borrows/apply', {
        device_id: deviceId,
        expected_return_date: expectedReturnDate,
        purpose: purpose
    });
}

// ===== 获取我的借用记录 =====
async function getMyBorrows(page = 1, pageSize = 10) {
    return await get(`/borrows/my?page=${page}&page_size=${pageSize}`);
}

// ===== 获取所有借用记录（管理员） =====
async function getAllBorrows(page = 1, pageSize = 10, status = '', userId = '', deviceId = '') {
    let url = `/borrows?page=${page}&page_size=${pageSize}`;
    if (status) url += `&status=${status}`;
    if (userId) url += `&user_id=${userId}`;
    if (deviceId) url += `&device_id=${deviceId}`;
    return await get(url);
}

// ===== 审核借用（管理员） =====
async function approveBorrow(borrowId, approved, rejectReason = '') {
    return await put(`/borrows/${borrowId}/approve`, {
        approved: approved,
        reject_reason: rejectReason
    });
}

// ===== 归还设备 =====
async function returnDevice(borrowId, condition, damageDescription = '', damageImages = []) {
    return await put(`/borrows/${borrowId}/return`, {
        condition: condition,
        damage_description: damageDescription,
        damage_images: damageImages
    });
}

// ===== 确认归还（管理员） =====
async function confirmReturn(borrowId) {
    return await put(`/borrows/${borrowId}/confirm-return`);
}