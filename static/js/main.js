document.addEventListener('DOMContentLoaded', () => {
    const nextBtn = document.getElementById('nextBtn');
    const prevBtn = document.getElementById('prevBtn');
    const steps = document.querySelectorAll('.form-step');
    const progressFill = document.getElementById('progressFill');
    const stepCounter = document.getElementById('stepCounter');
    const stepPercent = document.getElementById('stepPercent');
    const rangeInputs = document.querySelectorAll('input[type="range"]');
    
    let currentStepIndex = 0;

    // Show step logic
    const updateStep = () => {
        steps.forEach((step, index) => {
            step.classList.toggle('active', index === currentStepIndex);
        });

        // Navigation visibility
        prevBtn.style.display = currentStepIndex === 0 ? 'none' : 'flex';
        
        if (currentStepIndex === steps.length - 1) {
            nextBtn.textContent = 'Отправить';
            document.getElementById('finalPreview').style.display = 'block';
        } else {
            nextBtn.textContent = 'Далее';
            document.getElementById('finalPreview').style.display = 'none';
        }

        // Progress logic
        const progress = (currentStepIndex / (steps.length - 1)) * 100;
        progressFill.style.width = `${progress}%`;
        stepCounter.textContent = `Шаг ${currentStepIndex + 1} из ${steps.length}`;
        stepPercent.textContent = `${Math.round(progress)}% Заполнено`;
    };

    // Range input value updates
    rangeInputs.forEach(input => {
        const valDisplay = input.parentElement.querySelector('.range-value');
        input.addEventListener('input', () => {
            valDisplay.textContent = input.value;
        });
    });

    // Form Validation (simple check for current step)
    const validateStep = () => {
        const activeStep = steps[currentStepIndex];
        const inputs = activeStep.querySelectorAll('input[required], select[required]');
        let valid = true;
        inputs.forEach(input => {
            if (!input.value) {
                input.style.borderColor = 'var(--error)';
                valid = false;
            } else {
                input.style.borderColor = 'rgba(255, 255, 255, 0.1)';
            }
        });
        return valid;
    };

    // Click Handlers
    nextBtn.addEventListener('click', async () => {
        if (!validateStep()) return;

        if (currentStepIndex < steps.length - 1) {
            currentStepIndex++;
            updateStep();
        } else {
            // Final submission
            await submitForm();
        }
    });

    prevBtn.addEventListener('click', () => {
        if (currentStepIndex > 0) {
            currentStepIndex--;
            updateStep();
        }
    });

    // Submission Logic
    const submitForm = async () => {
        const formData = {
            user_info: {
                username: document.getElementById('username').value,
                id: "web_user_" + Math.floor(Math.random() * 1000)
            },
            game_info: {
                name: document.getElementById('gameName').value,
                developer: document.getElementById('developer').value,
                genre: document.getElementById('genre').value,
                platform: document.getElementById('platform').value
            },
            style: {
                world_type: document.getElementById('world_type').value,
                difficulty: document.getElementById('difficulty').value,
                favorite_character: document.getElementById('favorite_character').value
            },
            reasons: document.getElementById('reasons').value,
            ratings: {
                gameplay: document.getElementById('rating-gameplay').value,
                plot: document.getElementById('rating-plot').value,
                graphics: document.getElementById('rating-graphics').value,
                music: document.getElementById('rating-music').value
            },
            additional: document.getElementById('additional').value
        };

        nextBtn.disabled = true;
        nextBtn.textContent = 'Отправка...';

        try {
            const response = await fetch('/submit', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(formData)
            });

            if (response.ok) {
                document.getElementById('gameForm').style.display = 'none';
                document.getElementById('successOverlay').style.display = 'block';
                document.querySelector('.progress-fill').style.width = '100%';
                document.getElementById('stepPercent').textContent = '100% Заполнено';
            } else {
                throw new Error('Server Error');
            }
        } catch (error) {
            console.error(error);
            alert('Произошла ошибка при сохранении данных. Попробуйте еще раз.');
            nextBtn.disabled = false;
            nextBtn.textContent = 'Отправить';
        }
    };

    // Initial load
    updateStep();
});
