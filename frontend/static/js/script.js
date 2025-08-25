// Utility functions
function showNotification(message, type = 'success') {
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    notification.textContent = message;
    
    const container = document.querySelector('.container');
    container.insertBefore(notification, container.firstChild);
    
    setTimeout(() => {
        notification.remove();
    }, 5000);
}

function validateForm(formId) {
    const form = document.getElementById(formId);
    const inputs = form.querySelectorAll('input[required], select[required], textarea[required]');
    let isValid = true;
    
    inputs.forEach(input => {
        if (!input.value.trim()) {
            input.style.borderColor = 'var(--error-color)';
            isValid = false;
        } else {
            input.style.borderColor = '';
        }
    });
    
    return isValid;
}

// Tab functionality
function initTabs() {
    const tabs = document.querySelectorAll('.tab');
    const tabContents = document.querySelectorAll('.tab-content');
    
    tabs.forEach(tab => {
        tab.addEventListener('click', () => {
            const tabId = tab.getAttribute('data-tab');
            
            tabs.forEach(t => t.classList.remove('active'));
            tabContents.forEach(tc => tc.classList.remove('active'));
            
            tab.classList.add('active');
            document.getElementById(tabId).classList.add('active');
        });
    });
}

// API functions
async function apiRequest(url, method = 'GET', data = null) {
    const options = {
        method,
        headers: {
            'Content-Type': 'application/json'
        }
    };
    
    if (data) {
        options.body = JSON.stringify(data);
    }
    
    try {
        const response = await fetch(url, options);
        if (!response.ok) {
            throw new Error(`HTTP error! Status: ${response.status}`);
        }
        return await response.json();
    } catch (error) {
        console.error('API request failed:', error);
        showNotification(`API request failed: ${error.message}`, 'error');
        throw error;
    }
}

// Admin functions
async function registerAdmin() {
    if (!validateForm('register-admin-form')) {
        return;
    }
    
    const name = document.getElementById('admin-name').value;
    
    try {
        const admin = await apiRequest('/admin/register', 'POST', { name });
        showNotification(`Admin registered successfully! UUID: ${admin.uuid}`);
        document.getElementById('admin-uuid').value = admin.uuid;
    } catch (error) {
        showNotification('Failed to register admin', 'error');
    }
}

async function loginAdmin() {
    const name = document.getElementById('admin-name').value;
    const uuid = document.getElementById('admin-uuid').value;
    
    if (!name || !uuid) {
        showNotification('Please enter admin name and UUID', 'error');
        return;
    }
    
    try {
        const admin = await apiRequest(`/admin/login?name=${name}&uuid=${uuid}`);
        window.location.href = `/dashboard/${admin.uuid}`;
    } catch (error) {
        showNotification('Invalid admin credentials', 'error');
    }
}

// User functions
async function addUser(adminUuid) {
    if (!validateForm('add-user-form')) {
        return;
    }
    
    const userData = {
        first_name: document.getElementById('user-first-name').value,
        last_name: document.getElementById('user-last-name').value,
        mobile: document.getElementById('user-mobile').value,
        location: document.getElementById('user-location').value
    };
    
    try {
        const user = await apiRequest(`/admin/${adminUuid}/user/add`, 'POST', userData);
        showNotification('User added successfully!');
        document.getElementById('add-user-form').reset();
        loadUsers(adminUuid);
    } catch (error) {
        showNotification('Failed to add user', 'error');
    }
}

