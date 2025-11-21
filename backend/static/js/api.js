
const API_BASE = '/api';

function clearAuthData() {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    localStorage.removeItem('currentUser');
    localStorage.removeItem('currentDepartment');
    console.log('Authentication data cleared.');
}

async function refreshToken() {
    const refreshToken = localStorage.getItem('refresh_token');
    if (!refreshToken) {
        console.log('No refresh token available. User must log in.');
        return null;
    }

    try {
        const response = await fetch(`${API_BASE}/auth/refresh/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ refresh: refreshToken })
        });

        if (response.ok) {
            const data = await response.json();
            if (data.access) {
                localStorage.setItem('access_token', data.access);
                console.log('Token refreshed successfully.');
                return data.access;
            }
        }
        // If refresh failed (e.g., refresh token is expired/invalid)
        throw new Error('Token refresh failed.');
    } catch (error) {
        console.error('Token refresh error:', error);
        return null;
    }
}

async function apiRequest(endpoint, options = {}) {
    const url = `${API_BASE}${endpoint}`;
    
    // Attempt 1: Standard request configuration
    const config = {
        headers: {
            'Content-Type': 'application/json',
            ...options.headers,
        },
        credentials: 'include', // Important for session/cookies
        ...options,
    };

    const setAuthHeader = (token) => {
        if (token) {
            config.headers['Authorization'] = `Bearer ${token}`;
        } else {
            delete config.headers['Authorization'];
        }
    };
    
    setAuthHeader(localStorage.getItem('access_token'));

    try {
        let response = await fetch(url, config);

        // --- Handle 401 Unauthorized ---
        if (response.status === 401) {
            console.log('Initial request unauthorized. Attempting token refresh...');
            const newToken = await refreshToken();
            
            if (newToken) {
                // Attempt 2: Retry the request with the new token
                setAuthHeader(newToken);
                response = await fetch(url, config);
            } else {
                // If refresh fails, clear everything and redirect to login
                clearAuthData();
                window.location.href = '/login/';
                throw new Error('Authentication required: Failed to refresh token.');
            }
        }
        
        // --- Handle Non-OK Responses ---
        if (!response.ok) {
            // Try to parse error message from JSON, fallback to status text
            try {
                const errorData = await response.json();
                const errorMessage = errorData.detail || errorData.message || JSON.stringify(errorData);
                throw new Error(`API error (${response.status}): ${errorMessage}`);
            } catch (e) {
                // Failed to parse JSON, use status text
                const text = await response.text();
                throw new Error(`API error (${response.status}): ${text.substring(0, 100)}...`);
            }
        }

        // --- Parse Successful Response ---
        const contentType = response.headers.get('content-type');
        if (contentType && contentType.includes('application/json')) {
            return await response.json();
        } else {
            // Return raw text/data for non-JSON endpoints if successful
            return { success: true, data: await response.text() };
        }
        
    } catch (error) {
        console.error('API request failed:', error);
        throw error;
    }
}

async function loginUser(username, password, department) {
    try {
        const response = await apiRequest('/auth/login/', {
            method: 'POST',
            body: JSON.stringify({ username, password, department })
        });
        
        // Assuming successful login returns tokens and user data
        if (response.success && response.tokens) {
            localStorage.setItem('access_token', response.tokens.access);
            localStorage.setItem('refresh_token', response.tokens.refresh);
            localStorage.setItem('currentUser', JSON.stringify(response.data));
            
            // Store department info (Crucial for multi-tenant system like NIJI-DMS)
            localStorage.setItem('currentDepartment', JSON.stringify({
                id: department,
                name: response.data.department_name || department 
            }));
        }
        
        return response;
    } catch (error) {
        console.error('Login API error:', error);
        // Return a structured error object for UI display
        return { 
            success: false, 
            error: { message: error.message || 'Login failed. Please check your credentials.' } 
        };
    }
}

async function logoutUser() {
    try {
        // Attempt to call backend logout (to blacklist tokens/clear server sessions)
        const response = await apiRequest('/auth/logout/', { method: 'POST' });
        clearAuthData();
        return response;
    } catch (error) {
        console.error('Logout API error:', error);
        // Always clear local storage even if the API call fails
        clearAuthData();
        return { success: true, message: 'Local session cleared despite API error.' };
    }
}

async function getCurrentUser() {
    return await apiRequest('/auth/me/');
}

async function getDashboardStats() {
    return await apiRequest('/data/dashboard/stats/');
}

async function getDepartmentAnalytics(departmentId = null) {
    const endpoint = departmentId 
        ? `/data/analytics/department/${departmentId}/`
        : '/data/analytics/department/';
    return await apiRequest(endpoint);
}

async function getRecentEntries() {
    return await apiRequest('/data/data-entries/recent/');
}

async function getDataEntries(params = {}) {
    const queryString = new URLSearchParams(params).toString();
    return await apiRequest(`/data/data-entries/?${queryString}`);
}

async function bulkCreateEntries(entries) {
    return await apiRequest('/data/data-entries/bulk/', {
        method: 'POST',
        body: JSON.stringify({ entries })
    });
}

async function createDataEntry(entryData) {
    return await apiRequest('/data/data-entries/', {
        method: 'POST',
        body: JSON.stringify(entryData)
    });
}

async function updateDataEntry(entryId, entryData) {
    return await apiRequest(`/data/data-entries/${entryId}/`, {
        method: 'PUT',
        body: JSON.stringify(entryData)
    });
}

async function deleteDataEntry(entryId) {
    return await apiRequest(`/data/data-entries/${entryId}/`, {
        method: 'DELETE'
    });
}

async function submitForApproval(entryId) {
    return await apiRequest(`/data/data-entries/${entryId}/submit/`, {
        method: 'POST'
    });
}

// Form APIs
async function getForms() {
    return await apiRequest('/data/forms/');
}

async function getFormBuilderFields() {
    return await apiRequest('/data/forms/builder-fields/');
}

async function createFormDefinition(formData) {
    return await apiRequest('/data/forms/create/', {
        method: 'POST',
        body: JSON.stringify(formData)
    });
}

// Report APIs
async function generateReport(reportConfig) {
    return await apiRequest('/data/reports/generate/', {
        method: 'POST',
        body: JSON.stringify(reportConfig)
    });
}

// Utility function to check if user is authenticated
function isAuthenticated() {
    return !!localStorage.getItem('access_token') && !!localStorage.getItem('currentUser');
}

// Utility function to get current user info
function getCurrentUserInfo() {
    const userData = localStorage.getItem('currentUser');
    return userData ? JSON.parse(userData) : null;
}

// Utility function to get current department info
function getCurrentDepartmentInfo() {
    const deptData = localStorage.getItem('currentDepartment');
    return deptData ? JSON.parse(deptData) : null;
}

// Utility function to clear all auth data
function clearAuthData() {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    localStorage.removeItem('currentUser');
    localStorage.removeItem('currentDepartment');
}

// Token refresh function (if needed later)
async function refreshToken() {
    const refreshToken = localStorage.getItem('refresh_token');
    if (!refreshToken) {
        clearAuthData();
        window.location.href = '/login/';
        return;
    }

    try {
        const response = await apiRequest('/auth/refresh/', {
            method: 'POST',
            body: JSON.stringify({ refresh: refreshToken })
        });

        if (response.success && response.access) {
            localStorage.setItem('access_token', response.access);
            return response.access;
        } else {
            throw new Error('Token refresh failed');
        }
    } catch (error) {
        console.error('Token refresh error:', error);
        clearAuthData();
        window.location.href = '/login/';
    }
}

// Enhanced API functions for dashboard
async function getDashboardStats() {
    try {
        const response = await fetch('/api/dashboard/stats/', {
            method: 'GET',
            headers: getAuthHeaders()
        });
        
        if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
        return await response.json();
    } catch (error) {
        console.error('Error fetching dashboard stats:', error);
        throw error;
    }
}

async function getChartData() {
    try {
        const response = await fetch('/api/analytics/chart-data/', {
            method: 'GET',
            headers: getAuthHeaders()
        });
        
        if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
        return await response.json();
    } catch (error) {
        console.error('Error fetching chart data:', error);
        throw error;
    }
}

async function getKPIData() {
    try {
        const response = await fetch('/api/analytics/kpis/', {
            method: 'GET',
            headers: getAuthHeaders()
        });
        
        if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
        return await response.json();
    } catch (error) {
        console.error('Error fetching KPI data:', error);
        throw error;
    }
}

async function getNotifications() {
    try {
        const response = await fetch('/api/notifications/', {
            method: 'GET',
            headers: getAuthHeaders()
        });
        
        if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
        return await response.json();
    } catch (error) {
        console.error('Error fetching notifications:', error);
        throw error;
    }
}

async function generateReport(params) {
    try {
        const response = await fetch('/api/reports/generate/', {
            method: 'POST',
            headers: getAuthHeaders(),
            body: JSON.stringify(params)
        });
        
        if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
        return await response.json();
    } catch (error) {
        console.error('Error generating report:', error);
        throw error;
    }
}

async function getEntryDetails(entryId) {
    try {
        const response = await fetch(`/api/data-entries/${entryId}/`, {
            method: 'GET',
            headers: getAuthHeaders()
        });
        
        if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
        return await response.json();
    } catch (error) {
        console.error('Error fetching entry details:', error);
        throw error;
    }
}

// Utility function for auth headers
function getAuthHeaders() {
    return {
        'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
        'Content-Type': 'application/json',
        'X-Department': currentDepartment?.slug || 'engineering'
    };
}