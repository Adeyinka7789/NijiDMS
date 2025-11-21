// Dashboard global variables
let productionChart = null;
let currentUser = null;
let currentDepartment = null;
let realTimeData = null;

// Initialize dashboard when page loads
document.addEventListener('DOMContentLoaded', function() {
    initializeDashboard();
    setupRealTimeUpdates();
});

// Enhanced main dashboard initialization
async function initializeDashboard() {
    try {
        showLoadingState(true);
        
        // Check authentication
        if (!checkAuthentication()) {
            window.location.href = '/';
            return;
        }

        // Load user and department info
        currentUser = getCurrentUserInfo();
        currentDepartment = getCurrentDepartmentInfo();
        
        if (!currentUser || !currentDepartment) {
            throw new Error('User or department information missing');
        }

        // Apply department-specific theming
        applyDepartmentTheme(currentDepartment.slug);
        
        // Update UI with user and department info
        updateDashboardHeader();
        
        // Set current date
        updateCurrentDate();
        
        // Load all dashboard data
        await loadDashboardData();
        
        // Setup auto-refresh every 5 minutes
        setupAutoRefresh(300000);
        
    } catch (error) {
        console.error('Dashboard initialization error:', error);
        showErrorState(error);
    } finally {
        showLoadingState(false);
    }
}

// Apply department-specific CSS theme
function applyDepartmentTheme(departmentSlug) {
    // Remove existing theme
    document.querySelectorAll('link[data-theme]').forEach(link => link.remove());
    
    // Add department-specific theme
    const themeLink = document.createElement('link');
    themeLink.rel = 'stylesheet';
    themeLink.href = `/static/css/themes/${departmentSlug}.css`;
    themeLink.dataset.theme = 'true';
    document.head.appendChild(themeLink);
    
    // Update favicon based on department
    updateFavicon(departmentSlug);
}

function updateFavicon(departmentSlug) {
    const icons = {
        'engineering': 'fa-gears',
        'food_processing': 'fa-utensils',
        'feedmill': 'fa-wheat-alt',
        'hotel': 'fa-hotel',
        'laser_design': 'fa-cut'
    };
    
    const defaultIcon = 'fa-chart-line';
    const iconClass = icons[departmentSlug] || defaultIcon;
    
    // Update page title icon
    document.title = `${currentDepartment.name} - NIJI DMS`;
}

// Enhanced load dashboard data with real features
async function loadDashboardData() {
    try {
        console.log(`Loading dashboard data for ${currentDepartment.name}...`);
        
        // Load multiple data sources in parallel
        const [statsResponse, recentResponse, chartResponse, kpiResponse] = await Promise.all([
            getDashboardStats().catch(handleApiError('stats')),
            getRecentEntries().catch(handleApiError('recent entries')),
            getChartData().catch(handleApiError('chart data')),
            getKPIData().catch(handleApiError('KPI data'))
        ]);
        
        // Process and render all data
        renderStatsCards(statsResponse.success ? statsResponse.data : null);
        renderRecentEntries(recentResponse.success ? recentResponse.data : []);
        renderChart(chartResponse.success ? chartResponse.data : null);
        renderKPIs(kpiResponse.success ? kpiResponse.data : null);
        loadQuickActions();
        loadNotifications();
        updateOfflineStatus();
        
    } catch (error) {
        console.error('Error loading dashboard data:', error);
        loadEmptyDashboard();
    }
}

