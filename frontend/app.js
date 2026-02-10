// Configuration
const API_BASE_URL = 'http://127.0.0.1:8000'; // Update for production

// Model color mapping (will be populated from API)
const MODEL_COLORS = {};

// State
let chart = null;
let allModels = [];
let selectedModelIds = [];

// Initialize
document.addEventListener('DOMContentLoaded', async () => {
    // Set default date range (last 30 days)
    setDateRange(30);

    // Load models
    await loadModels();

    // Load data
    await loadData();

    // Set up event listeners
    document.getElementById('refreshBtn').addEventListener('click', loadData);
    document.getElementById('startDate').addEventListener('change', loadData);
    document.getElementById('endDate').addEventListener('change', loadData);
});

// Set date range
function setDateRange(days) {
    const endDate = new Date();
    const startDate = new Date();
    startDate.setDate(startDate.getDate() - days);

    document.getElementById('endDate').value = formatDate(endDate);
    document.getElementById('startDate').value = formatDate(startDate);

    if (allModels.length > 0) {
        loadData();
    }
}

// Format date for input
function formatDate(date) {
    return date.toISOString().split('T')[0];
}

// Load models
async function loadModels() {
    try {
        const response = await fetch(`${API_BASE_URL}/models?enabled_only=true`);
        if (!response.ok) throw new Error('Failed to load models');

        allModels = await response.json();

        // Select all models by default
        selectedModelIds = allModels.map(m => m.id);

        // Render model selector
        renderModelSelector();

        // Populate color mapping from API
        allModels.forEach(model => {
            MODEL_COLORS[model.name] = model.color;
        });

    } catch (error) {
        console.error('Error loading models:', error);
        showError('Failed to load models. Make sure the backend is running.');
    }
}

// Render model selector
function renderModelSelector() {
    const container = document.getElementById('modelSelector');
    container.innerHTML = '';

    allModels.forEach(model => {
        const checkbox = document.createElement('label');
        checkbox.className = 'inline-flex items-center cursor-pointer';
        checkbox.innerHTML = `
            <input
                type="checkbox"
                value="${model.id}"
                ${selectedModelIds.includes(model.id) ? 'checked' : ''}
                class="rounded border-gray-300 text-blue-600 shadow-sm focus:border-blue-500 focus:ring-blue-500"
            >
            <span class="ml-2 flex items-center">
                <span class="w-3 h-3 rounded-full mr-2" style="background-color: ${MODEL_COLORS[model.name] || '#888'}"></span>
                <span class="text-sm font-medium text-gray-700">${model.name}</span>
            </span>
        `;

        const input = checkbox.querySelector('input');
        input.addEventListener('change', (e) => {
            const modelId = parseInt(e.target.value);
            if (e.target.checked) {
                selectedModelIds.push(modelId);
            } else {
                selectedModelIds = selectedModelIds.filter(id => id !== modelId);
            }
            loadData();
        });

        container.appendChild(checkbox);
    });
}

// Load and display data
async function loadData() {
    const startDate = document.getElementById('startDate').value;
    const endDate = document.getElementById('endDate').value;

    if (!startDate || !endDate || selectedModelIds.length === 0) {
        return;
    }

    try {
        // Load time series data
        const modelIdsParam = selectedModelIds.join(',');
        const response = await fetch(
            `${API_BASE_URL}/popularity/timeseries?start_date=${startDate}&end_date=${endDate}&model_ids=${modelIdsParam}`
        );

        if (!response.ok) throw new Error('Failed to load data');

        const data = await response.json();
        renderChart(data);

        // Load latest rankings
        await loadLatestRankings();

    } catch (error) {
        console.error('Error loading data:', error);
        showError('Failed to load data. Please try again.');
    }
}

// Render chart
function renderChart(data) {
    const ctx = document.getElementById('popularityChart');

    // Destroy existing chart
    if (chart) {
        chart.destroy();
    }

    // Prepare datasets
    const datasets = Object.entries(data.data).map(([modelName, dataPoints]) => {
        return {
            label: modelName,
            data: dataPoints.map(point => ({
                x: point.date,
                y: point.score,
            })),
            borderColor: MODEL_COLORS[modelName] || '#888',
            backgroundColor: MODEL_COLORS[modelName] || '#888',
            borderWidth: 2,
            fill: false,
            tension: 0.3,
            pointRadius: 0,
            pointHoverRadius: 5,
        };
    });

    // Create chart
    chart = new Chart(ctx, {
        type: 'line',
        data: { datasets },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: {
                mode: 'index',
                intersect: false,
            },
            plugins: {
                legend: {
                    display: true,
                    position: 'top',
                    labels: {
                        usePointStyle: true,
                        padding: 15,
                        font: {
                            size: 12,
                            family: 'Inter',
                        },
                    },
                },
                tooltip: {
                    backgroundColor: 'rgba(0, 0, 0, 0.8)',
                    padding: 12,
                    titleFont: {
                        size: 13,
                        family: 'Inter',
                    },
                    bodyFont: {
                        size: 12,
                        family: 'Inter',
                    },
                    callbacks: {
                        label: function(context) {
                            return `${context.dataset.label}: ${context.parsed.y.toFixed(1)}`;
                        }
                    }
                },
            },
            scales: {
                x: {
                    type: 'time',
                    time: {
                        unit: 'day',
                        displayFormats: {
                            day: 'MMM d',
                        },
                    },
                    grid: {
                        display: false,
                    },
                    ticks: {
                        font: {
                            size: 11,
                            family: 'Inter',
                        },
                    },
                },
                y: {
                    beginAtZero: true,
                    max: 100,
                    grid: {
                        color: 'rgba(0, 0, 0, 0.05)',
                    },
                    ticks: {
                        font: {
                            size: 11,
                            family: 'Inter',
                        },
                    },
                    title: {
                        display: true,
                        text: 'Popularity Score',
                        font: {
                            size: 12,
                            family: 'Inter',
                            weight: '500',
                        },
                    },
                },
            },
        },
    });
}

// Load latest rankings
async function loadLatestRankings() {
    try {
        const response = await fetch(`${API_BASE_URL}/popularity/latest`);
        if (!response.ok) throw new Error('Failed to load rankings');

        const data = await response.json();
        renderLatestRankings(data.scores);

    } catch (error) {
        console.error('Error loading rankings:', error);
    }
}

// Render latest rankings
function renderLatestRankings(scores) {
    const container = document.getElementById('latestRankings');
    container.innerHTML = '';

    scores.forEach(score => {
        const item = document.createElement('div');
        item.className = 'flex items-center justify-between p-4 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors';

        const trendColor = score.trend.startsWith('+') ? 'text-green-600' :
                          score.trend.startsWith('-') ? 'text-red-600' : 'text-gray-600';

        item.innerHTML = `
            <div class="flex items-center">
                <span class="text-2xl font-bold text-gray-400 w-10">#${score.rank}</span>
                <span class="w-3 h-3 rounded-full mr-3" style="background-color: ${MODEL_COLORS[score.model] || '#888'}"></span>
                <span class="text-lg font-semibold text-gray-900">${score.model}</span>
            </div>
            <div class="flex items-center gap-4">
                <span class="text-sm font-medium ${trendColor}">${score.trend}</span>
                <span class="text-2xl font-bold text-gray-900">${score.score.toFixed(1)}</span>
            </div>
        `;

        container.appendChild(item);
    });
}

// Show error message
function showError(message) {
    // Simple error display - could be enhanced with a toast library
    alert(message);
}
