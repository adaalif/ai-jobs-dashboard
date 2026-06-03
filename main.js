// Global Variables
let allJobs = [];
let pieChart = null;
let barChart = null;
let currentSeniorityFilter = null;
let currentRoleFilter = "All";

const pieColors = [
    '#39bdf8', '#8b5cf6', '#f43f5e', '#10b981', '#f59e0b', '#6366f1'
];

document.addEventListener('DOMContentLoaded', () => {
    loadData();
    
    document.getElementById('reset-btn').addEventListener('click', () => {
        currentSeniorityFilter = null;
        currentRoleFilter = "All";
        document.getElementById('current-filter').textContent = 'All';
        document.getElementById('role-filter').value = 'All';
        updateCharts();
    });

    document.getElementById('role-filter').addEventListener('change', (e) => {
        currentRoleFilter = e.target.value;
        // Reset seniority selection when role changes
        currentSeniorityFilter = null;
        document.getElementById('current-filter').textContent = 'All Levels';
        updateCharts();
    });
});

function loadData() {
    Papa.parse('ai_engineer_jobs_linkedin_processed.csv', {
        download: true,
        header: true,
        skipEmptyLines: true,
        complete: function(results) {
            allJobs = results.data;
            document.getElementById('total-jobs').textContent = allJobs.length;
            initCharts();
        },
        error: function(error) {
            console.error("Error loading CSV: ", error);
            document.getElementById('total-jobs').textContent = "Error";
        }
    });
}

function initCharts() {
    // 1. Initialize Seniority Pie Chart
    const ctxPie = document.getElementById('seniorityChart').getContext('2d');
    Chart.defaults.color = '#94a3b8';
    Chart.defaults.font.family = "'Inter', sans-serif";

    pieChart = new Chart(ctxPie, {
        type: 'doughnut',
        data: { labels: [], datasets: [{ data: [], backgroundColor: pieColors, borderWidth: 0, hoverOffset: 10 }] },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            cutout: '60%',
            plugins: {
                legend: { position: 'bottom', labels: { padding: 20 } },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            const value = context.raw;
                            const total = context.dataset.data.reduce((a, b) => a + b, 0);
                            const percentage = total > 0 ? ((value / total) * 100).toFixed(1) + '%' : '0%';
                            return ` ${context.label}: ${value} (${percentage})`;
                        }
                    }
                }
            },
            onClick: (event, elements) => {
                if (elements.length > 0) {
                    const index = elements[0].index;
                    const selectedLevel = pieChart.data.labels[index];
                    currentSeniorityFilter = selectedLevel;
                    document.getElementById('current-filter').textContent = selectedLevel;
                    updateCharts(); // only need to update bar chart, but updateCharts is fine
                }
            }
        }
    });

    // 2. Initialize Tech Stack Bar Chart
    const ctxBar = document.getElementById('techChart').getContext('2d');
    barChart = new Chart(ctxBar, {
        type: 'bar',
        data: {
            labels: [],
            datasets: [{
                label: '% of Jobs',
                data: [],
                backgroundColor: '#38bdf8',
                borderRadius: 4,
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            animation: { duration: 500, easing: 'easeOutQuart' },
            plugins: {
                legend: { display: false },
                tooltip: { callbacks: { label: context => ` ${context.raw.toFixed(1)}%` } }
            },
            scales: {
                x: { grid: { display: false } },
                y: {
                    grid: { color: 'rgba(255, 255, 255, 0.05)' },
                    title: { display: true, text: '% of Jobs in Selection' }
                }
            }
        }
    });

    updateCharts();
}

function updateCharts() {
    // Apply Role Filter
    let roleFilteredJobs = allJobs;
    if (currentRoleFilter !== "All") {
        roleFilteredJobs = allJobs.filter(job => job.Role === currentRoleFilter);
    }
    
    // Update Total metric
    document.getElementById('total-jobs').textContent = roleFilteredJobs.length;

    // ----- UPDATE PIE CHART (Seniority) -----
    const levelCounts = {};
    roleFilteredJobs.forEach(job => {
        const level = job.Seniority || "Unspecified";
        levelCounts[level] = (levelCounts[level] || 0) + 1;
    });

    pieChart.data.labels = Object.keys(levelCounts);
    pieChart.data.datasets[0].data = Object.values(levelCounts);
    pieChart.update();

    // ----- UPDATE BAR CHART (Tech Stack) -----
    // Apply Seniority Filter
    let fullyFilteredJobs = roleFilteredJobs;
    if (currentSeniorityFilter) {
        fullyFilteredJobs = roleFilteredJobs.filter(job => (job.Seniority || "Unspecified") === currentSeniorityFilter);
    }

    const techCounts = {};
    fullyFilteredJobs.forEach(job => {
        if (job.Technologies) {
            const techs = job.Technologies.split(',').map(t => t.trim()).filter(t => t);
            techs.forEach(t => {
                techCounts[t] = (techCounts[t] || 0) + 1;
            });
        }
    });

    const sortedTechs = Object.entries(techCounts)
        .sort((a, b) => b[1] - a[1])
        .slice(0, 20);

    const totalJobs = fullyFilteredJobs.length;
    
    const labels = sortedTechs.map(t => {
        let name = t[0];
        if (name === 'c++') return 'C++';
        if (['aws', 'gcp', 'sql', 'llm', 'rag', 'ci/cd'].includes(name)) return name.toUpperCase();
        return name.charAt(0).toUpperCase() + name.slice(1);
    });
    
    const data = sortedTechs.map(t => totalJobs > 0 ? (t[1] / totalJobs) * 100 : 0);
    const maxVal = Math.max(...data, 1);
    const bgColors = data.map(val => `rgba(56, 189, 248, ${Math.max(0.3, val/maxVal)})`);

    barChart.data.labels = labels;
    barChart.data.datasets[0].data = data;
    barChart.data.datasets[0].backgroundColor = bgColors;
    barChart.update();
}