// Enhanced stats cards with click functionality
function renderStatsCards(data) {
    const container = document.getElementById('statsCards');
    if (!container) return;

    const overview = data?.overview || {};
    const statusDistribution = data?.status_distribution || {};
    
    const stats = {
        totalEntries: overview.total_entries || 0,
        approvedEntries: statusDistribution.APPROVED || 0,
        pendingEntries: statusDistribution.SUBMITTED || 0,
        draftEntries: statusDistribution.DRAFT || 0,
        entriesToday: overview.entries_today || 0,
        efficiency: overview.efficiency || 0
    };

    container.innerHTML = `
        <div class="col-md-3">
            <div class="stat-card primary clickable" onclick="showDataByStatus('all')">
                <div class="d-flex justify-content-between align-items-center">
                    <div>
                        <p class="text-muted mb-1">Total Entries</p>
                        <h3 class="mb-0">${stats.totalEntries.toLocaleString()}</h3>
                        <small class="${stats.entriesToday > 0 ? 'text-success' : 'text-muted'}">
                            <i class="fas ${stats.entriesToday > 0 ? 'fa-arrow-up' : 'fa-minus'} me-1"></i>
                            ${stats.entriesToday} today
                        </small>
                    </div>
                    <div class="icon">
                        <i class="fas fa-database"></i>
                    </div>
                </div>
            </div>
        </div>
        <div class="col-md-3">
            <div class="stat-card success clickable" onclick="showDataByStatus('approved')">
                <div class="d-flex justify-content-between align-items-center">
                    <div>
                        <p class="text-muted mb-1">Approved</p>
                        <h3 class="mb-0">${stats.approvedEntries.toLocaleString()}</h3>
                        <small class="${stats.approvedEntries > 0 ? 'text-success' : 'text-muted'}">
                            <i class="fas ${stats.approvedEntries > 0 ? 'fa-check' : 'fa-minus'} me-1"></i>
                            ${stats.totalEntries > 0 ? Math.round((stats.approvedEntries / stats.totalEntries) * 100) : 0}% approved
                        </small>
                    </div>
                    <div class="icon">
                        <i class="fas fa-check-circle"></i>
                    </div>
                </div>
            </div>
        </div>
        <div class="col-md-3">
            <div class="stat-card warning clickable" onclick="showDataByStatus('pending')">
                <div class="d-flex justify-content-between align-items-center">
                    <div>
                        <p class="text-muted mb-1">Pending Review</p>
                        <h3 class="mb-0">${stats.pendingEntries.toLocaleString()}</h3>
                        <small class="${stats.pendingEntries > 0 ? 'text-warning' : 'text-muted'}">
                            <i class="fas ${stats.pendingEntries > 0 ? 'fa-clock' : 'fa-minus'} me-1"></i>
                            ${stats.pendingEntries > 0 ? 'Needs attention' : 'No pending entries'}
                        </small>
                    </div>
                    <div class="icon">
                        <i class="fas fa-hourglass-half"></i>
                    </div>
                </div>
            </div>
        </div>
        <div class="col-md-3">
            <div class="stat-card info clickable" onclick="showDataByStatus('drafts')">
                <div class="d-flex justify-content-between align-items-center">
                    <div>
                        <p class="text-muted mb-1">Drafts</p>
                        <h3 class="mb-0">${stats.draftEntries.toLocaleString()}</h3>
                        <small class="${stats.draftEntries > 0 ? 'text-info' : 'text-muted'}">
                            <i class="fas ${stats.draftEntries > 0 ? 'fa-edit' : 'fa-minus'} me-1"></i>
                            ${stats.draftEntries > 0 ? 'In progress' : 'No drafts'}
                        </small>
                    </div>
                    <div class="icon">
                        <i class="fas fa-edit"></i>
                    </div>
                </div>
            </div>
        </div>
    `;
}

// Enhanced quick actions with department-specific functionality
function loadQuickActions() {
    const container = document.getElementById('quickActions');
    if (!container) return;

    const departmentSlug = currentDepartment ? currentDepartment.slug : 'engineering';
    const actions = getDepartmentQuickActions(departmentSlug);
    
    container.innerHTML = actions.map(action => `
        <div class="quick-action-btn" onclick="${action.onclick}">
            <i class="fas ${action.icon}"></i>
            <div class="fw-bold">${action.title}</div>
            <small class="text-muted">${action.description}</small>
        </div>
    `).join('');
}

// Enhanced department-specific quick actions
function getDepartmentQuickActions(departmentSlug) {
    const baseActions = [
        {
            title: 'New Entry',
            description: 'Add new data entry',
            icon: 'fa-plus-circle',
            onclick: "openDataEntryForm()"
        },
        {
            title: 'View Data',
            description: 'Browse all entries',
            icon: 'fa-table',
            onclick: "showDataView()"
        },
        {
            title: 'Generate Report',
            description: 'Create PDF/Excel report',
            icon: 'fa-file-pdf',
            onclick: "generateQuickReport()"
        },
        {
            title: 'Analytics',
            description: 'View charts & insights',
            icon: 'fa-chart-line',
            onclick: "showAdvancedAnalytics()"
        }
    ];

    // Add department-specific actions
    const departmentActions = {
        'engineering': [
            {
                title: 'Production Entry',
                description: 'Record production data',
                icon: 'fa-industry',
                onclick: "openProductionEntry()"
            }
        ],
        'food_processing': [
            {
                title: 'Quality Check',
                description: 'Record quality metrics',
                icon: 'fa-vial',
                onclick: "openQualityCheck()"
            }
        ],
        'hotel': [
            {
                title: 'New Booking',
                description: 'Create room booking',
                icon: 'fa-bed',
                onclick: "openBookingForm()"
            }
        ]
    };

    return [...baseActions, ...(departmentActions[departmentSlug] || [])];
}

