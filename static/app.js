document.addEventListener('DOMContentLoaded', () => {
    // Word Count functionality in Interview page
    const answerTextArea = document.getElementById('answer');
    const wordCountDisplay = document.getElementById('wordCount');
    const submitBtn = document.getElementById('submitBtn');

    if (answerTextArea && wordCountDisplay) {
        answerTextArea.addEventListener('input', () => {
            const text = answerTextArea.value.trim();
            const words = text ? text.split(/\s+/).length : 0;
            wordCountDisplay.textContent = `${words} word${words !== 1 ? 's' : ''}`;
            
            if (words > 150) {
                wordCountDisplay.style.color = '#10b981'; // Green for extensive length
            } else if (words > 50) {
                wordCountDisplay.style.color = '#3b82f6'; // Blue for moderate
            } else {
                wordCountDisplay.style.color = '#94a3b8'; // Default muted
            }
        });

        // Prevent empty submissions
        if (submitBtn) {
            submitBtn.addEventListener('click', (e) => {
                const text = answerTextArea.value.trim();
                const words = text ? text.split(/\s+/).length : 0;
                
                if (words < 5) {
                    e.preventDefault();
                    alert('Please provide a more detailed answer (at least 5 words).');
                } else {
                    submitBtn.textContent = 'Submitting...';
                    submitBtn.style.opacity = '0.7';
                    submitBtn.disabled = true;
                    document.getElementById('answerForm').submit();
                }
            });
        }
    }
});
