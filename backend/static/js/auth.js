// Initialize login page
function initializeLoginPage(departmentSlug) {
    if (!departmentSlug) {
        window.location.href = 'index.html';
        return;
    }

    // Find department from our data
    const department = departmentsData.find(d => d.slug === departmentSlug);
    if (!department) {
        window.location.href = 'index.html';
        return;
    }

    // Update login page with department info
    const loginIcon = document.getElementById('loginIcon');
    const loginDeptName = document.getElementById('loginDeptName');
    
    if (loginIcon && loginDeptName) {
        loginIcon.className = `fas ${department.icon}`;
        loginDeptName.textContent = `${department.name} Login`;
    }

    // Set current department
    currentDepartment = department;
    saveToStorage('currentDepartment', currentDepartment);

    // Add login form handler
    const loginForm = document.getElementById('loginForm');
    if (loginForm) {
        loginForm.addEventListener('submit', handleLogin);
    }
}

// Handle login form submission
async function handleLogin(event) {
    event.preventDefault();
    
    const username = document.getElementById('username').value;
    const password = document.getElementById('password').value;
    const alertDiv = document.getElementById('loginAlert');
    const submitButton = event.target.querySelector('button[type="submit"]');
    
    // Show loading state
    const originalText = submitButton.innerHTML;
    submitButton.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Logging in...';
    submitButton.disabled = true;
    
    try {
        const response = await loginUser(username, password, currentDepartment.slug);
        
        if (response.success) {
            // Save user data
            currentUser = response.data;
            saveToStorage('currentUser', currentUser);
            
            // Clear form and hide alert
            document.getElementById('loginForm').reset();
            if (alertDiv) alertDiv.classList.add('d-none');
            
            // Redirect to dashboard
            redirectToDashboard();
        } else {
            // Show error
            if (alertDiv) {
                alertDiv.textContent = response.error?.message || 'Login failed';
                alertDiv.classList.remove('d-none');
            }
        }
    } catch (error) {
        console.error('Login error:', error);
        if (alertDiv) {
            alertDiv.textContent = 'Network error. Please try again.';
            alertDiv.classList.remove('d-none');
        }
    } finally {
        // Restore button state
        submitButton.innerHTML = originalText;
        submitButton.disabled = false;
    }
}

// Logout function
async function logout() {
    if (confirm('Are you sure you want to logout?')) {
        try {
            await logoutUser();
        } catch (error) {
            console.error('Logout error:', error);
        } finally {
            // Clear local storage and redirect
            clearStorage();
            currentUser = null;
            currentDepartment = null;
            redirectToHomepage();
        }
    }
}

// Check authentication on page load
function checkAuthentication() {
    const savedUser = getFromStorage('currentUser');
    const savedDept = getFromStorage('currentDepartment');
    
    if (savedUser && savedDept) {
        currentUser = savedUser;
        currentDepartment = savedDept;
        return true;
    }
    
    return false;
}

// Require authentication for protected pages
function requireAuth() {
    if (!checkAuthentication()) {
        redirectToHomepage();
        return false;
    }
    return true;
}