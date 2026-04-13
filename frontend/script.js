const API_BASE = '';  // Empty string for relative URLs

let currentPrice = 98.0;

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    console.log('DOM loaded, initializing...');
    loadCurrentPrice();
    setupEventListeners();
    loadAllData();
    setInterval(loadAllData, 5000);
});

function setupEventListeners() {
    const fuelForm = document.getElementById('fuelForm');
    const paymentForm = document.getElementById('paymentForm');
    const litersInput = document.getElementById('liters');

    if (fuelForm) fuelForm.addEventListener('submit', recordFuel);
    if (paymentForm) paymentForm.addEventListener('submit', recordPayment);
    if (litersInput) litersInput.addEventListener('input', calculateExpectedAmount);
}

async function loadCurrentPrice() {
    try {
        const response = await fetch(`${API_BASE}/price/`);
        if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);

        const data = await response.json();
        currentPrice = data.price_per_liter;

        const priceDisplay = document.getElementById('currentPrice');
        if (priceDisplay) priceDisplay.innerHTML = `₹${currentPrice.toFixed(2)}`;

        const priceInput = document.getElementById('pricePerLiter');
        if (priceInput) priceInput.value = currentPrice;

        calculateExpectedAmount();
    } catch (error) {
        console.error('Error loading price:', error);
        currentPrice = 98.0;
        const priceDisplay = document.getElementById('currentPrice');
        if (priceDisplay) priceDisplay.innerHTML = `₹${currentPrice.toFixed(2)}`;

        const priceInput = document.getElementById('pricePerLiter');
        if (priceInput) priceInput.value = currentPrice;
    }
}

function calculateExpectedAmount() {
    const litersInput = document.getElementById('liters');
    const priceInput = document.getElementById('pricePerLiter');
    const expectedAmountSpan = document.getElementById('expectedAmount');

    if (!litersInput || !priceInput || !expectedAmountSpan) return;

    const liters = parseFloat(litersInput.value);
    const price = parseFloat(priceInput.value);

    if (liters && !isNaN(liters) && liters > 0) {
        let amount;
        if (price && !isNaN(price) && price > 0) {
            amount = liters * price;
        } else {
            amount = liters * currentPrice;
            priceInput.value = currentPrice;
        }
        expectedAmountSpan.value = `₹${amount.toFixed(2)}`;
    } else {
        expectedAmountSpan.value = '';
    }
}

async function recordFuel(e) {
    e.preventDefault();

    const pumpId = document.getElementById('fuelPumpId').value;
    const liters = parseFloat(document.getElementById('liters').value);
    let pricePerLiter = parseFloat(document.getElementById('pricePerLiter').value);

    if (!pricePerLiter || isNaN(pricePerLiter) || pricePerLiter <= 0) {
        pricePerLiter = currentPrice;
    }

    if (!liters || isNaN(liters) || liters <= 0) {
        alert('Please enter valid liters');
        return;
    }

    const fuelData = {
        pump_id: pumpId,
        liters: liters,
        price_per_liter: pricePerLiter
    };

    try {
        const response = await fetch(`${API_BASE}/fuels/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(fuelData)
        });

        if (response.ok) {
            alert(`Fuel record added: ${liters}L @ ₹${pricePerLiter}/L = ₹${(liters * pricePerLiter).toFixed(2)}`);
            document.getElementById('fuelForm').reset();
            document.getElementById('pricePerLiter').value = currentPrice;
            loadAllData();
        } else {
            const error = await response.json();
            alert('Error adding fuel record: ' + (error.detail || 'Unknown error'));
        }
    } catch (error) {
        console.error('Error:', error);
        alert('Error adding fuel record');
    }
}

async function recordPayment(e) {
    e.preventDefault();

    const pumpId = document.getElementById('paymentPumpId').value;
    const amount = parseFloat(document.getElementById('amount').value);

    if (!amount || isNaN(amount) || amount <= 0) {
        alert('Please enter valid amount');
        return;
    }

    const paymentData = {
        pump_id: pumpId,
        amount: amount
    };

    try {
        const response = await fetch(`${API_BASE}/payments/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(paymentData)
        });

        if (response.ok) {
            alert(`Payment recorded: ₹${amount} at ${pumpId}`);
            document.getElementById('paymentForm').reset();
            loadAllData();
        } else {
            const error = await response.json();
            alert('Error adding payment record: ' + (error.detail || 'Unknown error'));
        }
    } catch (error) {
        console.error('Error:', error);
        alert('Error adding payment record');
    }
}

