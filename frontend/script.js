const API_BASE_URL = window.location.hostname === 'localhost' 
    ? 'http://localhost:8000' 
    : 'http://backend:8000';

// Глобальные переменные для графиков
let priceTrendChart = null;
let topProductsChart = null;
let selectedCategoryId = null;

// Инициализация при загрузке страницы
document.addEventListener('DOMContentLoaded', () => {
    loadStats();
    loadCategories();
    loadPriceTrends();
    loadTopProducts();
    loadProducts();
    
    // Обработчик изменения фильтра
    document.getElementById('category-filter').addEventListener('change', (e) => {
        selectedCategoryId = e.target.value || null;
        loadPriceTrends();
        loadTopProducts();
        loadProducts();
    });
});

// Загрузка статистики
async function loadStats() {
    try {
        const response = await fetch(`${API_BASE_URL}/api/stats`);
        const data = await response.json();
        
        document.getElementById('total-products').textContent = data.total_products;
        document.getElementById('total-categories').textContent = data.total_categories;
        document.getElementById('avg-price').textContent = `${data.avg_price.toLocaleString('ru-RU')} ₽`;
        document.getElementById('last-update').textContent = new Date().toLocaleString('ru-RU');
    } catch (error) {
        console.error('Ошибка загрузки статистики:', error);
    }
}

// Загрузка категорий для фильтра
async function loadCategories() {
    try {
        const response = await fetch(`${API_BASE_URL}/api/categories`);
        const categories = await response.json();
        
        const select = document.getElementById('category-filter');
        categories.forEach(cat => {
            const option = document.createElement('option');
            option.value = cat.id;
            option.textContent = cat.name;
            select.appendChild(option);
        });
    } catch (error) {
        console.error('Ошибка загрузки категорий:', error);
    }
}

// Загрузка динамики цен
async function loadPriceTrends() {
    try {
        const url = selectedCategoryId 
            ? `${API_BASE_URL}/api/price-trends?days=7&category_id=${selectedCategoryId}`
            : `${API_BASE_URL}/api/price-trends?days=7`;
            
        const response = await fetch(url);
        const data = await response.json();
        
        renderPriceTrendChart(data);
    } catch (error) {
        console.error('Ошибка загрузки динамики цен:', error);
    }
}

// Отрисовка графика динамики цен
function renderPriceTrendChart(data) {
    const ctx = document.getElementById('price-trend-chart').getContext('2d');
    
    // Группируем данные по датам
    const dates = [...new Set(data.map(d => d.date))].sort();
    const datasets = {};
    
    data.forEach(d => {
        if (!datasets[d.category]) {
            datasets[d.category] = {
                label: d.category,
                data: [],
                borderColor: getRandomColor(),
                tension: 0.4
            };
        }
    });
    
    dates.forEach(date => {
        data.filter(d => d.date === date).forEach(d => {
            datasets[d.category].data.push(d.avg_price);
        });
    });
    
    if (priceTrendChart) {
        priceTrendChart.destroy();
    }
    
    priceTrendChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: dates,
            datasets: Object.values(datasets)
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    position: 'top',
                },
                title: {
                    display: false
                }
            },
            scales: {
                y: {
                    beginAtZero: false,
                    ticks: {
                        callback: function(value) {
                            return value.toLocaleString('ru-RU') + ' ₽';
                        }
                    }
                }
            }
        }
    });
}

// Загрузка топ товаров
async function loadTopProducts() {
    try {
        const response = await fetch(`${API_BASE_URL}/api/top-products?limit=5`);
        const data = await response.json();
        
        renderTopProductsChart(data);
    } catch (error) {
        console.error('Ошибка загрузки топ товаров:', error);
    }
}

// Отрисовка графика топ товаров
function renderTopProductsChart(data) {
    const ctx = document.getElementById('top-products-chart').getContext('2d');
    
    if (topProductsChart) {
        topProductsChart.destroy();
    }
    
    topProductsChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: data.map(d => d.name.substring(0, 30) + '...'),
            datasets: [{
                label: 'Количество отзывов',
                data: data.map(d => d.feedbacks),
                backgroundColor: 'rgba(102, 126, 234, 0.8)',
                borderColor: 'rgba(102, 126, 234, 1)',
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            indexAxis: 'y',
            plugins: {
                legend: {
                    display: false
                }
            },
            scales: {
                x: {
                    beginAtZero: true,
                    ticks: {
                        callback: function(value) {
                            return value.toLocaleString('ru-RU');
                        }
                    }
                }
            }
        }
    });
}

// Загрузка списка товаров
async function loadProducts() {
    try {
        const url = selectedCategoryId 
            ? `${API_BASE_URL}/api/products?category_id=${selectedCategoryId}&limit=20`
            : `${API_BASE_URL}/api/products?limit=20`;
            
        const response = await fetch(url);
        const data = await response.json();
        
        renderProductsTable(data.products);
    } catch (error) {
        console.error('Ошибка загрузки товаров:', error);
    }
}

// Отрисовка таблицы товаров
function renderProductsTable(products) {
    const tbody = document.querySelector('#products-table tbody');
    tbody.innerHTML = '';
    
    products.forEach(product => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${product.name}</td>
            <td>${product.category}</td>
            <td>${product.price.toLocaleString('ru-RU')} ₽</td>
            <td>${product.rating ? '⭐ ' + product.rating : '-'}</td>
            <td>${product.feedbacks ? product.feedbacks.toLocaleString('ru-RU') : '-'}</td>
        `;
        tbody.appendChild(row);
    });
}

// Генерация случайного цвета для графика
function getRandomColor() {
    const colors = [
        'rgba(102, 126, 234, 1)',
        'rgba(118, 75, 162, 1)',
        'rgba(255, 99, 132, 1)',
        'rgba(54, 162, 235, 1)',
        'rgba(255, 206, 86, 1)',
        'rgba(75, 192, 192, 1)'
    ];
    return colors[Math.floor(Math.random() * colors.length)];
}