// Enhanced chart with real data
function renderChart(data) {
    const ctx = document.getElementById('productionChart');
    if (!ctx) return;
    
    // Destroy existing chart
    if (productionChart) {
        productionChart.destroy();
    }
    
    // Use real data or defaults
    const chartData = data?.chart_data || Array(7).fill(0);
    const labels = data?.labels || ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
    
    productionChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: 'Daily Entries',
                data: chartData,
                borderColor: 'rgb(37, 99, 235)',
                backgroundColor: 'rgba(37, 99, 235, 0.1)',
                tension: 0.4,
                fill: true,
                borderWidth: 2
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: true,
                    position: 'top'
                },
                tooltip: {
                    mode: 'index',
                    intersect: false,
                    callbacks: {
                        label: function(context) {
                            return `Entries: ${context.parsed.y}`;
                        }
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    grid: {
                        color: 'rgba(0, 0, 0, 0.1)'
                    },
                    title: {
                        display: true,
                        text: 'Number of Entries'
                    }
                },
                x: {
                    grid: {
                        display: false
                    }
                }
            },
            interaction: {
                intersect: false,
                mode: 'nearest'
            },
            onClick: (e, elements) => {
                if (elements.length > 0) {
                    const index = elements[0].index;
                    const date = labels[index];
                    showDateEntries(date);
                }
            }
        }
    });
}

// Enhanced notifications with real data
async function loadNotifications() {
    try {
        const response = await getNotifications();
        const notifications = response.success ? response.data : [];
        
        updateNotificationUI(notifications);
    } catch (error) {
        console.error('Error loading notifications:', error);
        updateNotificationUI([]);
    }
}

function updateNotificationUI(notifications) {
    const notificationCount = document.getElementById('notificationCount');
    const notificationList = document.getElementById('notificationList');
    
    if (!notificationCount || !notificationList) return;

    const unreadCount = notifications.filter(n => !n.is_read).length;
    notificationCount.textContent = unreadCount > 99 ? '99+' : unreadCount.toString();
    notificationCount.style.display = unreadCount > 0 ? 'inline' : 'none';

    // Update notification dropdown
    if (notifications.length === 0) {
        notificationList.innerHTML = '<li><a class="dropdown-item text-muted" href="#">No notifications</a></li>';
    } else {
        notificationList.innerHTML = notifications.slice(0, 5).map(notification => `
            <li>
                <a class="dropdown-item ${notification.is_read ? '' : 'fw-bold'}" 
                   href="#" onclick="handleNotificationClick('${notification.id}')">
                    <div class="d-flex align-items-center">
                        <i class="fas fa-${getNotificationIcon(notification.type)} me-2 text-${getNotificationColor(notification.type)}"></i>
                        <div>
                            <div class="small">${notification.title}</div>
                            <div class="text-muted" style="font-size: 0.8rem;">${formatTimeAgo(notification.created_at)}</div>
                        </div>
                    </div>
                </a>
            </li>
        `).join('') + `
            <li><hr class="dropdown-divider"></li>
            <li><a class="dropdown-item text-center small" href="#" onclick="showAllNotifications()">View All Notifications</a></li>
        `;
    }
}

// Real-time functionality
function setupRealTimeUpdates() {
    // Setup WebSocket connection for real-time updates
    setupWebSocketConnection();
    
    // Setup service worker for offline functionality
    if ('serviceWorker' in navigator) {
        navigator.serviceWorker.register('/service-worker.js')
            .then(registration => console.log('SW registered'))
            .catch(error => console.log('SW registration failed'));
    }
}