async function loadUsers(adminUuid) {
    try {
        const users = await apiRequest(`/admin/${adminUuid}/user/list`);
        const tbody = document.querySelector('#users-table tbody');
        tbody.innerHTML = '';
        
        users.forEach(user => {
            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td>${user.first_name} ${user.last_name}</td>
                <td>${user.mobile}</td>
                <td>${user.location}</td>
                <td>${user.is_active ? 'Active' : 'Inactive'}</td>
                <td>
                    <a href="/admin/${adminUuid}/user/${user.id}/records" class="btn">Records</a>
                    ${user.is_active ? 
                        `<button class="btn btn-danger" onclick="toggleUserStatus('${adminUuid}', ${user.id}, false)">Disable</button>` :
                        `<button class="btn btn-success" onclick="toggleUserStatus('${adminUuid}', ${user.id}, true)">Enable</button>`
                    }
                </td>
            `;
            tbody.appendChild(tr);
        });
    } catch (error) {
        showNotification('Failed to load users', 'error');
    }
}

async function toggleUserStatus(adminUuid, userId, isActive) {
    try {
        const endpoint = isActive ? 'enable' : 'disable';
        await apiRequest(`/admin/${adminUuid}/user/${userId}/${endpoint}`, 'PUT');
        showNotification(`User ${isActive ? 'enabled' : 'disabled'} successfully!`);
        loadUsers(adminUuid);
    } catch (error) {
        showNotification(`Failed to ${isActive ? 'enable' : 'disable'} user`, 'error');
    }
}

async function addUserRecord(adminUuid, userId) {
    if (!validateForm('add-user-record-form')) {
        return;
    }
    
    const transactionType = document.getElementById('transaction-type').value;
    let recordData = {
        user_id: userId,
        transaction_type: transactionType
    };
    
    if (transactionType === 'debit') {
        recordData = {
            ...recordData,
            bags: parseInt(document.getElementById('bags').value),
            product_type: document.getElementById('product-type').value,
            kg: parseFloat(document.getElementById('kg').value),
            cut_weight: parseFloat(document.getElementById('cut-weight').value),
            amount_per_kg: parseFloat(document.getElementById('amount-per-kg').value)
        };
    } else {
        recordData = {
            ...recordData,
            credit_amount: parseFloat(document.getElementById('credit-amount').value),
            round_off: parseFloat(document.getElementById('round-off').value)
        };
    }
    
    try {
        await apiRequest(`/admin/${adminUuid}/user/${userId}/add_record`, 'POST', recordData);
        showNotification('Record added successfully!');
        document.getElementById('add-user-record-form').reset();
        loadUserRecords(adminUuid, userId);
    } catch (error) {
        showNotification('Failed to add record', 'error');
    }
}

async function loadUserRecords(adminUuid, userId) {
    try {
        const records = await apiRequest(`/admin/${adminUuid}/user/${userId}/record_details`);
        const tbody = document.querySelector('#user-records-table tbody');
        tbody.innerHTML = '';
        
        records.forEach(record => {
            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td>${record.transaction_type}</td>
                <td>${record.created_date}</td>
                <td>${record.net_amount || record.credit_amount || '-'}</td>
            `;
            tbody.appendChild(tr);
        });
        
        // Load calculation details
        const calculation = await apiRequest(`/admin/${adminUuid}/user/${userId}/calculate_record_details`);
        document.getElementById('total-debit').textContent = calculation.total_debit.toFixed(2);
        document.getElementById('total-credit').textContent = calculation.total_credit.toFixed(2);
        document.getElementById('sum-deficit').textContent = calculation.sum_deficit.toFixed(2);
    } catch (error) {
        showNotification('Failed to load user records', 'error');
    }
}

// Client functions
async function addClient(adminUuid) {
    if (!validateForm('add-client-form')) {
        return;
    }
    
    const clientData = {
        name: document.getElementById('client-name').value,
        username: document.getElementById('client-username').value,
        location: document.getElementById('client-location').value,
        phone_number: document.getElementById('client-phone').value
    };
    
    try {
        const client = await apiRequest(`/admin/${adminUuid}/client/add`, 'POST', clientData);
        showNotification('Client added successfully!');
        document.getElementById('add-client-form').reset();
        loadClients(adminUuid);
    } catch (error) {
        showNotification('Failed to add client', 'error');
    }
}

