// charts.js - Enhanced with medium fonts and better sizing

let charts = {};

document.addEventListener('DOMContentLoaded', function() {
    loadChartData();
});

async function loadChartData() {
    try {
        const response = await fetch('/api/chart-data');
        const result = await response.json();
        
        if (result.success) {
            const data = result.data;
            createSeverityChart(data.severity);
            createStatesChart(data.states);
            createTimeChart(data.time_analysis);
            createWeatherChart(data.weather);
            createVehicleChart(data.vehicle_types);
            createCasualtiesChart();
        }
    } catch (error) {
        console.error('Error loading chart data:', error);
    }
}

// Common chart options
const commonOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
        legend: {
            labels: {
                font: {
                    size: 13,
                    weight: '600'
                },
                padding: 12,
                usePointStyle: true
            }
        }
    }
};

function createSeverityChart(data) {
    const ctx = document.getElementById('severityChart');
    if (!ctx) return;
    
    charts.severity = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: Object.keys(data),
            datasets: [{
                data: Object.values(data),
                backgroundColor: [
                    'rgba(220, 38, 38, 0.8)',
                    'rgba(34, 197, 94, 0.8)',
                    'rgba(245, 158, 11, 0.8)'
                ],
                borderWidth: 3,
                borderColor: '#fff'
            }]
        },
        options: {
            ...commonOptions,
            cutout: '60%',
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        font: {
                            size: 13,
                            weight: '600'
                        },
                        padding: 15
                    }
                },
                tooltip: {
                    titleFont: { size: 14 },
                    bodyFont: { size: 13 },
                    padding: 12
                }
            }
        }
    });
}

function createStatesChart(data) {
    const ctx = document.getElementById('statesChart');
    if (!ctx) return;
    
    const sortedData = Object.entries(data)
        .sort((a, b) => b[1] - a[1])
        .slice(0, 10);
    
    charts.states = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: sortedData.map(item => item[0]),
            datasets: [{
                label: 'Number of Accidents',
                data: sortedData.map(item => item[1]),
                backgroundColor: 'rgba(30, 64, 175, 0.8)',
                borderColor: 'rgba(30, 64, 175, 1)',
                borderWidth: 2,
                borderRadius: 6
            }]
        },
        options: {
            ...commonOptions,
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    titleFont: { size: 14 },
                    bodyFont: { size: 13 },
                    padding: 12
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        font: { size: 12 }
                    },
                    grid: {
                        color: 'rgba(0, 0, 0, 0.05)'
                    }
                },
                x: {
                    ticks: {
                        font: { size: 12 }
                    },
                    grid: {
                        display: false
                    }
                }
            }
        }
    });
}

function createTimeChart(data) {
    const ctx = document.getElementById('timeChart');
    if (!ctx) return;
    
    const months = ['January', 'February', 'March', 'April', 'May', 'June',
                   'July', 'August', 'September', 'October', 'November', 'December'];
    
    const orderedData = months.map(month => data[month] || 0);
    
    charts.time = new Chart(ctx, {
        type: 'line',
        data: {
            labels: months.map(m => m.substring(0, 3)),
            datasets: [{
                label: 'Accidents per Month',
                data: orderedData,
                borderColor: 'rgba(220, 38, 38, 1)',
                backgroundColor: 'rgba(220, 38, 38, 0.1)',
                borderWidth: 3,
                fill: true,
                tension: 0.4,
                pointRadius: 4,
                pointHoverRadius: 6
            }]
        },
        options: {
            ...commonOptions,
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    titleFont: { size: 14 },
                    bodyFont: { size: 13 },
                    padding: 12
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        font: { size: 12 }
                    },
                    grid: {
                        color: 'rgba(0, 0, 0, 0.05)'
                    }
                },
                x: {
                    ticks: {
                        font: { size: 12 }
                    },
                    grid: {
                        display: false
                    }
                }
            }
        }
    });
}

function createWeatherChart(data) {
    const ctx = document.getElementById('weatherChart');
    if (!ctx) return;
    
    charts.weather = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: Object.keys(data),
            datasets: [{
                data: Object.values(data),
                backgroundColor: [
                    'rgba(59, 130, 246, 0.8)',
                    'rgba(107, 114, 128, 0.8)',
                    'rgba(245, 158, 11, 0.8)',
                    'rgba(34, 197, 94, 0.8)',
                    'rgba(139, 92, 246, 0.8)'
                ],
                borderWidth: 3,
                borderColor: '#fff'
            }]
        },
        options: {
            ...commonOptions,
            cutout: '60%',
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        font: {
                            size: 12,
                            weight: '600'
                        },
                        padding: 12
                    }
                },
                tooltip: {
                    titleFont: { size: 14 },
                    bodyFont: { size: 13 },
                    padding: 12
                }
            }
        }
    });
}

function createVehicleChart(data) {
    const ctx = document.getElementById('vehicleChart');
    if (!ctx) return;
    
    charts.vehicle = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: Object.keys(data),
            datasets: [{
                data: Object.values(data),
                backgroundColor: [
                    'rgba(220, 38, 38, 0.8)',
                    'rgba(245, 158, 11, 0.8)',
                    'rgba(34, 197, 94, 0.8)',
                    'rgba(59, 130, 246, 0.8)'
                ],
                borderWidth: 3,
                borderColor: '#fff'
            }]
        },
        options: {
            ...commonOptions,
            cutout: '60%',
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        font: {
                            size: 12,
                            weight: '600'
                        },
                        padding: 12
                    }
                },
                tooltip: {
                    titleFont: { size: 14 },
                    bodyFont: { size: 13 },
                    padding: 12
                }
            }
        }
    });
}

function createCasualtiesChart() {
    const ctx = document.getElementById('casualtiesChart');
    if (!ctx) return;
    
    // Sample data - replace with actual data from backend
    charts.casualties = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['Fatal', 'Serious', 'Minor'],
            datasets: [
                {
                    label: 'Total Casualties',
                    data: [500, 800, 400],
                    backgroundColor: 'rgba(59, 130, 246, 0.8)',
                    borderColor: 'rgba(59, 130, 246, 1)',
                    borderWidth: 2,
                    borderRadius: 6
                },
                {
                    label: 'Total Fatalities',
                    data: [300, 150, 50],
                    backgroundColor: 'rgba(220, 38, 38, 0.8)',
                    borderColor: 'rgba(220, 38, 38, 1)',
                    borderWidth: 2,
                    borderRadius: 6
                }
            ]
        },
        options: {
            ...commonOptions,
            plugins: {
                legend: {
                    position: 'top',
                    labels: {
                        font: {
                            size: 13,
                            weight: '600'
                        },
                        padding: 15,
                        usePointStyle: true
                    }
                },
                tooltip: {
                    titleFont: { size: 14 },
                    bodyFont: { size: 13 },
                    padding: 12
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        font: { size: 12 }
                    },
                    grid: {
                        color: 'rgba(0, 0, 0, 0.05)'
                    }
                },
                x: {
                    ticks: {
                        font: { size: 12 }
                    },
                    grid: {
                        display: false
                    }
                }
            }
        }
    });
}

function destroyAllCharts() {
    Object.values(charts).forEach(chart => {
        if (chart) chart.destroy();
    });
    charts = {};
}

function refreshCharts() {
    destroyAllCharts();
    loadChartData();
}

function exportToCSV() {
    alert('CSV Export functionality - Connect to backend');
}

function exportToJSON() {
    alert('JSON Export functionality - Connect to backend');
}