function setupWebSocketConnection() {
    // This would connect to your WebSocket endpoint
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${protocol}//${window.location.host}/ws/dashboard/`;
    
    try {
        const socket = new WebSocket(wsUrl);
        
        socket.onopen = function() {
            console.log('WebSocket connected');
            updateConnectionStatus(true);
        };
        
        socket.onmessage = function(event) {
            const data = JSON.parse(event.data);
            handleRealTimeUpdate(data);
        };
        
        socket.onclose = function() {
            console.log('WebSocket disconnected');
            updateConnectionStatus(false);
            // Attempt reconnect after 5 seconds
            setTimeout(setupWebSocketConnection, 5000);
        };
        
    } catch (error) {
        console.log('WebSocket not available, using polling');
        setupPollingUpdates();
    }
}

function handleRealTimeUpdate(data) {
    switch (data.type) {
        case 'new_entry':
            showToast('New data entry added', 'success');
            refreshDashboard();
            break;
        case 'entry_approved':
            showToast(`Entry ${data.entry_id} approved`, 'info');
            refreshDashboard();
            break;
        case 'notification':
            loadNotifications();
            showToast(data.message, 'warning');
            break;
    }
}

// NEW FEATURE FUNCTIONS

// Show data filtered by status
function showDataByStatus(status) {
    const statusMap = {
        'all': '',
        'approved': 'APPROVED',
        'pending': 'SUBMITTED',
        'drafts': 'DRAFT'
    };
    
    showSectionAlert(`Showing ${status} entries...`);
    // This would navigate to data view with filters applied
    setTimeout(() => {
        showDashboardContent('data-view');
        // In a real implementation, you'd pass the filter state
    }, 1000);
}

// Open data entry form
function openDataEntryForm() {
    showSectionAlert('Opening data entry form...');
    // Implementation would show a modal or navigate to data entry page
    showDynamicModal('Data Entry', `
        <form id="dataEntryForm">
            <div class="mb-3">
                <label class="form-label">Entry Type</label>
                <select class="form-select" id="entryType">
                    <option value="production">Production Record</option>
                    <option value="quality">Quality Check</option>
                    <option value="maintenance">Maintenance</option>
                </select>
            </div>
            <div class="mb-3">
                <label class="form-label">Date</label>
                <input type="date" class="form-control" id="entryDate" value="${new Date().toISOString().split('T')[0]}">
            </div>
            <div id="dynamicFields">
                <!-- Department-specific fields would be loaded here -->
            </div>
            <div class="d-flex gap-2">
                <button type="button" class="btn btn-secondary" onclick="closeModal()">Cancel</button>
                <button type="button" class="btn btn-primary" onclick="saveDataEntry()">Save Entry</button>
            </div>
        </form>
    `);
}

// Generate quick report
async function generateQuickReport() {
    showSectionAlert('Generating quick report...');
    
    try {
        const response = await generateReport({
            type: 'quick',
            format: 'pdf',
            date_range: 'last_7_days'
        });
        
        if (response.success) {
            showToast('Report generated successfully!', 'success');
            // Download the report
            window.open(response.data.download_url, '_blank');
        }
    } catch (error) {
        showToast('Error generating report', 'error');
    }
}

// View entry with enhanced modal
function viewEntry(entryId) {
    showDynamicModal('Entry Details', `
        <div id="entryDetailsContent">
            <div class="text-center">
                <div class="spinner-border" role="status">
                    <span class="visually-hidden">Loading...</span>
                </div>
                <p>Loading entry details...</p>
            </div>
        </div>
    `);
    
    // Load entry details
    loadEntryDetails(entryId);
}

async function loadEntryDetails(entryId) {
    try {
        const response = await getEntryDetails(entryId);
        if (response.success) {
            const entry = response.data;
            document.getElementById('entryDetailsContent').innerHTML = `
                <div class="row">
                    <div class="col-md-6">
                        <h6>Basic Information</h6>
                        <p><strong>Reference:</strong> ${entry.reference_number}</p>
                        <p><strong>Type:</strong> ${entry.entry_type}</p>
                        <p><strong>Date:</strong> ${new Date(entry.entry_date).toLocaleDateString()}</p>
                        <p><strong>Status:</strong> <span class="badge bg-${getStatusColor(entry.status)}">${entry.status}</span></p>
                    </div>
                    <div class="col-md-6">
                        <h6>Details</h6>
                        <pre class="bg-light p-2 rounded">${JSON.stringify(entry.data, null, 2)}</pre>
                    </div>
                </div>
                <div class="mt-3 d-flex gap-2">
                    <button class="btn btn-outline-primary" onclick="editEntry('${entryId}')">
                        <i class="fas fa-edit me-1"></i>Edit
                    </button>
                    <button class="btn btn-outline-success" onclick="exportEntry('${entryId}')">
                        <i class="fas fa-download me-1"></i>Export
                    </button>
                    <button class="btn btn-outline-danger" onclick="deleteEntry('${entryId}')">
                        <i class="fas fa-trash me-1"></i>Delete
                    </button>
                </div>
            `;
        }
    } catch (error) {
        document.getElementById('entryDetailsContent').innerHTML = `
            <div class="alert alert-danger">
                Error loading entry details: ${error.message}
            </div>
        `;
    }
}

