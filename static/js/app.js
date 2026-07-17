/* static/js/app.js */

document.addEventListener('DOMContentLoaded', () => {
    // DOM Elements
    const amountInput = document.getElementById('amountInput');
    const fromCurrencyBtn = document.getElementById('fromCurrencyBtn');
    const fromCurrencyDropdown = document.getElementById('fromCurrencyDropdown');
    const fromSearchInput = document.getElementById('fromSearchInput');
    const fromOptionsList = document.getElementById('fromOptionsList');
    
    const toCurrencyBtn = document.getElementById('toCurrencyBtn');
    const toCurrencyDropdown = document.getElementById('toCurrencyDropdown');
    const toSearchInput = document.getElementById('toSearchInput');
    const toOptionsList = document.getElementById('toOptionsList');
    
    const swapCurrenciesBtn = document.getElementById('swapCurrenciesBtn');
    const converterForm = document.getElementById('converterForm');
    const resultPanel = document.getElementById('resultPanel');
    const resultValueDisplay = document.getElementById('resultValueDisplay');
    const resultPercentageBadge = document.getElementById('resultPercentageBadge');
    const rateInfoDisplay = document.getElementById('rateInfoDisplay');
    const inverseRateInfoDisplay = document.getElementById('inverseRateInfoDisplay');
    const lastUpdatedDisplay = document.getElementById('lastUpdatedDisplay');
    const toggleFavoriteBtn = document.getElementById('toggleFavoriteBtn');
    
    const chartTabs = document.getElementById('chartTabs');
    const popularConversionsGrid = document.getElementById('popularConversionsGrid');
    const favoritesContainer = document.getElementById('favoritesContainer');
    const currencyDetailsContent = document.getElementById('currencyDetailsContent');
    const autoUpdateStatus = document.getElementById('autoUpdateStatus');
    
    // Application State Variables
    let currentFrom = 'USD';
    let currentTo = 'NPR';
    let activePeriod = '30d';
    let historicalChartInstance = null;
    let autoUpdateInterval = null;
    let lastConvertTime = null;
    let conversionRunning = false;

    // --- Drodown Utility Functions ---
    
    function toggleDropdown(dropdown) {
        // Hide other dropdowns
        if (dropdown === fromCurrencyDropdown) {
            toCurrencyDropdown.classList.remove('show');
        } else {
            fromCurrencyDropdown.classList.remove('show');
        }
        dropdown.classList.toggle('show');
        
        // Focus search input
        const searchInput = dropdown.querySelector('.dropdown-search-input');
        if (dropdown.classList.contains('show')) {
            setTimeout(() => searchInput.focus(), 50);
        }
    }
    
    // Close dropdowns when clicking outside
    document.addEventListener('click', (e) => {
        if (!e.target.closest('#fromCurrencyWrapper') && !e.target.closest('#toCurrencyWrapper')) {
            fromCurrencyDropdown.classList.remove('show');
            toCurrencyDropdown.classList.remove('show');
        }
    });

    fromCurrencyBtn.addEventListener('click', () => toggleDropdown(fromCurrencyDropdown));
    toCurrencyBtn.addEventListener('click', () => toggleDropdown(toCurrencyDropdown));

    // Dropdown options filtering (search)
    function filterOptions(searchInput, optionsList) {
        const query = searchInput.value.toLowerCase().trim();
        const options = optionsList.querySelectorAll('.currency-option');
        options.forEach(opt => {
            const code = opt.getAttribute('data-code').toLowerCase();
            const name = opt.getAttribute('data-name').toLowerCase();
            if (code.includes(query) || name.includes(query)) {
                opt.style.display = 'flex';
            } else {
                opt.style.display = 'none';
            }
        });
    }

    fromSearchInput.addEventListener('input', () => filterOptions(fromSearchInput, fromOptionsList));
    toSearchInput.addEventListener('input', () => filterOptions(toSearchInput, toOptionsList));

    // Handle Option Selection
    function selectCurrency(wrapperId, code, flag, name) {
        const isFrom = (wrapperId === 'fromCurrencyWrapper');
        
        if (isFrom) {
            currentFrom = code;
            document.getElementById('fromFlag').textContent = flag;
            document.getElementById('fromCode').textContent = code;
            fromCurrencyDropdown.classList.remove('show');
            fromSearchInput.value = '';
            filterOptions(fromSearchInput, fromOptionsList);
            
            // Mark selected
            fromOptionsList.querySelectorAll('.currency-option').forEach(opt => {
                opt.classList.toggle('selected', opt.getAttribute('data-code') === code);
            });
        } else {
            currentTo = code;
            document.getElementById('toFlag').textContent = flag;
            document.getElementById('toCode').textContent = code;
            toCurrencyDropdown.classList.remove('show');
            toSearchInput.value = '';
            filterOptions(toSearchInput, toOptionsList);
            
            // Mark selected
            toOptionsList.querySelectorAll('.currency-option').forEach(opt => {
                opt.classList.toggle('selected', opt.getAttribute('data-code') === code);
            });
        }

        updateFavoriteStarState();
        
        // Auto convert if result is already showing
        if (resultPanel.style.display === 'block') {
            performConversion(true);
        }
        
        // Refresh history chart
        loadHistoricalChart(currentFrom, currentTo, activePeriod);
        loadCurrencyDetails(isFrom ? currentFrom : currentTo);
    }

    // Attach click handlers to all currency option items
    document.querySelectorAll('.currency-option').forEach(opt => {
        opt.addEventListener('click', function() {
            const code = this.getAttribute('data-code');
            const flag = this.getAttribute('data-flag');
            const name = this.getAttribute('data-name');
            const wrapperId = this.closest('.currency-selector-wrapper').id;
            selectCurrency(wrapperId, code, flag, name);
        });
    });

    // --- Swap Currencies Action ---
    
    swapCurrenciesBtn.addEventListener('click', () => {
        // Rotate swap button using GSAP
        gsap.to(swapCurrenciesBtn.querySelector('i'), {
            rotation: "+=180",
            duration: 0.4,
            ease: "power2.out"
        });

        // Swap state variables
        const tempFrom = currentFrom;
        const tempTo = currentTo;
        
        const fromOpt = fromOptionsList.querySelector(`.currency-option[data-code="${tempTo}"]`);
        const toOpt = toOptionsList.querySelector(`.currency-option[data-code="${tempFrom}"]`);
        
        if (fromOpt && toOpt) {
            selectCurrency('fromCurrencyWrapper', tempTo, fromOpt.getAttribute('data-flag'), fromOpt.getAttribute('data-name'));
            selectCurrency('toCurrencyWrapper', tempFrom, toOpt.getAttribute('data-flag'), toOpt.getAttribute('data-name'));
        }
    });

    // --- Currency Details Panel ---
    
    function loadCurrencyDetails(code) {
        currencyDetailsContent.innerHTML = `<div class="text-center py-4"><i class="fa-solid fa-spinner fa-spin text-success fs-3"></i></div>`;
        
        fetch(`/api/currencies/`)
            .then(res => res.json())
            .then(data => {
                const currency = data.find(c => c.code === code);
                if (currency) {
                    currencyDetailsContent.innerHTML = `
                        <div class="text-center mb-3">
                            <span class="display-3 d-block mb-1">${currency.flag}</span>
                            <h4 class="fw-bold mb-0">${currency.name}</h4>
                            <span class="badge bg-secondary rounded-pill px-3 py-2 mt-1">${currency.code}</span>
                        </div>
                        <div class="currency-info-box">
                            <div class="currency-info-label">Symbol</div>
                            <div class="currency-info-value fs-4">${currency.symbol}</div>
                        </div>
                        <div class="currency-info-box">
                            <div class="currency-info-label">Country / Jurisdiction</div>
                            <div class="currency-info-value">${currency.country}</div>
                        </div>
                        <div class="currency-info-box">
                            <div class="currency-info-label">Central Bank</div>
                            <div class="currency-info-value text-wrap">${currency.central_bank}</div>
                        </div>
                        <div class="currency-info-box border-start border-success border-4 bg-opacity-10 bg-success">
                            <div class="currency-info-label text-success">Did You Know?</div>
                            <div class="currency-info-value fw-normal small mt-1 text-muted" style="line-height: 1.4;">${currency.facts}</div>
                        </div>
                    `;
                    
                    // Animate details entry
                    gsap.from("#currencyDetailsCard .currency-info-box", {
                        opacity: 0,
                        x: 20,
                        duration: 0.4,
                        stagger: 0.1,
                        ease: "power2.out"
                    });
                }
            })
            .catch(() => {
                currencyDetailsContent.innerHTML = `<div class="text-danger small text-center">Failed to load details.</div>`;
            });
    }

    // --- Currency Conversion Logic ---

    function performConversion(silent = false) {
        if (conversionRunning) return;
        conversionRunning = true;
        
        const amount = parseFloat(amountInput.value);
        if (isNaN(amount) || amount <= 0) {
            alert("Please enter a valid amount.");
            conversionRunning = false;
            return;
        }

        if (!silent) {
            // Apply animation pulse on button
            gsap.to("#convertBtn", { scale: 0.95, duration: 0.1, yoyo: true, repeat: 1 });
            
            // Show Skeleton Loader if not silent
            resultPanel.style.display = 'block';
            resultValueDisplay.innerHTML = `<span class="skeleton-loader d-inline-block" style="width: 150px; height: 35px;"></span>`;
            rateInfoDisplay.innerHTML = `<span class="skeleton-loader d-inline-block" style="width: 180px; height: 16px;"></span>`;
            inverseRateInfoDisplay.innerHTML = `<span class="skeleton-loader d-inline-block" style="width: 140px; height: 14px;"></span>`;
            lastUpdatedDisplay.innerHTML = `<span class="skeleton-loader d-inline-block" style="width: 100px; height: 12px;"></span>`;
        }

        fetch('/api/convert/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': CSRF_TOKEN
            },
            body: JSON.stringify({
                from_currency: currentFrom,
                to_currency: currentTo,
                amount: amount
            })
        })
        .then(res => {
            if (!res.ok) throw new Error("Conversion failed");
            return res.json();
        })
        .then(data => {
            // Update UI fields
            resultPanel.style.display = 'block';
            resultValueDisplay.textContent = `${data.converted_amount.toLocaleString(undefined, {minimumFractionDigits: 2, maximumFractionDigits: 2})} ${data.to_currency}`;
            
            rateInfoDisplay.textContent = `1 ${data.from_currency} = ${data.rate.toLocaleString(undefined, {minimumFractionDigits: 4, maximumFractionDigits: 6})} ${data.to_currency}`;
            inverseRateInfoDisplay.textContent = `1 ${data.to_currency} = ${data.inverse_rate.toLocaleString(undefined, {minimumFractionDigits: 4, maximumFractionDigits: 6})} ${data.from_currency}`;
            
            // Percentage difference badge
            const pct = data.percentage_diff;
            resultPercentageBadge.textContent = `${pct >= 0 ? '+' : ''}${pct.toFixed(2)}%`;
            resultPercentageBadge.className = `result-badge ${pct >= 0 ? 'badge-positive' : 'badge-negative'}`;

            // Update timestamp
            const date = new Date(data.last_updated);
            lastUpdatedDisplay.textContent = `Rates updated: ${date.toLocaleTimeString([], {hour: '2-digit', minute:'2-digit', second:'2-digit'})}`;
            
            // Track last converted time for the 60s auto refresh counter
            lastConvertTime = new Date();
            updateTimeTicker();
            
            // Add entry to HTML history lists if user is logged in
            if (IS_AUTHENTICATED && !silent) {
                refreshHistoryList(data);
            }
            
            // Trigger animation on result panel entry
            if (!silent) {
                gsap.from("#resultPanel > div, #resultPanel .result-rates-info div", {
                    opacity: 0,
                    y: 15,
                    duration: 0.4,
                    stagger: 0.08,
                    ease: "power2.out"
                });
            }
        })
        .catch(err => {
            console.error(err);
            resultValueDisplay.textContent = "Error";
            rateInfoDisplay.textContent = "Unable to fetch exchange rates. Check connection.";
            inverseRateInfoDisplay.textContent = "";
        })
        .finally(() => {
            conversionRunning = false;
        });
    }

    converterForm.addEventListener('submit', (e) => {
        e.preventDefault();
        performConversion();
    });

    // Helper to dynamically update the recent conversion UI list
    function refreshHistoryList(conversion) {
        const container = document.getElementById('historyListContainer');
        if (!container) return;

        // Remove empty state if present
        const emptyState = container.querySelector('.text-center');
        if (emptyState) emptyState.remove();

        const date = new Date(conversion.last_updated);
        const dateStr = date.toLocaleDateString([], { month: 'short', day: '2-digit' }) + ', ' + date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
        
        const itemHtml = `
            <div class="p-3 border rounded-4 border-secondary-subtle" style="background: rgba(255,255,255,0.02); opacity: 0; transform: translateY(-10px);">
                <div class="d-flex justify-content-between small text-muted mb-1">
                    <span>${dateStr}</span>
                    <span>Rate: ${conversion.rate.toFixed(4)}</span>
                </div>
                <div class="fw-bold text-truncate">
                    ${conversion.amount} ${conversion.from_currency} → ${conversion.converted_amount.toFixed(2)} ${conversion.to_currency}
                </div>
            </div>
        `;
        
        container.insertAdjacentHTML('afterbegin', itemHtml);
        const newItem = container.firstChild;
        
        gsap.to(newItem, {
            opacity: 1,
            y: 0,
            duration: 0.4,
            ease: "power2.out"
        });
        
        // Keep list to top 10
        if (container.children.length > 10) {
            container.removeChild(container.lastChild);
        }
    }

    // --- Time Ticker for Auto Refresh (60 seconds) ---
    
    function updateTimeTicker() {
        if (!lastConvertTime) return;
        
        const secondsElapsed = Math.floor((new Date() - lastConvertTime) / 1000);
        if (secondsElapsed < 10) {
            autoUpdateStatus.innerHTML = `<i class="fa-solid fa-arrows-spin fa-spin text-success me-1"></i>Updated just now`;
        } else {
            autoUpdateStatus.innerHTML = `<i class="fa-solid fa-clock text-secondary me-1"></i>Updated ${secondsElapsed}s ago`;
        }
        
        if (secondsElapsed >= 60) {
            performConversion(true); // background refresh
        }
    }

    // Start background auto update timer
    clearInterval(autoUpdateInterval);
    autoUpdateInterval = setInterval(updateTimeTicker, 1000);

    // --- Chart.js Integration ---

    function loadHistoricalChart(from, to, period) {
        const theme = document.documentElement.getAttribute('data-theme');
        const gridColor = theme === 'dark' ? 'rgba(255, 255, 255, 0.05)' : 'rgba(0, 0, 0, 0.05)';
        const labelColor = theme === 'dark' ? '#94a3b8' : '#64748b';
        const strokeColor = theme === 'dark' ? '#10b981' : '#0066ff';
        const fillColor = theme === 'dark' ? 'rgba(16, 185, 129, 0.04)' : 'rgba(0, 102, 255, 0.03)';
        
        fetch(`/api/rates/history/?from_currency=${from}&to_currency=${to}&period=${period}`)
            .then(res => res.json())
            .then(resData => {
                const ctx = document.getElementById('historicalChart').getContext('2d');
                
                if (historicalChartInstance) {
                    historicalChartInstance.destroy();
                }
                
                historicalChartInstance = new Chart(ctx, {
                    type: 'line',
                    data: {
                        labels: resData.labels,
                        datasets: [{
                            label: `${from} to ${to}`,
                            data: resData.data,
                            borderColor: strokeColor,
                            backgroundColor: fillColor,
                            borderWidth: 2.5,
                            fill: true,
                            tension: 0.35,
                            pointRadius: period === '7d' ? 4 : 0,
                            pointHoverRadius: 6,
                            pointHoverBackgroundColor: strokeColor,
                            pointHoverBorderColor: '#ffffff',
                            pointHoverBorderWidth: 2
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                            legend: {
                                display: false
                            },
                            tooltip: {
                                mode: 'index',
                                intersect: false,
                                backgroundColor: theme === 'dark' ? '#1f2937' : '#ffffff',
                                titleColor: theme === 'dark' ? '#f8fafc' : '#1e293b',
                                bodyColor: theme === 'dark' ? '#f8fafc' : '#1e293b',
                                borderColor: theme === 'dark' ? 'rgba(255,255,255,0.1)' : 'rgba(0,0,0,0.1)',
                                borderWidth: 1,
                                padding: 12,
                                displayColors: false,
                                callbacks: {
                                    label: function(context) {
                                        return `1 ${from} = ${context.parsed.y.toFixed(5)} ${to}`;
                                    }
                                }
                            }
                        },
                        scales: {
                            x: {
                                grid: {
                                    display: false
                                },
                                ticks: {
                                    color: labelColor,
                                    maxTicksLimit: 8,
                                    font: {
                                        family: 'Outfit'
                                    }
                                }
                            },
                            y: {
                                grid: {
                                    color: gridColor
                                },
                                ticks: {
                                    color: labelColor,
                                    font: {
                                        family: 'Outfit'
                                    }
                                }
                            }
                        }
                    }
                });
            })
            .catch(err => {
                console.error("Failed to render historical chart", err);
            });
    }

    // Attach event listeners to timeframe buttons
    chartTabs.querySelectorAll('.chart-tab-btn').forEach(btn => {
        btn.addEventListener('click', function() {
            chartTabs.querySelector('.chart-tab-btn.active').classList.remove('active');
            this.classList.add('active');
            activePeriod = this.getAttribute('data-period');
            loadHistoricalChart(currentFrom, currentTo, activePeriod);
        });
    });

    // Re-draw chart on theme change
    window.addEventListener('themechanged', (e) => {
        if (historicalChartInstance) {
            loadHistoricalChart(currentFrom, currentTo, activePeriod);
        }
    });

    // --- Popular Rates Section ---

    function loadPopularRates() {
        fetch('/api/rates/popular/')
            .then(res => res.json())
            .then(data => {
                popularConversionsGrid.innerHTML = '';
                
                data.forEach(item => {
                    const positive = item.percentage_diff >= 0;
                    const changeColorClass = positive ? 'text-success' : 'text-danger';
                    const iconClass = positive ? 'fa-arrow-trend-up' : 'fa-arrow-trend-down';
                    
                    const cardHtml = `
                        <div class="col-md-6 col-lg-3">
                            <div class="popular-conversion-card" data-from="${item.from_currency}" data-to="${item.to_currency}">
                                <div>
                                    <div class="popular-pair-flags">
                                        <span class="fs-5 me-1">${item.from_info.flag}</span>
                                        <span class="fs-5 me-2">${item.to_info.flag}</span>
                                        <span class="popular-pair-names text-muted small">${item.from_currency}/${item.to_currency}</span>
                                    </div>
                                    <div class="popular-pair-rate mt-2 text-start">${item.rate.toLocaleString(undefined, {maximumFractionDigits: 4})}</div>
                                </div>
                                <div class="text-end">
                                    <div class="popular-pair-change ${changeColorClass}">
                                        <i class="fa-solid ${iconClass} me-1"></i>${positive ? '+' : ''}${item.percentage_diff.toFixed(2)}%
                                    </div>
                                </div>
                            </div>
                        </div>
                    `;
                    popularConversionsGrid.insertAdjacentHTML('beforeend', cardHtml);
                });
                
                // Attach click events to popular rate cards
                document.querySelectorAll('.popular-conversion-card').forEach(card => {
                    card.addEventListener('click', function() {
                        const from = this.getAttribute('data-from');
                        const to = this.getAttribute('data-to');
                        
                        const fromOpt = fromOptionsList.querySelector(`.currency-option[data-code="${from}"]`);
                        const toOpt = toOptionsList.querySelector(`.currency-option[data-code="${to}"]`);
                        
                        if (fromOpt && toOpt) {
                            selectCurrency('fromCurrencyWrapper', from, fromOpt.getAttribute('data-flag'), fromOpt.getAttribute('data-name'));
                            selectCurrency('toCurrencyWrapper', to, toOpt.getAttribute('data-flag'), toOpt.getAttribute('data-name'));
                            performConversion();
                        }
                    });
                });
            })
            .catch(() => {
                popularConversionsGrid.innerHTML = `<div class="col-12 text-center text-danger">Failed to load popular conversions.</div>`;
            });
    }

    // --- Favorites Logic (Authenticated Users Only) ---

    function updateFavoriteStarState() {
        if (!IS_AUTHENTICATED || !toggleFavoriteBtn) return;
        
        const favs = getLocalFavoritesList();
        const exists = favs.some(f => f.from === currentFrom && f.to === currentTo);
        
        const icon = toggleFavoriteBtn.querySelector('i');
        if (exists) {
            icon.className = 'fa-solid fa-star text-warning';
            toggleFavoriteBtn.classList.add('active');
        } else {
            icon.className = 'fa-regular fa-star';
            toggleFavoriteBtn.classList.remove('active');
        }
    }

    function getLocalFavoritesList() {
        const list = [];
        if (!favoritesContainer) return list;
        
        favoritesContainer.querySelectorAll('.favorite-pair-card').forEach(card => {
            list.push({
                from: card.getAttribute('data-from'),
                to: card.getAttribute('data-to')
            });
        });
        return list;
    }

    if (IS_AUTHENTICATED && toggleFavoriteBtn) {
        toggleFavoriteBtn.addEventListener('click', () => {
            const favs = getLocalFavoritesList();
            const exists = favs.some(f => f.from === currentFrom && f.to === currentTo);
            
            if (exists) {
                // Delete
                fetch(`/api/favorites/remove/`, {
                    method: 'DELETE',
                    headers: {
                        'Content-Type': 'application/json',
                        'X-CSRFToken': CSRF_TOKEN
                    },
                    body: JSON.stringify({ from_currency: currentFrom, to_currency: currentTo })
                })
                .then(res => res.json())
                .then(() => {
                    // Remove from DOM
                    const card = favoritesContainer.querySelector(`.favorite-pair-card[data-from="${currentFrom}"][data-to="${currentTo}"]`);
                    if (card) card.remove();
                    
                    // Show empty msg if last one removed
                    if (favoritesContainer.children.length === 0) {
                        favoritesContainer.innerHTML = `
                            <div class="text-center text-muted py-4" id="emptyFavoritesMsg">
                                <p class="mb-0 small">No favorites saved yet.</p>
                                <p class="mb-0 small text-secondary">Click the Star icon after converting to save.</p>
                            </div>
                        `;
                    }
                    
                    updateFavoriteStarState();
                });
            } else {
                // Create
                fetch(`/api/favorites/`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'X-CSRFToken': CSRF_TOKEN
                    },
                    body: JSON.stringify({ from_currency: currentFrom, to_currency: currentTo })
                })
                .then(res => res.json())
                .then(data => {
                    // Remove empty message if present
                    const emptyMsg = document.getElementById('emptyFavoritesMsg');
                    if (emptyMsg) emptyMsg.remove();
                    
                    // Add card to DOM
                    const cardHtml = `
                        <div class="favorite-pair-card d-flex align-items-center justify-content-between p-3 border rounded-4 cursor-pointer" 
                             data-from="${data.from_currency}" data-to="${data.to_currency}">
                            <div class="d-flex align-items-center">
                                <span class="fs-4 me-2">${data.from_currency_info.flag}</span>
                                <span class="fs-4 me-3">${data.to_currency_info.flag}</span>
                                <span class="fw-bold">${data.from_currency} → ${data.to_currency}</span>
                            </div>
                            <button class="favorite-remove-btn" data-from="${data.from_currency}" data-to="${data.to_currency}">
                                <i class="fa-solid fa-xmark"></i>
                            </button>
                        </div>
                    `;
                    favoritesContainer.insertAdjacentHTML('beforeend', cardHtml);
                    
                    // Attach click handler
                    const newCard = favoritesContainer.lastChild;
                    newCard.addEventListener('click', function(e) {
                        if (e.target.closest('.favorite-remove-btn')) return;
                        loadFavorite(this.getAttribute('data-from'), this.getAttribute('data-to'));
                    });
                    
                    // Attach delete handler
                    newCard.querySelector('.favorite-remove-btn').addEventListener('click', function(e) {
                        e.stopPropagation();
                        const from = this.getAttribute('data-from');
                        const to = this.getAttribute('data-to');
                        removeFavoriteItem(this.closest('.favorite-pair-card'), from, to);
                    });
                    
                    updateFavoriteStarState();
                });
            }
        });
        
        // Attach click handlers to initial favorites cards loaded by template
        document.querySelectorAll('.favorite-pair-card').forEach(card => {
            card.addEventListener('click', function(e) {
                if (e.target.closest('.favorite-remove-btn')) return;
                loadFavorite(this.getAttribute('data-from'), this.getAttribute('data-to'));
            });
            
            card.querySelector('.favorite-remove-btn').addEventListener('click', function(e) {
                e.stopPropagation();
                const from = this.getAttribute('data-from');
                const to = this.getAttribute('data-to');
                removeFavoriteItem(this.closest('.favorite-pair-card'), from, to);
            });
        });
    }

    function removeFavoriteItem(cardElement, from, to) {
        fetch(`/api/favorites/remove/`, {
            method: 'DELETE',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': CSRF_TOKEN
            },
            body: JSON.stringify({ from_currency: from, to_currency: to })
        })
        .then(res => res.json())
        .then(() => {
            cardElement.remove();
            
            if (favoritesContainer.querySelectorAll('.favorite-pair-card').length === 0) {
                favoritesContainer.innerHTML = `
                    <div class="text-center text-muted py-4" id="emptyFavoritesMsg">
                        <p class="mb-0 small">No favorites saved yet.</p>
                        <p class="mb-0 small text-secondary">Click the Star icon after converting to save.</p>
                    </div>
                `;
            }
            updateFavoriteStarState();
        });
    }

    function loadFavorite(from, to) {
        const fromOpt = fromOptionsList.querySelector(`.currency-option[data-code="${from}"]`);
        const toOpt = toOptionsList.querySelector(`.currency-option[data-code="${to}"]`);
        
        if (fromOpt && toOpt) {
            selectCurrency('fromCurrencyWrapper', from, fromOpt.getAttribute('data-flag'), fromOpt.getAttribute('data-name'));
            selectCurrency('toCurrencyWrapper', to, toOpt.getAttribute('data-flag'), toOpt.getAttribute('data-name'));
            performConversion();
        }
    }

    // --- Initialize Page State ---

    loadPopularRates();
    loadCurrencyDetails(currentFrom);
    updateFavoriteStarState();
    loadHistoricalChart(currentFrom, currentTo, activePeriod);
    
    // Automatically trigger initial conversion
    performConversion(true);

    // Initial GSAP entry animations for dashboard components
    gsap.from("#converterCard", { opacity: 0, y: 30, duration: 0.6, ease: "power2.out" });
    gsap.from("#historyCard", { opacity: 0, y: 30, duration: 0.6, delay: 0.15, ease: "power2.out" });
    gsap.from(".col-lg-4 > .glass-card", { opacity: 0, x: 30, duration: 0.6, stagger: 0.15, ease: "power2.out" });
});
