document.addEventListener('DOMContentLoaded', function() {
    initToasts();
    initNotificationBadge();
    initDarkMode();
    initTooltips();
});

function initToasts() {
    document.querySelectorAll('.toast').forEach(function(toast) {
        var bsToast = new bootstrap.Toast(toast, { delay: 5000 });
        bsToast.show();
    });
}

function initNotificationBadge() {
    var badge = document.getElementById('unreadBadge');
    if (badge) {
        fetch('/notifications/unread-count/')
            .then(function(r) { return r.json(); })
            .then(function(d) {
                if (d.count > 0) {
                    badge.style.display = 'inline-block';
                }
            })
            .catch(function() {});
    }
}

function initDarkMode() {
    var saved = localStorage.getItem('darkMode');
    if (saved === 'true') {
        document.documentElement.setAttribute('data-theme', 'dark');
    }

    var toggle = document.getElementById('darkMode');
    if (toggle) {
        if (saved === 'true') {
            toggle.checked = true;
        }
        toggle.addEventListener('change', function() {
            if (this.checked) {
                document.documentElement.setAttribute('data-theme', 'dark');
                localStorage.setItem('darkMode', 'true');
            } else {
                document.documentElement.removeAttribute('data-theme');
                localStorage.setItem('darkMode', 'false');
            }
        });
    }
}

function initTooltips() {
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function(el) {
        return new bootstrap.Tooltip(el);
    });
}

function showLoading(btn) {
    btn.disabled = true;
    btn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Loading...';
}

function hideLoading(btn, text) {
    btn.disabled = false;
    btn.innerHTML = text;
}

function showAlert(message, type) {
    type = type || 'info';
    var icons = { success: 'check-circle', error: 'exclamation-circle', warning: 'exclamation-triangle', info: 'info-circle' };
    var container = document.querySelector('.toast-container') || document.body;
    var toast = document.createElement('div');
    toast.className = 'toast align-items-center border-0 fade show';
    toast.setAttribute('role', 'alert');
    toast.innerHTML = '<div class="d-flex"><div class="toast-body"><i class="bi bi-' + (icons[type] || 'info-circle') + ' text-' + type + ' me-2"></i>' + message + '</div><button type="button" class="btn-close me-2 m-auto" data-bs-dismiss="toast"></button></div>';
    container.appendChild(toast);
    setTimeout(function() {
        toast.remove();
    }, 5000);
}

function formatDate(dateStr) {
    var d = new Date(dateStr);
    return d.toLocaleDateString('en-US', { year: 'numeric', month: 'short', day: 'numeric' });
}
