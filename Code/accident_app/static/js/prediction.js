// prediction.js - Form handling and prediction

document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('predictionForm');
    const submitBtn = document.getElementById('submitBtn');
    
    if (form) {
        form.addEventListener('submit', handleFormSubmit);
    }
    
    // Add validation listeners
    addValidationListeners();
});

// Handle form submission
async function handleFormSubmit(e) {
    e.preventDefault();
    
    const submitBtn = document.getElementById('submitBtn');
    const originalText = submitBtn.innerHTML;
    
    // Validate form
    if (!validateForm()) {
        return;
    }
    
    // Disable button and show loading
    submitBtn.disabled = true;
    submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Predicting...';
    
    try {
        const formData = new FormData(e.target);
        
        const response = await fetch('/predict', {
            method: 'POST',
            body: formData
        });
        
        const result = await response.json();
        
        if (result.success) {
            showResultModal(result.result);
        } else {
            showError(result.error || 'Prediction failed. Please try again.');
        }
    } catch (error) {
        console.error('Error:', error);
        showError('An error occurred. Please try again.');
    } finally {
        // Re-enable button
        submitBtn.disabled = false;
        submitBtn.innerHTML = originalText;
    }
}

// Validate form inputs
function validateForm() {
    const casualties = parseInt(document.getElementById('casualties').value);
    const fatalities = parseInt(document.getElementById('fatalities').value);
    
    if (fatalities > casualties) {
        showError('Number of fatalities cannot exceed number of casualties');
        return false;
    }
    
    const year = parseInt(document.getElementById('year').value);
    if (year < 2018 || year > 2025) {
        showError('Year must be between 2018 and 2025');
        return false;
    }
    
    const vehicles = parseInt(document.getElementById('vehicles').value);
    if (vehicles < 1 || vehicles > 5) {
        showError('Number of vehicles must be between 1 and 5');
        return false;
    }
    
    const speed = parseInt(document.getElementById('speed').value);
    if (speed < 30 || speed > 120) {
        showError('Speed limit must be between 30 and 120 km/h');
        return false;
    }
    
    const age = parseInt(document.getElementById('driver_age').value);
    if (age < 18 || age > 70) {
        showError('Driver age must be between 18 and 70 years');
        return false;
    }
    
    return true;
}

// Add real-time validation listeners
function addValidationListeners() {
    const casualties = document.getElementById('casualties');
    const fatalities = document.getElementById('fatalities');
    
    if (casualties && fatalities) {
        fatalities.addEventListener('input', function() {
            const casualtiesVal = parseInt(casualties.value) || 0;
            const fatalitiesVal = parseInt(this.value) || 0;
            
            if (fatalitiesVal > casualtiesVal) {
                this.setCustomValidity('Fatalities cannot exceed casualties');
                this.classList.add('is-invalid');
            } else {
                this.setCustomValidity('');
                this.classList.remove('is-invalid');
            }
        });
        
        casualties.addEventListener('input', function() {
            const casualtiesVal = parseInt(this.value) || 0;
            const fatalitiesVal = parseInt(fatalities.value) || 0;
            
            if (fatalitiesVal > casualtiesVal) {
                fatalities.setCustomValidity('Fatalities cannot exceed casualties');
                fatalities.classList.add('is-invalid');
            } else {
                fatalities.setCustomValidity('');
                fatalities.classList.remove('is-invalid');
            }
        });
    }
}

