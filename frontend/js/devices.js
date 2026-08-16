// ===== 获取设备列表 =====
async function getDevices(page = 1, pageSize = 10, keyword = '', category = '', status = '') {
    let url = `/devices?page=${page}&page_size=${pageSize}`;
    if (keyword) url += `&keyword=${encodeURIComponent(keyword)}`;
    if (category) url += `&category=${encodeURIComponent(category)}`;
    if (status) url += `&status=${encodeURIComponent(status)}`;
    return await get(url);
}

// ===== 获取热门设备 =====
async function getHotDevices(limit = 10) {
    return await get(`/devices/hot?limit=${limit}`);
}

// ===== 获取热门搜索词 =====
async function getHotKeywords(limit = 10) {
    return await get(`/devices/hot-keywords?limit=${limit}`);
}

// ===== 获取设备详情 =====
async function getDeviceDetail(deviceId) {
    return await get(`/devices/${deviceId}`);
}

// ===== 创建设备（管理员） =====
async function createDevice(deviceData) {
    return await post('/devices', deviceData);
}

// ===== 更新设备（管理员） =====
async function updateDevice(deviceId, deviceData) {
    return await put(`/devices/${deviceId}`, deviceData);
}

// ===== 下架设备（管理员） =====
async function deleteDevice(deviceId) {
    return await del(`/devices/${deviceId}`);
}

// ===== 上传设备图片 =====
async function uploadDeviceImage(file) {
    return await uploadFile('/devices/upload-image', file);
}