async function loadClients(adminUuid) {
    try {
        const clients = await apiRequest(`/admin/${adminUuid}/client/list`);
        const tbody = document.querySelector('#clients-table tbody');
        tbody.innerHTML = '';
        
        clients.forEach(client => {
            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td>${client.name}</td>
                <td>${client.username}</td>
                <td>${client.location}</td>
                <td>${client.phone_number}</td>
                <td>
                    <a href="/admin/${adminUuid}/client/${client.id}/records" class="btn">Records</a>
                    <button class="btn btn-warning" onclick="editClient('${adminUuid}', ${client.id})">Edit</button>
                </td>
            `;
            tbody.appendChild(tr);
        });
    } catch (error) {
        showNotification('Failed to load clients', 'error');
    }
}

async function editClient(adminUuid, clientId) {
    try {
        const client = await apiRequest(`/admin/${adminUuid}/client/${clientId}`);
        document.getElementById('edit-client-id').value = client.id;
        document.getElementById('edit-client-name').value = client.name;
        document.getElementById('edit-client-username').value = client.username;
        document.getElementById('edit-client-location').value = client.location;
        document.getElementById('edit-client-phone').value = client.phone_number;
        
        document.getElementById('edit-client-modal').style.display = 'block';
    } catch (error) {
        showNotification('Failed to load client details', 'error');
    }
}

async function updateClient(adminUuid) {
    if (!validateForm('edit-client-form')) {
        return;
    }
    
    const clientId = document.getElementById('edit-client-id').value;
    const clientData = {
        name: document.getElementById('edit-client-name').value,
        username: document.getElementById('edit-client-username').value,
        location: document.getElementById('edit-client-location').value,
        phone_number: document.getElementById('edit-client-phone').value
    };
    
    try {
        await apiRequest(`/admin/${adminUuid}/client/${clientId}/update`, 'PUT', clientData);
        showNotification('Client updated successfully!');
        document.getElementById('edit-client-modal').style.display = 'none';
        loadClients(adminUuid);
    } catch (error) {
        showNotification('Failed to update client', 'error');
    }
}

async function addClientRecord(adminUuid, clientId) {
    if (!validateForm('add-client-record-form')) {
        return;
    }
    
    const recordData = {
        client_id: clientId,
        transaction_type: document.getElementById('client-transaction-type').value,
        credit_amount: document.getElementById('client-credit-amount').value ? 
            parseFloat(document.getElementById('client-credit-amount').value) : null,
        debit_amount: document.getElementById('client-debit-amount').value ? 
            parseFloat(document.getElementById('client-debit-amount').value) : null,
        profit_loss: document.getElementById('client-profit-loss').value ? 
            parseFloat(document.getElementById('client-profit-loss').value) : null
    };
    
    try {
        await apiRequest(`/admin/${adminUuid}/client/${clientId}/add_record`, 'POST', recordData);
        showNotification('Record added successfully!');
        document.getElementById('add-client-record-form').reset();
        loadClientRecords(adminUuid, clientId);
    } catch (error) {
        showNotification('Failed to add record', 'error');
    }
}

async function loadClientRecords(adminUuid, clientId) {
    try {
        const records = await apiRequest(`/admin/${adminUuid}/client/${clientId}/record_details`);
        const tbody = document.querySelector('#client-records-table tbody');
        tbody.innerHTML = '';
        
        records.forEach(record => {
            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td>${record.transaction_type}</td>
                <td>${record.created_date}</td>
                <td>${record.credit_amount || '-'}</td>
                <td>${record.debit_amount || '-'}</td>
                <td>${record.profit_loss || '-'}</td>
            `;
            tbody.appendChild(tr);
        });
        
        // Load calculation details
        const calculation = await apiRequest(`/admin/${adminUuid}/client/${clientId}/calculate_record_details`);
        document.getElementById('client-total-debit').textContent = calculation.total_debit.toFixed(2);
        document.getElementById('client-total-credit').textContent = calculation.total_credit.toFixed(2);
        document.getElementById('client-profit-loss-total').textContent = calculation.profit_loss.toFixed(2);
        document.getElementById('client-pending').textContent = calculation.pending.toFixed(2);
    } catch (error) {
        showNotification('Failed to load client records', 'error');
    }
}

