// ===== 登录 =====
async function login(username, password) {
    try {
        const result = await post('/auth/login', {
            username:username,
            password:password
        });

        if (result.code === 200) {
            setToken(result.data.access_token);
            localStorage.setItem('user', JSON.stringify(result.data.user));
            return { success: true };
        } else {
            return { success: false, message: result.msg };
        }
    } catch (error) {
        return { success: false, message: '网络错误，请检查后端服务是否启动' };
    }
}

// ===== 注册 =====
async function register(userData) {
    try {
        const result = await post('/auth/register', userData);
        if (result.code === 200) {
            return { success: true, data: result.data };
        } else {
            return { success: false, message: result.msg };
        }
    } catch (error) {
        return { success: false, message: '网络错误，请检查后端服务是否启动' };
    }
}

// ===== 退出 =====
function logout() {
    clearToken();
    localStorage.removeItem('user');
    window.location.href = '/login.html';
}

// ===== 获取当前用户 =====
function getCurrentUser() {
    const userStr = localStorage.getItem('user');
    if (userStr) {
        try {
            return JSON.parse(userStr);
        } catch {
            return null;
        }
    }
    return null;
}

// ===== 检查登录状态 =====
function checkAuth() {
    const token = getToken();
    if (!token) {
        if (!window.location.pathname.includes('login') &&
            !window.location.pathname.includes('register')) {
            window.location.href = '/login.html';
        }
        return false;
    }
    return true;
}

// ===== 检查角色权限 =====
function hasRole(role) {
    const user = getCurrentUser();
    if (!user) return false;
    if (Array.isArray(role)) {
        return role.includes(user.role);
    }
    return user.role === role;
}