async function deleteFuel(id) {
    if (confirm('Are you sure you want to delete this fuel record? This action cannot be undone.')) {
        try {
            const response = await fetch(`${API_BASE}/fuels/${id}`, {
                method: 'DELETE'
            });

            if (response.ok) {
                alert('Fuel record deleted successfully');
                loadAllData();
            } else {
                alert('Error deleting fuel record');
            }
        } catch (error) {
            console.error('Error:', error);
            alert('Error deleting fuel record');
        }
    }
}

async function deletePayment(id) {
    if (confirm('Are you sure you want to delete this payment record? This action cannot be undone.')) {
        try {
            const response = await fetch(`${API_BASE}/payments/${id}`, {
                method: 'DELETE'
            });

            if (response.ok) {
                alert('Payment record deleted successfully');
                loadAllData();
            } else {
                alert('Error deleting payment record');
            }
        } catch (error) {
            console.error('Error:', error);
            alert('Error deleting payment record');
        }
    }
}

async function deleteMatch(id) {
    if (confirm('Are you sure you want to delete this match record? The fuel and payment will become unmatched.')) {
        try {
            const response = await fetch(`${API_BASE}/matches/${id}`, {
                method: 'DELETE'
            });

            if (response.ok) {
                alert('Match record deleted successfully');
                loadAllData();
            } else {
                alert('Error deleting match record');
            }
        } catch (error) {
            console.error('Error:', error);
            alert('Error deleting match record');
        }
    }
}

// FIXED: Removed loadReconciliationHistory() since we replaced with settlement
async function loadAllData() {
    await Promise.all([
        loadFuels(),
        loadPayments(),
        loadMatches(),
        loadUnmatched(),
        loadReconciliation(),
        loadStatistics(),
        loadSettlement()  // Settlement instead of history
    ]);
}

async function loadFuels() {
    try {
        const response = await fetch(`${API_BASE}/fuels/`);
        const fuels = await response.json();
        const tbody = document.querySelector('#fuelsTable tbody');

        if (!fuels || fuels.length === 0) {
            tbody.innerHTML = '<tr><td colspan="8" style="text-align: center;">No fuel records found</td></tr>';
            return;
        }

        tbody.innerHTML = fuels.map(fuel => `
            <tr>
                <td>${fuel.id}</td>
                <td>${fuel.pump_id}</td>
                <td>${fuel.liters} L</td>
                <td>₹${fuel.price_per_liter}</td>
                <td>₹${fuel.amount}</td>
                <td>${new Date(fuel.timestamp).toLocaleString()}</td>
                <td><span class="status-badge ${fuel.matched ? 'status-matched' : 'status-unmatched'}">${fuel.matched ? '✓ Matched' : '✗ Unmatched'}</span></td>
                <td><button onclick="deleteFuel(${fuel.id})" class="btn-delete">🗑️ Delete</button></td>
            </tr>
        `).join('');
    } catch (error) {
        console.error('Error loading fuels:', error);
    }
}

async function loadPayments() {
    try {
        const response = await fetch(`${API_BASE}/payments/`);
        const payments = await response.json();
        const tbody = document.querySelector('#paymentsTable tbody');

        if (!payments || payments.length === 0) {
            tbody.innerHTML = '<tr><td colspan="6" style="text-align: center;">No payment records found</td></tr>';
            return;
        }

        tbody.innerHTML = payments.map(payment => `
            <tr>
                <td>${payment.id}</td>
                <td>${payment.pump_id}</td>
                <td>₹${payment.amount}</td>
                <td>${new Date(payment.timestamp).toLocaleString()}</td>
                <td><span class="status-badge ${payment.matched ? 'status-matched' : 'status-unmatched'}">${payment.matched ? '✓ Matched' : '✗ Unmatched'}</span></td>
                <td><button onclick="deletePayment(${payment.id})" class="btn-delete">🗑️ Delete</button></td>
            </tr>
        `).join('');
    } catch (error) {
        console.error('Error loading payments:', error);
    }
}

