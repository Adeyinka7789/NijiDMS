// Global state
let currentDepartment = null;
let currentUser = null;

// Department data (fallback)
const departmentsData = [
    { name: 'Engineering', slug: 'engineering', icon: 'fa-cogs', description: 'Farm Equipment Manufacturing', color: 'engineering' },
    { name: 'Food Processing', slug: 'food-processing', icon: 'fa-utensils', description: 'Food Production & Processing', color: 'food' },
    { name: 'Feedmill', slug: 'feedmill', icon: 'fa-seedling', description: 'Animal Feed Production', color: 'feedmill' },
    { name: 'Hotel', slug: 'hotel', icon: 'fa-hotel', description: 'Hospitality Services', color: 'hotel' },
    { name: 'Laser Design', slug: 'laser-design', icon: 'fa-laser', description: 'Laser Cutting & Design', color: 'laser' },
];

// Load department cards
async function loadDepartmentCards() {
    try {
        const response = await getDepartments();
        
        if (response.success) {
            renderDepartmentCards(response.data);
        } else {
            throw new Error('Failed to load departments');
        }
    } catch (error) {
        console.error('Failed to load departments from API:', error);
        // Fallback to static data
        renderDepartmentCards(departmentsData);
    }
}

// Render department cards
function renderDepartmentCards(departments) {
    const container = document.getElementById('departmentCards');
    if (!container) return;

    container.innerHTML = departments.map(dept => `
        <div class="col-md-4 col-lg-3">
            <div class="department-card ${dept.color}" onclick="selectDepartment('${dept.slug}')">
                <i class="fas ${dept.icon}"></i>
                <h4>${dept.name}</h4>
                <p class="text-muted mb-0">${dept.description}</p>
            </div>
        </div>
    `).join('');
}

// Select department and redirect to login
function selectDepartment(slug) {
    // Find department
    const department = departmentsData.find(d => d.slug === slug) || 
                      departmentsData.find(d => d.name.toLowerCase().includes(slug));
    
    if (department) {
        // Redirect to login page with department parameter
        window.location.href = `login.html?dept=${department.slug}`;
    }
}

// Navigation utilities
function redirectToDashboard() {
    window.location.href = 'dashboard.html';
}

function redirectToHomepage() {
    window.location.href = 'index.html';
}

function redirectToLogin(departmentSlug) {
    window.location.href = `login.html?dept=${departmentSlug}`;
}

// Date formatting
function formatDate(date = new Date()) {
    return date.toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
    });
}

// Local storage utilities
function saveToStorage(key, value) {
    localStorage.setItem(key, JSON.stringify(value));
}

function getFromStorage(key) {
    const item = localStorage.getItem(key);
    return item ? JSON.parse(item) : null;
}

function clearStorage() {
    localStorage.removeItem('currentUser');
    localStorage.removeItem('currentDepartment');
}

// Check if user is authenticated
function isAuthenticated() {
    return getFromStorage('currentUser') !== null;
}

// Get current user info
function getCurrentUserInfo() {
    return getFromStorage('currentUser');
}

// Get current department info
function getCurrentDepartmentInfo() {
    return getFromStorage('currentDepartment');
}