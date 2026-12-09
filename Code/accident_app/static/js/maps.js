// maps.js - Google Maps integration with traffic and accident markers

let map;
let trafficLayer;
let markers = [];
let infoWindow;
let accidentData = [];

// Initialize map when page loads
document.addEventListener('DOMContentLoaded', function() {
    // Wait for Google Maps API to load
    const checkMapReady = setInterval(function() {
        if (typeof google !== 'undefined' && window.mapInitialized) {
            clearInterval(checkMapReady);
            initializeMap();
        }
    }, 100);
    
    // Setup event listeners
    setupControlListeners();
});

// Initialize Google Map
function initializeMap() {
    // Center on India
    const indiaCenter = { lat: 20.5937, lng: 78.9629 };
    
    map = new google.maps.Map(document.getElementById('map'), {
        center: indiaCenter,
        zoom: 5,
        styles: [
            {
                featureType: 'poi',
                stylers: [{ visibility: 'off' }]
            }
        ],
        mapTypeControl: true,
        streetViewControl: false,
        fullscreenControl: true
    });
    
    // Initialize traffic layer
    trafficLayer = new google.maps.TrafficLayer();
    trafficLayer.setMap(map);
    
    // Initialize info window
    infoWindow = new google.maps.InfoWindow();
    
    // Load accident data
    loadAccidentData();
}

// Load accident data from API
async function loadAccidentData() {
    try {
        const response = await fetch('/api/accidents');
        const result = await response.json();
        
        if (result.success) {
            accidentData = result.data;
            createMarkers(accidentData);
            updateStatistics(accidentData);
            hideLoading();
        } else {
            console.error('Failed to load accident data');
            hideLoading();
        }
    } catch (error) {
        console.error('Error loading accident data:', error);
        hideLoading();
    }
}

// Create markers for accidents
function createMarkers(data) {
    // Clear existing markers
    clearMarkers();
    
    // City coordinates (approximate)
    const cityCoords = {
        'Mumbai': { lat: 19.0760, lng: 72.8777 },
        'Delhi': { lat: 28.7041, lng: 77.1025 },
        'New Delhi': { lat: 28.6139, lng: 77.2090 },
        'Bangalore': { lat: 12.9716, lng: 77.5946 },
        'Kolkata': { lat: 22.5726, lng: 88.3639 },
        'Chennai': { lat: 13.0827, lng: 80.2707 },
        'Hyderabad': { lat: 17.3850, lng: 78.4867 },
        'Pune': { lat: 18.5204, lng: 73.8567 },
        'Ahmedabad': { lat: 23.0225, lng: 72.5714 },
        'Surat': { lat: 21.1702, lng: 72.8311 },
        'Jaipur': { lat: 26.9124, lng: 75.7873 },
        'Lucknow': { lat: 26.8467, lng: 80.9462 },
        'Kanpur': { lat: 26.4499, lng: 80.3319 },
        'Nagpur': { lat: 21.1458, lng: 79.0882 },
        'Indore': { lat: 22.7196, lng: 75.8577 },
        'Thane': { lat: 19.2183, lng: 72.9781 },
        'Bhopal': { lat: 23.2599, lng: 77.4126 },
        'Visakhapatnam': { lat: 17.6868, lng: 83.2185 },
        'Vadodara': { lat: 22.3072, lng: 73.1812 },
        'Coimbatore': { lat: 11.0168, lng: 76.9558 },
        'Ludhiana': { lat: 30.9010, lng: 75.8573 },
        'Agra': { lat: 27.1767, lng: 78.0081 },
        'Madurai': { lat: 9.9252, lng: 78.1198 },
        'Varanasi': { lat: 25.3176, lng: 82.9739 },
        'Mysore': { lat: 12.2958, lng: 76.6394 },
        'Mangalore': { lat: 12.9141, lng: 74.8560 },
        'Jodhpur': { lat: 26.2389, lng: 73.0243 },
        'Tirupati': { lat: 13.6288, lng: 79.4192 }
    };
    
    data.forEach((accident, index) => {
        const city = accident['City Name'];
        const coords = cityCoords[city];
        
        if (coords) {
            // Add slight random offset to avoid overlapping markers
            const lat = coords.lat + (Math.random() - 0.5) * 0.1;
            const lng = coords.lng + (Math.random() - 0.5) * 0.1;
            
            const severity = accident['Accident Severity'];
            const color = getSeverityColor(severity);
            
            const marker = new google.maps.Marker({
                position: { lat: lat, lng: lng },
                map: map,
                title: `${severity} Accident`,
                icon: {
                    path: google.maps.SymbolPath.CIRCLE,
                    scale: 8,
                    fillColor: color,
                    fillOpacity: 0.8,
                    strokeColor: '#ffffff',
                    strokeWeight: 2
                },
                severity: severity,
                data: accident
            });
            
            // Add click listener
            marker.addListener('click', function() {
                showInfoWindow(marker);
            });
            
            markers.push(marker);
        }
    });
}

