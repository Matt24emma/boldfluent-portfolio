// static/js/dashboard.js - Professional Dashboard Interactivity

document.addEventListener('DOMContentLoaded', function() {
    // Sidebar Toggle
    initSidebar();
    
    // Mobile Menu
    initMobileMenu();
    
    // Alert Close Buttons
    initAlerts();
    
    // Initialize Charts
    initCharts();
    
    // Initialize Date Range Selector
    initDateRange();
});

function initSidebar() {
    const toggleBtn = document.getElementById('sidebarToggle');
    const sidebar = document.querySelector('.sidebar');
    
    if (toggleBtn && sidebar) {
        toggleBtn.addEventListener('click', function() {
            sidebar.classList.toggle('collapsed');
            document.cookie = `sidebar_collapsed=${sidebar.classList.contains('collapsed')}; path=/`;
        });
    }
}

function initMobileMenu() {
    const mobileBtn = document.getElementById('mobileMenuBtn');
    const sidebar = document.querySelector('.sidebar');
    
    if (mobileBtn && sidebar) {
        mobileBtn.addEventListener('click', function() {
            sidebar.classList.toggle('open');
        });
        
        // Close sidebar when clicking outside on mobile
        document.addEventListener('click', function(e) {
            if (window.innerWidth <= 768 && sidebar.classList.contains('open')) {
                if (!sidebar.contains(e.target) && !mobileBtn.contains(e.target)) {
                    sidebar.classList.remove('open');
                }
            }
        });
    }
}

function initAlerts() {
    document.querySelectorAll('.alert-close').forEach(btn => {
        btn.addEventListener('click', function() {
            this.closest('.alert').remove();
        });
    });
    
    // Auto-dismiss alerts after 5 seconds
    setTimeout(() => {
        document.querySelectorAll('.alert').forEach(alert => {
            alert.style.opacity = '0';
            setTimeout(() => alert.remove(), 300);
        });
    }, 5000);
}