async function loadMatches() {
    try {
        const response = await fetch(`${API_BASE}/matches/`);
        const matches = await response.json();
        const tbody = document.querySelector('#matchesTable tbody');

        if (!matches || matches.length === 0) {
            tbody.innerHTML = '<tr><td colspan="6" style="text-align: center;">No matches found</td></tr>';
            return;
        }

        tbody.innerHTML = matches.map(match => `
            <tr>
                <td>${match.id}</td>
                <td>${match.fuel_id}</td>
                <td>${match.payment_id}</td>
                <td>${match.confidence_score.toFixed(1)}%</td>
                <td>${new Date(match.timestamp).toLocaleString()}</td>
                <td><button onclick="deleteMatch(${match.id})" class="btn-delete">🗑️ Delete</button></td>
            </tr>
        `).join('');
    } catch (error) {
        console.error('Error loading matches:', error);
    }
}

async function loadUnmatched() {
    try {
        const response = await fetch(`${API_BASE}/unmatched/`);
        const data = await response.json();

        const fuelsTbody = document.querySelector('#unmatchedFuelsTable tbody');
        if (!data.unmatched_fuels || data.unmatched_fuels.length === 0) {
            fuelsTbody.innerHTML = '<tr><td colspan="5" style="text-align: center;">No unmatched fuels</td></tr>';
        } else {
            fuelsTbody.innerHTML = data.unmatched_fuels.map(fuel => `
                <tr>
                    <td>${fuel.id}</td>
                    <td>${fuel.pump_id}</td>
                    <td>${fuel.liters} L</td>
                    <td>₹${fuel.amount}</td>
                    <td>${new Date(fuel.timestamp).toLocaleString()}</td>
                </tr>
            `).join('');
        }

        const paymentsTbody = document.querySelector('#unmatchedPaymentsTable tbody');
        if (!data.unmatched_payments || data.unmatched_payments.length === 0) {
            paymentsTbody.innerHTML = '<tr><td colspan="4" style="text-align: center;">No unmatched payments</td></tr>';
        } else {
            paymentsTbody.innerHTML = data.unmatched_payments.map(payment => `
                <tr>
                    <td>${payment.id}</td>
                    <td>${payment.pump_id}</td>
                    <td>₹${payment.amount}</td>
                    <td>${new Date(payment.timestamp).toLocaleString()}</td>
                </tr>
            `).join('');
        }
    } catch (error) {
        console.error('Error loading unmatched:', error);
    }
}

async function loadReconciliation() {
    try {
        const response = await fetch(`${API_BASE}/reconciliation/`);
        const reports = await response.json();
        const tbody = document.querySelector('#reconciliationTable tbody');

        tbody.innerHTML = reports.map(report => `
            <tr>
                <td>${report.pump_id}</td>
                <td>₹${report.total_fuel_amount}</td>
                <td>₹${report.total_payment_amount}</td>
                <td class="${report.difference !== 0 ? 'negative' : ''}">${report.difference_text || `₹${Math.abs(report.difference)} ${report.difference > 0 ? '(To Collect)' : '(Overpaid)'}`}</td>
                <td><span class="status-badge ${report.status === 'Balanced' ? 'status-balanced' : 'status-mismatch'}">${report.status}</span></td>
            </tr>
        `).join('');
    } catch (error) {
        console.error('Error loading reconciliation:', error);
    }
}

