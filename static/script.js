document.addEventListener('DOMContentLoaded', () => {
    const urlForm = document.getElementById('url-form');
    const urlInput = document.getElementById('url-input');
    const resultContainer = document.getElementById('result-container');
    const shortUrlLink = document.getElementById('short-url');

    urlForm.addEventListener('submit', async (event) => {
        event.preventDefault();
        const longUrl = urlInput.value;

        try {
            const response = await fetch('/shorten', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ url: longUrl }),
            });

            if (!response.ok) {
                throw new Error('Network response was not ok');
            }

            const data = await response.json();
            shortUrlLink.href = data.short_url;
            shortUrlLink.textContent = data.short_url;
            resultContainer.classList.remove('hidden');

        } catch (error) {
            console.error('Error:', error);
            alert('Failed to shorten URL. Please try again.');
        }
    });
});