// Show info window for marker
function showInfoWindow(marker) {
    const data = marker.data;
    const severity = data['Accident Severity'];
    const color = getSeverityColor(severity);
    
    const content = `
        <div class="info-window-content">
            <h6 style="color: ${color};">
                <i class="fas ${getSeverityIcon(severity)}"></i> ${severity} Accident
            </h6>
            <p><strong>Location:</strong> ${data['City Name']}, ${data['State Name']}</p>
            <p><strong>Casualties:</strong> ${data['Number of Casualties']}</p>
            <p><strong>Fatalities:</strong> ${data['Number of Fatalities']}</p>
        </div>
    `;
    
    infoWindow.setContent(content);
    infoWindow.open(map, marker);
}

// Get severity color
function getSeverityColor(severity) {
    const colors = {
        'Fatal': '#dc2626',
        'Serious': '#f59e0b',
        'Minor': '#22c55e'
    };
    return colors[severity] || '#6b7280';
}

// Get severity icon
function getSeverityIcon(severity) {
    const icons = {
        'Fatal': 'fa-skull-crossbones',
        'Serious': 'fa-ambulance',
        'Minor': 'fa-check-circle'
    };
    return icons[severity] || 'fa-exclamation-circle';
}

// Clear all markers
function clearMarkers() {
    markers.forEach(marker => marker.setMap(null));
    markers = [];
}

// Update statistics
function updateStatistics(data) {
    const total = data.length;
    const fatal = data.filter(d => d['Accident Severity'] === 'Fatal').length;
    const serious = data.filter(d => d['Accident Severity'] === 'Serious').length;
    const minor = data.filter(d => d['Accident Severity'] === 'Minor').length;
    
    document.getElementById('totalMarkers').textContent = total;
    document.getElementById('fatalCount').textContent = fatal;
    document.getElementById('seriousCount').textContent = serious;
    document.getElementById('minorCount').textContent = minor;
}

// Setup control listeners
function setupControlListeners() {
    // Traffic toggle
    const trafficToggle = document.getElementById('trafficToggle');
    if (trafficToggle) {
        trafficToggle.addEventListener('change', function() {
            if (this.checked) {
                trafficLayer.setMap(map);
            } else {
                trafficLayer.setMap(null);
            }
        });
    }
    
    // Markers toggle
    const markersToggle = document.getElementById('markersToggle');
    if (markersToggle) {
        markersToggle.addEventListener('change', function() {
            markers.forEach(marker => {
                marker.setMap(this.checked ? map : null);
            });
        });
    }
    
    // Severity filter
    const severityFilter = document.getElementById('severityFilter');
    if (severityFilter) {
        severityFilter.addEventListener('change', function() {
            filterBySeverity(this.value);
        });
    }
}

// Filter markers by severity
function filterBySeverity(severity) {
    if (severity === 'all') {
        markers.forEach(marker => marker.setMap(map));
        updateStatistics(accidentData);
    } else {
        const filteredData = [];
        markers.forEach(marker => {
            if (marker.severity === severity) {
                marker.setMap(map);
                filteredData.push(marker.data);
            } else {
                marker.setMap(null);
            }
        });
        updateStatistics(filteredData);
    }
}

// Reset map view
function resetMap() {
    const indiaCenter = { lat: 20.5937, lng: 78.9629 };
    map.setCenter(indiaCenter);
    map.setZoom(5);
    
    // Reset filters
    document.getElementById('severityFilter').value = 'all';
    filterBySeverity('all');
    
    // Show traffic and markers
    document.getElementById('trafficToggle').checked = true;
    document.getElementById('markersToggle').checked = true;
    trafficLayer.setMap(map);
    markers.forEach(marker => marker.setMap(map));
}

// Hide loading overlay
function hideLoading() {
    const loadingOverlay = document.getElementById('loadingOverlay');
    if (loadingOverlay) {
        loadingOverlay.style.display = 'none';
    }
}

// Show loading overlay
function showLoading() {
    const loadingOverlay = document.getElementById('loadingOverlay');
    if (loadingOverlay) {
        loadingOverlay.style.display = 'flex';
    }
}