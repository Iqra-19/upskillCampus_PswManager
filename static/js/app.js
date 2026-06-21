// Tab Switching in Auth
function switchTab(tab) {
    if(tab === 'login') {
        document.getElementById('login-form').style.display = 'block';
        document.getElementById('register-form').style.display = 'none';
        document.querySelectorAll('.tab-btn')[0].classList.add('active');
        document.querySelectorAll('.tab-btn')[1].classList.remove('active');
    } else {
        document.getElementById('login-form').style.display = 'none';
        document.getElementById('register-form').style.display = 'block';
        document.querySelectorAll('.tab-btn')[0].classList.remove('active');
        document.querySelectorAll('.tab-btn')[1].classList.add('active');
    }
}

// Copy to Clipboard with Toast
function copyText(text) {
    navigator.clipboard.writeText(text).then(() => {
        showToast('Copied to clipboard!');
    }).catch(err => {
        console.error('Failed to copy: ', err);
    });
}

function showToast(message) {
    const toast = document.getElementById('toast');
    if(!toast) return;
    toast.innerText = message;
    toast.classList.add('show');
    setTimeout(() => {
        toast.classList.remove('show');
    }, 3000);
}

// Show/Hide Password
function toggleVisibility(inputId) {
    const input = document.getElementById(inputId);
    const icon = input.nextElementSibling.querySelector('i');
    
    if (input.type === 'password') {
        input.type = 'text';
        icon.classList.remove('fa-eye');
        icon.classList.add('fa-eye-slash');
    } else {
        input.type = 'password';
        icon.classList.remove('fa-eye-slash');
        icon.classList.add('fa-eye');
    }
}

// Search Filter
function filterCards() {
    const query = document.getElementById('search-input').value.toLowerCase();
    const cards = document.querySelectorAll('.cred-card');
    
    cards.forEach(card => {
        const searchData = card.getAttribute('data-search');
        if (searchData.includes(query)) {
            card.style.display = 'flex';
        } else {
            card.style.display = 'none';
        }
    });
}

// Update Slider Value
const slider = document.getElementById('pwd-length');
if(slider) {
    slider.addEventListener('input', function() {
        document.getElementById('len-val').innerText = this.value;
    });
}

// Generate Password AJAX
function generatePassword() {
    const length = document.getElementById('pwd-length').value;
    const uppers = document.getElementById('chk-uppers').checked;
    const lowers = document.getElementById('chk-lowers').checked;
    const numbers = document.getElementById('chk-numbers').checked;
    const symbols = document.getElementById('chk-symbols').checked;

    fetch('/generate', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            length: length,
            uppercase: uppers,
            lowercase: lowers,
            numbers: numbers,
            symbols: symbols
        })
    })
    .then(response => response.json())
    .then(data => {
        document.getElementById('new-password').value = data.password;
        document.getElementById('new-password').type = 'text'; // Show the generated password
    })
    .catch(error => console.error('Error generating password:', error));
}

// Auto-hide alerts after 4 seconds
document.addEventListener('DOMContentLoaded', () => {
    const alerts = document.querySelectorAll('.flash-alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            alert.style.opacity = '0';
            alert.style.transition = 'opacity 0.5s ease';
            setTimeout(() => alert.remove(), 500);
        }, 4000);
    });
});
