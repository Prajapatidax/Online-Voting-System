window.getCsrfToken = function getCsrfToken() {
    const tokenInput = document.querySelector('input[name="csrfmiddlewaretoken"]');
    return tokenInput ? tokenInput.value : '';
};

function setFeedbackMessage(element, text, isSuccess) {
    if (!element) {
        return;
    }
    element.textContent = text;
    element.className = isSuccess ? 'success-text feedback-line' : 'error-text feedback-line';
}

function bindSignupForm() {
    const form = document.getElementById('signup-form');
    if (!form) {
        return;
    }

    const message = document.getElementById('signup-message');
    const submitButton = document.getElementById('signup-submit-btn');
    const signupUrl = form.dataset.signupUrl;

    form.addEventListener('submit', async (event) => {
        event.preventDefault();
        if (submitButton) {
            submitButton.disabled = true;
            submitButton.textContent = 'Sending OTP...';
        }

        const payload = {
            username: form.username.value.trim(),
            email: form.email.value.trim(),
            password: form.password.value,
        };

        try {
            const response = await fetch(signupUrl, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': window.getCsrfToken(),
                },
                body: JSON.stringify(payload),
            });

            const data = await response.json();
            setFeedbackMessage(message, data.message, response.ok);

            if (data.success && data.redirect_url) {
                setTimeout(() => {
                    window.location.href = data.redirect_url;
                }, 700);
            }
        } catch (error) {
            setFeedbackMessage(message, 'Unexpected error. Please try again.', false);
        } finally {
            if (submitButton) {
                submitButton.disabled = false;
                submitButton.textContent = 'Send OTP';
            }
        }
    });
}

function startCountdown(seconds, onTick, onComplete) {
    let remaining = seconds;
    onTick(remaining);

    const interval = setInterval(() => {
        remaining -= 1;
        if (remaining <= 0) {
            clearInterval(interval);
            onTick(0);
            if (onComplete) {
                onComplete();
            }
            return;
        }
        onTick(remaining);
    }, 1000);

    return interval;
}

function formatSeconds(totalSeconds) {
    const minutes = Math.floor(totalSeconds / 60)
        .toString()
        .padStart(2, '0');
    const seconds = Math.floor(totalSeconds % 60)
        .toString()
        .padStart(2, '0');
    return `${minutes}:${seconds}`;
}

function bindOtpForm() {
    const otpForm = document.getElementById('otp-form');
    if (!otpForm) {
        return;
    }

    const verifyUrl = otpForm.dataset.verifyUrl;
    const resendUrl = otpForm.dataset.resendUrl;
    const resendCooldown = Number(otpForm.dataset.resendCooldown || 45);

    const resendBtn = document.getElementById('resend-btn');
    const timerEl = document.getElementById('timer');
    const messageEl = document.getElementById('otp-message');
    const submitBtn = document.getElementById('otp-submit-btn');
    const expiryTimerEl = document.getElementById('otp-expiry-timer');

    function runResendCooldown(seconds) {
        if (!resendBtn || !timerEl) {
            return;
        }
        resendBtn.disabled = true;
        startCountdown(
            seconds,
            (remaining) => {
                timerEl.textContent = remaining > 0 ? `Resend available in ${remaining}s` : '';
            },
            () => {
                resendBtn.disabled = false;
            }
        );
    }

    if (expiryTimerEl) {
        const otpExpiryMinutes = Number(expiryTimerEl.dataset.expiryMinutes || 5);
        startCountdown(otpExpiryMinutes * 60, (remaining) => {
            expiryTimerEl.textContent = formatSeconds(remaining);
            if (remaining === 0) {
                expiryTimerEl.textContent = 'Expired';
            }
        });
    }

    runResendCooldown(resendCooldown);

    otpForm.addEventListener('submit', async (event) => {
        event.preventDefault();
        if (submitBtn) {
            submitBtn.disabled = true;
            submitBtn.textContent = 'Verifying...';
        }

        const payload = {
            email: document.getElementById('email').value.trim(),
            otp: document.getElementById('otp').value.trim(),
        };

        try {
            const response = await fetch(verifyUrl, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': window.getCsrfToken(),
                },
                body: JSON.stringify(payload),
            });

            const data = await response.json();
            setFeedbackMessage(messageEl, data.message, response.ok);

            if (data.success && data.redirect_url) {
                setTimeout(() => {
                    window.location.href = data.redirect_url;
                }, 850);
            }
        } catch (error) {
            setFeedbackMessage(messageEl, 'Unexpected error. Please try again.', false);
        } finally {
            if (submitBtn) {
                submitBtn.disabled = false;
                submitBtn.textContent = 'Verify OTP';
            }
        }
    });

    if (resendBtn) {
        resendBtn.addEventListener('click', async () => {
            resendBtn.disabled = true;
            const payload = { email: document.getElementById('email').value.trim() };

            try {
                const response = await fetch(resendUrl, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'X-CSRFToken': window.getCsrfToken(),
                    },
                    body: JSON.stringify(payload),
                });

                const data = await response.json();
                setFeedbackMessage(messageEl, data.message, response.ok);

                if (response.ok) {
                    runResendCooldown(resendCooldown);
                } else {
                    const wait = (data.message || '').match(/(\d+)\sseconds/i);
                    if (wait) {
                        runResendCooldown(Number(wait[1]));
                    } else {
                        resendBtn.disabled = false;
                    }
                }
            } catch (error) {
                setFeedbackMessage(messageEl, 'Unexpected error. Please try again.', false);
                resendBtn.disabled = false;
            }
        });
    }
}

function bindVoteForm() {
    const voteForm = document.getElementById('vote-form');
    if (!voteForm) {
        return;
    }

    const cards = voteForm.querySelectorAll('[data-candidate-card]');
    const submitBtn = document.getElementById('vote-submit-btn');

    cards.forEach((card) => {
        const radio = card.querySelector('.candidate-radio');
        if (!radio || radio.disabled) {
            return;
        }

        card.addEventListener('click', () => {
            radio.checked = true;
            cards.forEach((item) => item.classList.remove('is-selected'));
            card.classList.add('is-selected');
        });
    });

    voteForm.addEventListener('submit', (event) => {
        const selected = voteForm.querySelector('.candidate-radio:checked');
        if (!selected) {
            event.preventDefault();
            window.alert('Please select a candidate before submitting your vote.');
            return;
        }

        if (submitBtn) {
            submitBtn.disabled = true;
            submitBtn.textContent = 'Submitting Vote...';
        }
    });
}

function renderResultsChart() {
    const ctx = document.getElementById('resultsChart');
    const dataEl = document.getElementById('results-data');

    if (!ctx || !dataEl || typeof Chart === 'undefined') {
        return;
    }

    const labels = JSON.parse(dataEl.dataset.labels || '[]');
    const values = JSON.parse(dataEl.dataset.values || '[]');

    new Chart(ctx, {
        type: 'bar',
        data: {
            labels,
            datasets: [
                {
                    label: 'Votes',
                    data: values,
                    backgroundColor: ['#7f9d81', '#9eb79f', '#b7c8af', '#c5b89e', '#a9b796', '#8ca187'],
                    borderRadius: 8,
                },
            ],
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    display: false,
                },
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: { precision: 0 },
                    grid: {
                        color: '#e6ece2',
                    },
                },
                x: {
                    grid: {
                        display: false,
                    },
                },
            },
        },
    });
}

document.addEventListener('DOMContentLoaded', () => {
    bindSignupForm();
    bindOtpForm();
    bindVoteForm();
    renderResultsChart();
});