// Utility functions
function showLoadingState(show) {
    const loadingSpinner = document.getElementById('loadingSpinner');
    const dashboardContent = document.getElementById('dashboardContent');
    const errorMessage = document.getElementById('errorMessage');
    
    if (loadingSpinner) loadingSpinner.style.display = show ? 'block' : 'none';
    if (dashboardContent) dashboardContent.style.display = show ? 'none' : 'block';
    if (errorMessage) errorMessage.style.display = 'none';
}

function showErrorState(error) {
    const errorMessage = document.getElementById('errorMessage');
    const errorText = document.getElementById('errorText');
    const loadingSpinner = document.getElementById('loadingSpinner');
    const dashboardContent = document.getElementById('dashboardContent');
    
    if (errorMessage) {
        errorText.textContent = error.message || 'There was an error loading the dashboard data.';
        errorMessage.style.display = 'block';
    }
    if (loadingSpinner) loadingSpinner.style.display = 'none';
    if (dashboardContent) dashboardContent.style.display = 'none';
}

function showToast(message, type = 'info') {
    // Create toast notification
    const toast = document.createElement('div');
    toast.className = `toast align-items-center text-bg-${type} border-0`;
    toast.innerHTML = `
        <div class="d-flex">
            <div class="toast-body">${message}</div>
            <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
        </div>
    `;
    
    const container = document.getElementById('toastContainer') || createToastContainer();
    container.appendChild(toast);
    
    const bsToast = new bootstrap.Toast(toast);
    bsToast.show();
}

function createToastContainer() {
    const container = document.createElement('div');
    container.id = 'toastContainer';
    container.className = 'toast-container position-fixed top-0 end-0 p-3';
    container.style.zIndex = '9999';
    document.body.appendChild(container);
    return container;
}

function showDynamicModal(title, content) {
    // Remove existing modal
    const existingModal = document.getElementById('dynamicModal');
    if (existingModal) {
        existingModal.remove();
    }
    
    // Create new modal
    const modalHTML = `
        <div class="modal fade" id="dynamicModal" tabindex="-1">
            <div class="modal-dialog modal-lg">
                <div class="modal-content">
                    <div class="modal-header">
                        <h5 class="modal-title">${title}</h5>
                        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                    </div>
                    <div class="modal-body">
                        ${content}
                    </div>
                </div>
            </div>
        </div>
    `;
    
    document.body.insertAdjacentHTML('beforeend', modalHTML);
    const modal = new bootstrap.Modal(document.getElementById('dynamicModal'));
    modal.show();
}

function closeModal() {
    const modal = bootstrap.Modal.getInstance(document.getElementById('dynamicModal'));
    if (modal) {
        modal.hide();
    }
}

// Setup auto-refresh
function setupAutoRefresh(interval) {
    setInterval(async () => {
        if (document.visibilityState === 'visible') {
            await refreshDashboard();
        }
    }, interval);
}

// Enhanced logout with cleanup
async function logout() {
    if (confirm('Are you sure you want to logout?')) {
        try {
            showLoadingState(true);
            await logoutUser();
            showToast('Logged out successfully', 'success');
        } catch (error) {
            console.error('Logout error:', error);
            showToast('Logout completed', 'info');
        } finally {
            clearAuthData();
            setTimeout(() => {
                window.location.href = '/';
            }, 1000);
        }
    }
}

// Handle API errors consistently
function handleApiError(context) {
    return (error) => {
        console.error(`Error loading ${context}:`, error);
        return { success: false, data: null };
    };
}