// Dashboard functions
async function loadDashboard(adminUuid) {
    try {
        const dashboard = await apiRequest(`/admin/dashboard/${adminUuid}`);
        
        document.getElementById('admin-name').textContent = dashboard.admin.name;
        document.getElementById('users-count').textContent = dashboard.users_count;
        document.getElementById('clients-count').textContent = dashboard.clients_count;
        document.getElementById('total-users-pending').textContent = dashboard.total_users_pending.toFixed(2);
        document.getElementById('total-clients-pending').textContent = dashboard.total_clients_pending.toFixed(2);
    } catch (error) {
        showNotification('Failed to load dashboard data', 'error');
    }
}

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    initTabs();
    
    // Set up form submissions
    const registerAdminForm = document.getElementById('register-admin-form');
    if (registerAdminForm) {
        registerAdminForm.addEventListener('submit', (e) => {
            e.preventDefault();
            registerAdmin();
        });
    }
    
    const loginAdminForm = document.getElementById('login-admin-form');
    if (loginAdminForm) {
        loginAdminForm.addEventListener('submit', (e) => {
            e.preventDefault();
            loginAdmin();
        });
    }
    
    const addUserForm = document.getElementById('add-user-form');
    if (addUserForm) {
        addUserForm.addEventListener('submit', (e) => {
            e.preventDefault();
            const adminUuid = document.getElementById('admin-uuid').value;
            addUser(adminUuid);
        });
    }
    
    const addUserRecordForm = document.getElementById('add-user-record-form');
    if (addUserRecordForm) {
        addUserRecordForm.addEventListener('submit', (e) => {
            e.preventDefault();
            const adminUuid = document.getElementById('admin-uuid').value;
            const userId = document.getElementById('user-id').value;
            addUserRecord(adminUuid, userId);
        });
    }
    
    const addClientForm = document.getElementById('add-client-form');
    if (addClientForm) {
        addClientForm.addEventListener('submit', (e) => {
            e.preventDefault();
            const adminUuid = document.getElementById('admin-uuid').value;
            addClient(adminUuid);
        });
    }
    
    const editClientForm = document.getElementById('edit-client-form');
    if (editClientForm) {
        editClientForm.addEventListener('submit', (e) => {
            e.preventDefault();
            const adminUuid = document.getElementById('admin-uuid').value;
            updateClient(adminUuid);
        });
    }
    
    const addClientRecordForm = document.getElementById('add-client-record-form');
    if (addClientRecordForm) {
        addClientRecordForm.addEventListener('submit', (e) => {
            e.preventDefault();
            const adminUuid = document.getElementById('admin-uuid').value;
            const clientId = document.getElementById('client-id').value;
            addClientRecord(adminUuid, clientId);
        });
    }
    
    // Close modal when clicking outside
    window.addEventListener('click', (e) => {
        const modal = document.getElementById('edit-client-modal');
        if (modal && e.target === modal) {
            modal.style.display = 'none';
        }
    });
    
    // Handle transaction type change for user records
    const transactionTypeSelect = document.getElementById('transaction-type');
    if (transactionTypeSelect) {
        transactionTypeSelect.addEventListener('change', (e) => {
            const debitFields = document.getElementById('debit-fields');
            const creditFields = document.getElementById('credit-fields');
            
            if (e.target.value === 'debit') {
                debitFields.style.display = 'block';
                creditFields.style.display = 'none';
            } else {
                debitFields.style.display = 'none';
                creditFields.style.display = 'block';
            }
        });
    }
    
    // Handle transaction type change for client records
    const clientTransactionTypeSelect = document.getElementById('client-transaction-type');
    if (clientTransactionTypeSelect) {
        clientTransactionTypeSelect.addEventListener('change', (e) => {
            const creditAmountField = document.getElementById('client-credit-amount-field');
            const debitAmountField = document.getElementById('client-debit-amount-field');
            
            if (e.target.value === 'credit') {
                creditAmountField.style.display = 'block';
                debitAmountField.style.display = 'none';
            } else {
                creditAmountField.style.display = 'none';
                debitAmountField.style.display = 'block';
            }
        });
    }
});