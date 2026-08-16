// ===== 创建设备评价 =====
async function createComment(commentData) {
    return await post('/comments', commentData);
}

// ===== 获取设备评价列表 =====
async function getDeviceComments(deviceId, page = 1, pageSize = 10) {
    return await get(`/comments/device/${deviceId}?page=${page}&page_size=${pageSize}`);
}