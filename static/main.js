// ===============================================
// GLOBAL STATE & CONFIGURATION
// ===============================================
const APP_CONFIG = {
    API_BASE_URL: '/api/v1',
    SESSION_TIMEOUT: 30 * 60 * 1000, // 30 minutes
    MIN_PASSWORD_LENGTH: 8,
    DEBOUNCE_DELAY: 300
};

let currentUser = null;

// ===============================================
// UTILITY FUNCTIONS
// ===============================================

/**
 * Debounce function to limit rate of function calls
 */
function debounce(func, delay) {
    let timeoutId;
    return function (...args) {
        clearTimeout(timeoutId);
        timeoutId = setTimeout(() => func.apply(this, args), delay);
    };
}

/**
 * Show toast notification
 */
function showToast(message, type = 'info') {
    const toast = document.createElement('div');
    toast.className = `alert alert-${type} toast`;
    toast.style.cssText = `
        position: fixed;
        top: 100px;
        right: 20px;
        z-index: 10000;
        min-width: 300px;
        animation: slideInRight 0.3s ease-out;
    `;
    toast.innerHTML = `
        <span>${getIconForType(type)}</span>
        <span>${message}</span>
    `;
    
    document.body.appendChild(toast);
    
    setTimeout(() => {
        toast.style.animation = 'slideOutRight 0.3s ease-out';
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

function getIconForType(type) {
    const icons = {
        success: '✓',
        danger: '✕',
        warning: '⚠',
        info: 'ℹ'
    };
    return icons[type] || icons.info;
}

/**
 * Show loading spinner
 */
function showLoading(text = 'Loading...') {
    const loader = document.createElement('div');
    loader.id = 'global-loader';
    loader.style.cssText = `
        position: fixed;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: rgba(10, 14, 39, 0.9);
        backdrop-filter: blur(10px);
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        gap: 1rem;
        z-index: 99999;
    `;
    loader.innerHTML = `
        <div class="spinner"></div>
        <p style="color: var(--text-secondary);">${text}</p>
    `;
    document.body.appendChild(loader);
}

function hideLoading() {
    const loader = document.getElementById('global-loader');
    if (loader) {
        loader.style.opacity = '0';
        setTimeout(() => loader.remove(), 300);
    }
}

/**
 * Form validation utilities
 */
function validateEmail(email) {
    const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return re.test(email);
}

function validatePassword(password) {
    return password.length >= APP_CONFIG.MIN_PASSWORD_LENGTH;
}

function validateRequired(value) {
    return value && value.trim().length > 0;
}

function showFieldError(inputElement, message) {
    const formGroup = inputElement.closest('.form-group');
    let errorElement = formGroup.querySelector('.form-error');
    
    if (!errorElement) {
        errorElement = document.createElement('div');
        errorElement.className = 'form-error';
        formGroup.appendChild(errorElement);
    }
    
    errorElement.textContent = message;
    inputElement.classList.add('error');
    inputElement.style.borderColor = 'var(--danger-color)';
}

function clearFieldError(inputElement) {
    const formGroup = inputElement.closest('.form-group');
    const errorElement = formGroup.querySelector('.form-error');
    
    if (errorElement) {
        errorElement.remove();
    }
    
    inputElement.classList.remove('error');
    inputElement.style.borderColor = '';
}

// ===============================================
// API HELPERS
// ===============================================

async function apiRequest(endpoint, options = {}) {
    const defaultOptions = {
        headers: {
            'Content-Type': 'application/json',
        },
    };
    
    try {
        const response = await fetch(`${APP_CONFIG.API_BASE_URL}${endpoint}`, {
            ...defaultOptions,
            ...options,
            headers: {
                ...defaultOptions.headers,
                ...options.headers,
            },
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.message || 'Request failed');
        }
        
        return data;
    } catch (error) {
        console.error('API Error:', error);
        throw error;
    }
}

// ===============================================
// NAVIGATION & UI
// ===============================================

// Navbar scroll effect
window.addEventListener('scroll', () => {
    const navbar = document.querySelector('.navbar');
    if (navbar) {
        if (window.scrollY > 50) {
            navbar.classList.add('scrolled');
        } else {
            navbar.classList.remove('scrolled');
        }
    }
});

// Mobile menu toggle
function initMobileMenu() {
    const menuToggle = document.querySelector('.menu-toggle');
    const navMenu = document.querySelector('.nav-menu');
    
    if (menuToggle && navMenu) {
        menuToggle.addEventListener('click', () => {
            navMenu.classList.toggle('active');
            
            // Animate hamburger icon
            const spans = menuToggle.querySelectorAll('span');
            spans[0].style.transform = navMenu.classList.contains('active') 
                ? 'rotate(45deg) translateY(9px)' : '';
            spans[1].style.opacity = navMenu.classList.contains('active') ? '0' : '1';
            spans[2].style.transform = navMenu.classList.contains('active') 
                ? 'rotate(-45deg) translateY(-9px)' : '';
        });
        
        // Close menu when clicking outside
        document.addEventListener('click', (e) => {
            if (!e.target.closest('.nav-container')) {
                navMenu.classList.remove('active');
                const spans = menuToggle.querySelectorAll('span');
                spans.forEach(span => {
                    span.style.transform = '';
                    span.style.opacity = '1';
                });
            }
        });
    }
}

// ===============================================
// AUTHENTICATION
// ===============================================

async function handleLogin(email, password) {
    try {
        showLoading('Signing in...');
        
        const response = await apiRequest('/auth/login', {
            method: 'POST',
            body: JSON.stringify({ email, password }),
        });
        
        if (response.success) {
            currentUser = response.user;
            localStorage.setItem('user', JSON.stringify(response.user));
            localStorage.setItem('token', response.token);
            
            showToast('Login successful!', 'success');
            setTimeout(() => {
                window.location.href = '/profile';
            }, 1000);
        }
    } catch (error) {
        showToast(error.message || 'Login failed', 'danger');
    } finally {
        hideLoading();
    }
}

async function handleSignup(userData) {
    try {
        showLoading('Creating account...');
        
        const response = await apiRequest('/auth/signup', {
            method: 'POST',
            body: JSON.stringify(userData),
        });
        
        if (response.success) {
            showToast('Account created successfully!', 'success');
            setTimeout(() => {
                window.location.href = '/login';
            }, 1000);
        }
    } catch (error) {
        showToast(error.message || 'Signup failed', 'danger');
    } finally {
        hideLoading();
    }
}

function handleLogout() {
    localStorage.removeItem('user');
    localStorage.removeItem('token');
    currentUser = null;
    showToast('Logged out successfully', 'success');
    setTimeout(() => {
        window.location.href = '/';
    }, 1000);
}

function checkAuth() {
    const user = localStorage.getItem('user');
    const token = localStorage.getItem('token');
    
    if (user && token) {
        currentUser = JSON.parse(user);
        return true;
    }
    return false;
}

// ===============================================
// SYMPTOM CHECKER
// ===============================================

let selectedSymptoms = [];

function initSymptomChecker() {
    const symptomCheckboxes = document.querySelectorAll('.symptom-checkbox');
    const submitButton = document.querySelector('#submit-symptoms');
    const selectedCount = document.querySelector('#selected-count');
    
    symptomCheckboxes.forEach(checkbox => {
        checkbox.addEventListener('change', (e) => {
            if (e.target.checked) {
                selectedSymptoms.push(e.target.value);
            } else {
                selectedSymptoms = selectedSymptoms.filter(s => s !== e.target.value);
            }
            
            if (selectedCount) {
                selectedCount.textContent = selectedSymptoms.length;
            }
            
            // Enable submit button only if minimum symptoms selected
            if (submitButton) {
                submitButton.disabled = selectedSymptoms.length < 3;
            }
        });
    });
    
    if (submitButton) {
        submitButton.addEventListener('click', async () => {
            await submitSymptoms();
        });
    }
}

async function submitSymptoms() {
    if (selectedSymptoms.length < 3) {
        showToast('Please select at least 3 symptoms', 'warning');
        return;
    }
    
    try {
        showLoading('Analyzing symptoms...');
        
        const response = await apiRequest('/symptoms', {
            method: 'POST',
            body: JSON.stringify({
                symptoms: selectedSymptoms,
                user_id: currentUser?.id,
            }),
        });
        
        // Store results and redirect
        localStorage.setItem('symptomResults', JSON.stringify(response));
        window.location.href = '/result';
        
    } catch (error) {
        showToast(error.message || 'Analysis failed', 'danger');
    } finally {
        hideLoading();
    }
}

// ===============================================
// BIOMARKER FORM
// ===============================================

function initBiomarkerForm() {
    const healthIssueSelect = document.querySelector('#health-issue');
    const biomarkerFields = document.querySelector('#biomarker-fields');
    const submitButton = document.querySelector('#submit-biomarkers');
    
    if (healthIssueSelect) {
        healthIssueSelect.addEventListener('change', (e) => {
            loadBiomarkerFields(e.target.value);
        });
    }
    
    if (submitButton) {
        submitButton.addEventListener('click', async () => {
            await submitBiomarkers();
        });
    }
}

function loadBiomarkerFields(healthIssue) {
    const fieldsContainer = document.querySelector('#biomarker-fields');
    if (!fieldsContainer) return;
    
    // Define biomarker fields for different health issues
    const biomarkerConfigs = {
        diabetes: [
            { name: 'hba1c', label: 'HbA1c', unit: '%', min: 3, max: 20, normal: '4.0-5.6' },
            { name: 'fasting_glucose', label: 'Fasting Glucose', unit: 'mg/dL', min: 50, max: 500, normal: '70-100' },
            { name: 'insulin', label: 'Insulin', unit: 'µU/mL', min: 0, max: 100, normal: '2.6-24.9' },
        ],
        thyroid: [
            { name: 'tsh', label: 'TSH', unit: 'mIU/L', min: 0, max: 20, normal: '0.4-4.0' },
            { name: 't3', label: 'T3', unit: 'ng/dL', min: 50, max: 300, normal: '80-200' },
            { name: 't4', label: 'T4', unit: 'µg/dL', min: 2, max: 20, normal: '4.5-12.5' },
        ],
        cardiovascular: [
            { name: 'cholesterol', label: 'Total Cholesterol', unit: 'mg/dL', min: 100, max: 400, normal: '<200' },
            { name: 'ldl', label: 'LDL', unit: 'mg/dL', min: 50, max: 300, normal: '<100' },
            { name: 'hdl', label: 'HDL', unit: 'mg/dL', min: 20, max: 100, normal: '>40' },
            { name: 'triglycerides', label: 'Triglycerides', unit: 'mg/dL', min: 30, max: 500, normal: '<150' },
        ],
    };
    
    const fields = biomarkerConfigs[healthIssue] || [];
    
    if (fields.length === 0) {
        fieldsContainer.innerHTML = '<p class="text-muted">Please select a health issue</p>';
        return;
    }
    
    fieldsContainer.innerHTML = fields.map(field => `
        <div class="form-group">
            <label class="form-label" for="${field.name}">
                ${field.label} 
                <span class="text-muted" style="font-weight: 400;">(${field.unit})</span>
                <span class="text-muted" style="font-size: 0.85rem;">Normal: ${field.normal}</span>
            </label>
            <input 
                type="number" 
                id="${field.name}" 
                name="${field.name}"
                class="form-input biomarker-input" 
                step="0.1"
                min="${field.min}"
                max="${field.max}"
                placeholder="Enter ${field.label}"
                required
            />
        </div>
    `).join('');
    
    // Add real-time validation
    const inputs = fieldsContainer.querySelectorAll('.biomarker-input');
    inputs.forEach(input => {
        input.addEventListener('blur', () => validateBiomarkerInput(input));
    });
}

function validateBiomarkerInput(input) {
    const value = parseFloat(input.value);
    const min = parseFloat(input.min);
    const max = parseFloat(input.max);
    
    clearFieldError(input);
    
    if (isNaN(value)) {
        showFieldError(input, 'Please enter a valid number');
        return false;
    }
    
    if (value < min || value > max) {
        const confirmMsg = `Value ${value} seems unusual (normal range: ${min}-${max}). Is this correct?`;
        if (!confirm(confirmMsg)) {
            input.focus();
            return false;
        }
    }
    
    return true;
}

async function submitBiomarkers() {
    const healthIssue = document.querySelector('#health-issue')?.value;
    const biomarkerInputs = document.querySelectorAll('.biomarker-input');
    
    if (!healthIssue) {
        showToast('Please select a health issue', 'warning');
        return;
    }
    
    const biomarkers = {};
    let isValid = true;
    
    biomarkerInputs.forEach(input => {
        if (!validateBiomarkerInput(input)) {
            isValid = false;
        }
        biomarkers[input.name] = parseFloat(input.value);
    });
    
    if (!isValid) {
        showToast('Please correct the errors', 'danger');
        return;
    }
    
    try {
        showLoading('Analyzing biomarkers...');
        
        const response = await apiRequest('/lab', {
            method: 'POST',
            body: JSON.stringify({
                health_issue: healthIssue,
                biomarkers: biomarkers,
                user_id: currentUser?.id,
            }),
        });
        
        // Store results and redirect
        localStorage.setItem('biomarkerResults', JSON.stringify(response));
        window.location.href = '/biomarker-result';
        
    } catch (error) {
        showToast(error.message || 'Analysis failed', 'danger');
    } finally {
        hideLoading();
    }
}

// ===============================================
// RESULTS DISPLAY
// ===============================================

function displaySymptomResults() {
    const resultsData = localStorage.getItem('symptomResults');
    if (!resultsData) {
        window.location.href = '/symptom-checker';
        return;
    }
    
    const results = JSON.parse(resultsData);
    const container = document.querySelector('#results-container');
    
    if (!container) return;
    
    // Display top predictions
    const predictions = results.predictions || [];
    const topPredictions = predictions.slice(0, 3);
    
    container.innerHTML = `
        <div class="grid grid-2">
            ${topPredictions.map((pred, index) => `
                <div class="card" style="animation-delay: ${index * 0.1}s;">
                    <div class="card-header">
                        <h3 class="card-title">${pred.condition}</h3>
                        <div style="font-size: 2rem; font-weight: 800; color: ${getProbabilityColor(pred.probability)};">
                            ${(pred.probability * 100).toFixed(1)}%
                        </div>
                    </div>
                    <div class="card-body">
                        <p>${pred.explanation}</p>
                        <div class="mt-md">
                            <strong>Recommendation:</strong>
                            <p class="mt-sm">${pred.recommendation}</p>
                        </div>
                    </div>
                </div>
            `).join('')}
        </div>
        
        <div class="card mt-lg">
            <h3>Important Notice</h3>
            <p class="alert alert-warning">
                <strong>⚠ This is not a medical diagnosis.</strong>
                This tool is for informational purposes only. Please consult a healthcare professional for proper medical advice.
            </p>
        </div>
    `;
}

function displayBiomarkerResults() {
    const resultsData = localStorage.getItem('biomarkerResults');
    if (!resultsData) {
        window.location.href = '/biomarker-form';
        return;
    }
    
    const results = JSON.parse(resultsData);
    const container = document.querySelector('#biomarker-results-container');
    
    if (!container) return;
    
    container.innerHTML = `
        <div class="card">
            <h2>${results.health_status === 'good' ? '✓' : '⚠'} Analysis Complete</h2>
            <p class="alert alert-${results.health_status === 'good' ? 'success' : 'warning'}">
                ${results.summary}
            </p>
        </div>
        
        <div class="grid grid-2 mt-lg">
            <div class="card">
                <h3>Biomarker Analysis</h3>
                <div class="mt-md">
                    ${Object.entries(results.details || {}).map(([key, value]) => `
                        <div style="margin-bottom: 1rem;">
                            <strong>${formatBiomarkerName(key)}:</strong> ${value}
                        </div>
                    `).join('')}
                </div>
            </div>
            
            <div class="card">
                <h3>Recommendations</h3>
                <ul style="list-style: none; padding: 0;">
                    ${(results.recommendations || []).map(rec => `
                        <li style="margin-bottom: 0.75rem; padding-left: 1.5rem; position: relative;">
                            <span style="position: absolute; left: 0;">→</span>
                            ${rec}
                        </li>
                    `).join('')}
                </ul>
            </div>
        </div>
    `;
}

function getProbabilityColor(probability) {
    if (probability >= 0.6) return 'var(--danger-color)';
    if (probability >= 0.3) return 'var(--warning-color)';
    return 'var(--success-color)';
}

function formatBiomarkerName(name) {
    return name.split('_').map(word => 
        word.charAt(0).toUpperCase() + word.slice(1)
    ).join(' ');
}

// ===============================================
// PROFILE MANAGEMENT
// ===============================================

function loadUserProfile() {
    if (!checkAuth()) {
        window.location.href = '/login';
        return;
    }
    
    const form = document.querySelector('#profile-form');
    if (form && currentUser) {
        document.querySelector('#name').value = currentUser.name || '';
        document.querySelector('#email').value = currentUser.email || '';
        document.querySelector('#age').value = currentUser.age || '';
        document.querySelector('#location').value = currentUser.location || '';
        document.querySelector('#phone').value = currentUser.phone || '';
    }
}

async function updateProfile(formData) {
    try {
        showLoading('Updating profile...');
        
        const response = await apiRequest('/profile/update', {
            method: 'PUT',
            body: JSON.stringify(formData),
        });
        
        if (response.success) {
            currentUser = { ...currentUser, ...formData };
            localStorage.setItem('user', JSON.stringify(currentUser));
            showToast('Profile updated successfully!', 'success');
        }
    } catch (error) {
        showToast(error.message || 'Update failed', 'danger');
    } finally {
        hideLoading();
    }
}

// ===============================================
// INITIALIZATION
// ===============================================

document.addEventListener('DOMContentLoaded', () => {
    // Initialize mobile menu
    initMobileMenu();
    
    // Check authentication status
    checkAuth();
    
    // Page-specific initializations
    const path = window.location.pathname;
    
    if (path.includes('symptom-checker')) {
        initSymptomChecker();
    } else if (path.includes('biomarker-form')) {
        initBiomarkerForm();
    } else if (path.includes('result')) {
        displaySymptomResults();
    } else if (path.includes('biomarker-result')) {
        displayBiomarkerResults();
    } else if (path.includes('profile')) {
        loadUserProfile();
    }
    
    // Add fade-in animation to all cards
    const cards = document.querySelectorAll('.card');
    cards.forEach((card, index) => {
        card.style.animationDelay = `${index * 0.1}s`;
        card.classList.add('fade-in');
    });
});

// Add CSS for animations
const style = document.createElement('style');
style.textContent = `
    @keyframes slideInRight {
        from {
            transform: translateX(100%);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
    
    @keyframes slideOutRight {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(100%);
            opacity: 0;
        }
    }
`;
document.head.appendChild(style);