// Show result modal
function showResultModal(result) {
    const modal = new bootstrap.Modal(document.getElementById('resultModal'));
    const resultContent = document.getElementById('resultContent');
    
    const severity = result.severity;
    const confidence = result.confidence.toFixed(1);
    const probs = result.probabilities;
    
    // Determine color based on severity
    let severityColor, severityIcon;
    if (severity === 'Fatal') {
        severityColor = '#dc2626';
        severityIcon = 'fa-skull-crossbones';
    } else if (severity === 'Serious') {
        severityColor = '#f59e0b';
        severityIcon = 'fa-ambulance';
    } else {
        severityColor = '#22c55e';
        severityIcon = 'fa-check-circle';
    }
    
    resultContent.innerHTML = `
        <div class="result-icon" style="color: ${severityColor}; font-size: 64px; margin-bottom: 20px;">
            <i class="fas ${severityIcon}"></i>
        </div>
        <h3 style="color: ${severityColor}; font-weight: 700; margin-bottom: 10px;">
            ${severity} Accident
        </h3>
        <p class="text-muted mb-4">Prediction Confidence: <strong>${confidence}%</strong></p>
        
        <div class="probability-breakdown" style="text-align: left; max-width: 300px; margin: 0 auto 30px;">
            <h6 class="mb-3" style="text-align: center;">Probability Breakdown:</h6>
            <div class="mb-2">
                <div class="d-flex justify-content-between mb-1">
                    <span><i class="fas fa-skull-crossbones" style="color: #dc2626;"></i> Fatal</span>
                    <strong>${probs.Fatal.toFixed(1)}%</strong>
                </div>
                <div class="progress" style="height: 8px;">
                    <div class="progress-bar" style="width: ${probs.Fatal}%; background-color: #dc2626;"></div>
                </div>
            </div>
            <div class="mb-2">
                <div class="d-flex justify-content-between mb-1">
                    <span><i class="fas fa-ambulance" style="color: #f59e0b;"></i> Serious</span>
                    <strong>${probs.Serious.toFixed(1)}%</strong>
                </div>
                <div class="progress" style="height: 8px;">
                    <div class="progress-bar" style="width: ${probs.Serious}%; background-color: #f59e0b;"></div>
                </div>
            </div>
            <div class="mb-2">
                <div class="d-flex justify-content-between mb-1">
                    <span><i class="fas fa-check-circle" style="color: #22c55e;"></i> Minor</span>
                    <strong>${probs.Minor.toFixed(1)}%</strong>
                </div>
                <div class="progress" style="height: 8px;">
                    <div class="progress-bar" style="width: ${probs.Minor}%; background-color: #22c55e;"></div>
                </div>
            </div>
        </div>
        
        <button class="btn btn-primary" onclick="closeResultModal()">
            <i class="fas fa-times"></i> Close
        </button>
        <button class="btn btn-outline-primary" onclick="resetPredictionForm()">
            <i class="fas fa-redo"></i> New Prediction
        </button>
    `;
    
    modal.show();
}

// Close result modal
function closeResultModal() {
    const modal = bootstrap.Modal.getInstance(document.getElementById('resultModal'));
    if (modal) {
        modal.hide();
    }
}

// Reset form for new prediction
function resetPredictionForm() {
    closeResultModal();
    document.getElementById('predictionForm').reset();
    window.scrollTo({ top: 0, behavior: 'smooth' });
}

// Show error message
function showError(message) {
    const alertDiv = document.createElement('div');
    alertDiv.className = 'alert alert-danger alert-dismissible fade show position-fixed';
    alertDiv.style.cssText = 'top: 80px; right: 20px; z-index: 9999; min-width: 300px;';
    alertDiv.innerHTML = `
        <i class="fas fa-exclamation-circle"></i> ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    document.body.appendChild(alertDiv);
    
    setTimeout(() => {
        alertDiv.remove();
    }, 5000);
}

// Show success message
function showSuccess(message) {
    const alertDiv = document.createElement('div');
    alertDiv.className = 'alert alert-success alert-dismissible fade show position-fixed';
    alertDiv.style.cssText = 'top: 80px; right: 20px; z-index: 9999; min-width: 300px;';
    alertDiv.innerHTML = `
        <i class="fas fa-check-circle"></i> ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    document.body.appendChild(alertDiv);
    
    setTimeout(() => {
        alertDiv.remove();
    }, 3000);
}