async function loadStatistics() {
    try {
        const response = await fetch(`${API_BASE}/statistics/`);
        const stats = await response.json();
        const statsGrid = document.getElementById('statsGrid');

        statsGrid.innerHTML = `
            <div class="stat-card">
                <h3>⛽ Total Fuel Records</h3>
                <div class="stat-value">${stats.total_fuels}</div>
            </div>
            <div class="stat-card">
                <h3>💰 Total Payments</h3>
                <div class="stat-value">${stats.total_payments}</div>
            </div>
            <div class="stat-card">
                <h3>✅ Total Matches</h3>
                <div class="stat-value">${stats.total_matches}</div>
            </div>
            <div class="stat-card">
                <h3>✓ Matched Fuels</h3>
                <div class="stat-value">${stats.matched_fuels}</div>
            </div>
            <div class="stat-card">
                <h3>✓ Matched Payments</h3>
                <div class="stat-value">${stats.matched_payments}</div>
            </div>
            <div class="stat-card">
                <h3>⚠️ Unmatched Fuels</h3>
                <div class="stat-value">${stats.unmatched_fuels}</div>
            </div>
        `;
    } catch (error) {
        console.error('Error loading statistics:', error);
    }
}

function switchTab(tabName) {
    document.querySelectorAll('.tab-content').forEach(tab => {
        tab.classList.remove('active');
    });

    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.remove('active');
    });

    const targetTab = document.getElementById(`${tabName}Tab`);
    if (targetTab) {
        targetTab.classList.add('active');
    }

    // Find the clicked button and add active class
    const buttons = document.querySelectorAll('.tab-btn');
    for (let btn of buttons) {
        if (btn.textContent.toLowerCase().includes(tabName.toLowerCase()) ||
            (tabName === 'settlement' && btn.textContent.includes('Settlement'))) {
            btn.classList.add('active');
            break;
        }
    }
}

function openPriceModal() {
    document.getElementById('priceModal').style.display = 'block';
    document.getElementById('newPrice').value = currentPrice;
}

function closePriceModal() {
    document.getElementById('priceModal').style.display = 'none';
}

async function updatePrice() {
    const newPrice = parseFloat(document.getElementById('newPrice').value);

    if (newPrice && newPrice > 0) {
        try {
            const response = await fetch(`${API_BASE}/price/`, {
                method: 'PUT',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ price_per_liter: newPrice })
            });

            if (response.ok) {
                alert(`Price updated to ₹${newPrice}/liter successfully!`);
                closePriceModal();
                await loadCurrentPrice();
                document.getElementById('newPrice').value = '';
            } else {
                alert('Error updating price');
            }
        } catch (error) {
            console.error('Error:', error);
            alert('Error updating price');
        }
    } else {
        alert('Please enter a valid price');
    }
}

async function manualMatch() {
    const fuelId = prompt('Enter Fuel ID:');
    const paymentId = prompt('Enter Payment ID:');

    if (fuelId && paymentId) {
        try {
            const response = await fetch(`${API_BASE}/match/force/${fuelId}/${paymentId}`, {
                method: 'POST'
            });

            if (response.ok) {
                alert('Manual match created successfully!');
                loadAllData();
            } else {
                alert('Error creating manual match');
            }
        } catch (error) {
            console.error('Error:', error);
            alert('Error creating manual match');
        }
    }
}

// Settlement Report Functions
async function loadSettlement() {
    try {
        const response = await fetch(`${API_BASE}/settlement/`);
        if (!response.ok) {
            console.error('Settlement API error:', response.status);
            return;
        }
        const data = await response.json();

        // Update overall status
        const overallStatusDiv = document.getElementById('overallStatus');
        if (overallStatusDiv) {
            overallStatusDiv.innerHTML = data.overall_status;
            overallStatusDiv.style.color = data.status_color === 'green' ? '#28a745' :
                (data.status_color === 'orange' ? '#ffc107' : '#dc3545');
            overallStatusDiv.style.fontWeight = 'bold';
        }

        // Update totals
        const totalToCollect = document.getElementById('totalToCollect');
        const totalToPay = document.getElementById('totalToPay');
        if (totalToCollect) totalToCollect.innerHTML = `₹${data.total_to_collect}`;
        if (totalToPay) totalToPay.innerHTML = `₹${data.total_to_pay}`;

        // Load pump balances table
        loadPumpBalances(data.pump_balances);

        // Load settlement plan
        loadSettlementPlan(data.settlements);

    } catch (error) {
        console.error('Error loading settlement:', error);
        const settlementPlan = document.getElementById('settlementPlan');
        if (settlementPlan) {
            settlementPlan.innerHTML = '<div class="error">Error loading settlement data</div>';
        }
    }
}

