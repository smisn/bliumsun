// ===== API 基础配置 =====
const API_BASE = 'http://localhost:8000/api/v1';

// ===== Token 管理 =====
function getToken() {
    return localStorage.getItem('access_token');
}

function setToken(token) {
    localStorage.setItem('access_token', token);
}

function clearToken() {
    localStorage.removeItem('access_token');
}

// ===== 通用请求 =====
async function request(endpoint, options = {}) {
    const url = `${API_BASE}${endpoint}`;
    const headers = {
        'Content-Type': 'application/json',
        ...options.headers
    };

    const token = getToken();
    if (token) {
        headers['Authorization'] = `Bearer ${token}`;
    }

    const config = {
        ...options,
        headers,
        credentials: 'include'
    };

    try {
        const response = await fetch(url, config);
        const data = await response.json();

        if (response.status === 401) {
            clearToken();
            localStorage.removeItem('user');
            if (!window.location.pathname.includes('login')) {
                window.location.href = '/login.html';
            }
            throw new Error('请重新登录');
        }

        return data;
    } catch (error) {
        if (error.message === 'Failed to fetch') {
            console.error('网络连接失败，请确保后端服务正在运行');
        }
        throw error;
    }
}

// ===== 请求方法 =====
function get(endpoint) {
    return request(endpoint, { method: 'GET' });
}

function post(endpoint, body) {
    return request(endpoint, {
        method: 'POST',
        body: JSON.stringify(body)
    });
}

function put(endpoint, body) {
    return request(endpoint, {
        method: 'PUT',
        body: JSON.stringify(body)
    });
}

function del(endpoint) {
    return request(endpoint, { method: 'DELETE' });
}

// ===== 文件上传 =====
async function uploadFile(endpoint, file, fieldName = 'file') {
    const formData = new FormData();
    formData.append(fieldName, file);

    const token = getToken();
    const response = await fetch(`${API_BASE}${endpoint}`, {
        method: 'POST',
        headers: {
            'Authorization': token ? `Bearer ${token}` : ''
        },
        body: formData
    });

    return response.json();
}