function initCharts() {
    // Traffic Chart
    if (typeof trafficData !== 'undefined') {
        const ctx = document.getElementById('trafficChart')?.getContext('2d');
        if (ctx) {
            new Chart(ctx, {
                type: 'line',
                data: {
                    labels: trafficData.labels,
                    datasets: [
                        {
                            label: 'Visitors',
                            data: trafficData.visitors,
                            borderColor: '#0066ff',
                            backgroundColor: 'rgba(0, 102, 255, 0.05)',
                            fill: true,
                            tension: 0.4,
                            pointRadius: 3,
                            pointHoverRadius: 6
                        },
                        {
                            label: 'Page Views',
                            data: trafficData.pageviews,
                            borderColor: '#10b981',
                            backgroundColor: 'rgba(16, 185, 129, 0.05)',
                            fill: true,
                            tension: 0.4,
                            pointRadius: 3,
                            pointHoverRadius: 6
                        }
                    ]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: true,
                    plugins: {
                        legend: {
                            position: 'top',
                        },
                        tooltip: {
                            mode: 'index',
                            intersect: false,
                        }
                    },
                    scales: {
                        y: {
                            beginAtZero: true,
                            grid: {
                                color: 'rgba(0, 0, 0, 0.05)'
                            }
                        },
                        x: {
                            grid: {
                                display: false
                            }
                        }
                    }
                }
            });
        }
    }
    
    // Device Chart
    if (typeof deviceData !== 'undefined') {
        const ctx = document.getElementById('deviceChart')?.getContext('2d');
        if (ctx) {
            new Chart(ctx, {
                type: 'doughnut',
                data: {
                    labels: deviceData.labels,
                    datasets: [{
                        data: deviceData.data,
                        backgroundColor: ['#0066ff', '#10b981', '#f59e0b', '#ef4444'],
                        borderWidth: 0
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: true,
                    plugins: {
                        legend: {
                            position: 'bottom',
                        }
                    }
                }
            });
        }
    }
    
    // Geo Chart
    if (typeof geoData !== 'undefined' && geoData.labels.length > 0) {
        const ctx = document.getElementById('geoChart')?.getContext('2d');
        if (ctx) {
            new Chart(ctx, {
                type: 'bar',
                data: {
                    labels: geoData.labels,
                    datasets: [{
                        label: 'Visitors',
                        data: geoData.data,
                        backgroundColor: '#0066ff',
                        borderRadius: 8
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: true,
                    plugins: {
                        legend: {
                            display: false
                        }
                    },
                    scales: {
                        y: {
                            beginAtZero: true,
                            grid: {
                                color: 'rgba(0, 0, 0, 0.05)'
                            }
                        },
                        x: {
                            grid: {
                                display: false
                            }
                        }
                    }
                }
            });
        }
    }
    
    // Funnel Chart
    if (typeof funnelData !== 'undefined') {
        const ctx = document.getElementById('funnelChart')?.getContext('2d');
        if (ctx) {
            new Chart(ctx, {
                type: 'bar',
                data: {
                    labels: funnelData.labels,
                    datasets: [{
                        label: 'Leads',
                        data: funnelData.data,
                        backgroundColor: 'rgba(0, 102, 255, 0.7)',
                        borderRadius: 8
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: true,
                    indexAxis: 'y',
                    plugins: {
                        legend: {
                            display: false
                        }
                    },
                    scales: {
                        x: {
                            beginAtZero: true,
                            grid: {
                                display: false
                            }
                        },
                        y: {
                            grid: {
                                display: false
                            }
                        }
                    }
                }
            });
        }
    }
    
    // Sources Chart
    if (typeof sourcesData !== 'undefined') {
        const ctx = document.getElementById('sourcesChart')?.getContext('2d');
        if (ctx) {
            new Chart(ctx, {
                type: 'pie',
                data: {
                    labels: sourcesData.labels,
                    datasets: [{
                        data: sourcesData.data,
                        backgroundColor: ['#0066ff', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#ec489a'],
                        borderWidth: 0
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: true,
                    plugins: {
                        legend: {
                            position: 'bottom',
                        }
                    }
                }
            });
        }
    }
}

function initDateRange() {
    const rangeSelect = document.getElementById('trafficRange');
    if (rangeSelect) {
        rangeSelect.addEventListener('change', function() {
            const days = this.value;
            const url = new URL(window.location.href);
            url.searchParams.set('days', days);
            window.location.href = url.toString();
        });
    }
}

// Real-time updates (optional - every 30 seconds)
let realTimeInterval;
if (document.querySelector('.real-time-indicator')) {
    realTimeInterval = setInterval(function() {
        fetch(window.location.pathname + '?realtime=1')
            .then(response => response.json())
            .then(data => {
                if (data.active_count !== undefined) {
                    const indicator = document.querySelector('.real-time-indicator');
                    if (indicator) {
                        indicator.innerHTML = `
                            <span class="material-symbols-outlined" style="font-size: 14px;">fiber_manual_record</span>
                            ${data.active_count} active now
                        `;
                    }
                }
            })
            .catch(console.error);
    }, 30000);
}

// Cleanup on page unload
window.addEventListener('beforeunload', function() {
    if (realTimeInterval) {
        clearInterval(realTimeInterval);
    }
});

// Add loading states to buttons
document.querySelectorAll('form button[type="submit"]').forEach(button => {
    button.addEventListener('click', function() {
        if (this.closest('form').checkValidity()) {
            const originalText = this.innerHTML;
            this.innerHTML = '<span class="loading-spinner" style="width: 20px; height: 20px;"></span> Loading...';
            this.disabled = true;
            
            // Reset after form submission (fallback)
            setTimeout(() => {
                this.innerHTML = originalText;
                this.disabled = false;
            }, 5000);
        }
    });
});