function loadPumpBalances(balances) {
    const tbody = document.querySelector('#pumpBalancesTable tbody');
    if (!tbody) return;

    // Get fuel and payment data for detailed view
    Promise.all([
        fetch(`${API_BASE}/fuels/`).then(r => r.json()),
        fetch(`${API_BASE}/payments/`).then(r => r.json())
    ]).then(([fuels, payments]) => {

        const pumps = ["Pump 1", "Pump 2", "Pump 3"];
        const rows = pumps.map(pump => {
            const balance = balances[pump] || 0;

            // Calculate fuel and payment totals for this pump
            const fuelTotal = fuels.filter(f => f.pump_id === pump).reduce((sum, f) => sum + f.amount, 0);
            const paymentTotal = payments.filter(p => p.pump_id === pump).reduce((sum, p) => sum + p.amount, 0);

            let statusText, statusClass;
            if (balance > 0) {
                statusText = `Needs to collect ₹${balance}`;
                statusClass = "pump-status-owes";
            } else if (balance < 0) {
                statusText = `Overpaid by ₹${Math.abs(balance)}`;
                statusClass = "pump-status-owed";
            } else {
                statusText = "Balanced";
                statusClass = "pump-status-balanced";
            }

            const balanceClass = balance > 0 ? "balance-positive" : (balance < 0 ? "balance-negative" : "balance-zero");

            return `
                <tr>
                    <td><strong>${pump}</strong></td>
                    <td>₹${fuelTotal.toFixed(2)}</td>
                    <td>₹${paymentTotal.toFixed(2)}</td>
                    <td class="${balanceClass}">${balance > 0 ? `+₹${balance.toFixed(2)}` : (balance < 0 ? `-₹${Math.abs(balance).toFixed(2)}` : '₹0')}</td>
                    <td><span class="${statusClass}">${statusText}</span></td>
                </tr>
            `;
        }).join('');

        tbody.innerHTML = rows;
    }).catch(error => {
        console.error('Error loading pump balances:', error);
    });
}

function loadSettlementPlan(settlements) {
    const settlementDiv = document.getElementById('settlementPlan');
    if (!settlementDiv) return;

    if (!settlements || settlements.length === 0) {
        settlementDiv.innerHTML = `
            <div class="settlement-item">
                <div class="settlement-info">
                    <strong>✅ All pumps are balanced!</strong>
                    <div class="reason">No money transfers needed</div>
                </div>
            </div>
        `;
        return;
    }

    settlementDiv.innerHTML = settlements.map(settlement => `
        <div class="settlement-item">
            <div class="settlement-info">
                <strong>💰 Transfer Required</strong>
                <div class="amount">₹${settlement.amount}</div>
                <div class="reason">
                    ${settlement.from_pump} → ${settlement.to_pump}
                    <br>
                    <small>${settlement.reason}</small>
                </div>
            </div>
            <button onclick="markSettled('${settlement.from_pump}', '${settlement.to_pump}', ${settlement.amount})" 
                    class="btn btn-success" style="padding: 8px 16px; font-size: 14px;">
                ✓ Mark as Settled
            </button>
        </div>
    `).join('');
}

async function markSettled(fromPump, toPump, amount) {
    if (confirm(`Confirm that ₹${amount} has been transferred from ${fromPump} to ${toPump}?`)) {
        alert(`✓ Settlement marked: ${fromPump} paid ₹${amount} to ${toPump}`);
        refreshSettlement();
    }
}

async function markSettlementsCompleted() {
    if (confirm('Mark ALL settlements as completed? This will record all pending transfers.')) {
        alert('All settlements marked as completed!');
        refreshSettlement();
    }
}

function refreshSettlement() {
    loadSettlement();
}