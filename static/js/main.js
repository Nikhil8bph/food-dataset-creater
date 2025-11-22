document.addEventListener('DOMContentLoaded', () => {
    // Scrape Button Logic
    const startScrapeBtn = document.getElementById('startScrapeBtn');
    if (startScrapeBtn) {
        startScrapeBtn.addEventListener('click', async () => {
            const toast = document.getElementById('scrapeStatus');
            
            // Get current model if on settings page, otherwise default
            // Actually we are on dashboard, so we might need to fetch settings or just send empty to use default
            // Or we could add a small dropdown on dashboard? For now let's use default/configured.
            
            try {
                const response = await fetch('/api/scrape', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({})
                });
                
                const data = await response.json();
                
                if (data.status === 'started') {
                    toast.textContent = '🚀 Scraping started in background...';
                    toast.classList.remove('hidden');
                    setTimeout(() => toast.classList.add('hidden'), 3000);
                }
            } catch (error) {
                console.error('Error starting scrape:', error);
                alert('Failed to start scraping');
            }
        });
    }

    // Add URL Form Logic
    const addUrlForm = document.getElementById('addUrlForm');
    if (addUrlForm) {
        addUrlForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const formData = new FormData(addUrlForm);
            const payload = {
                url: formData.get('url'),
                description: formData.get('description')
            };

            try {
                const response = await fetch('/api/urls', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify(payload)
                });
                
                const data = await response.json();
                if (data.success) {
                    location.reload();
                } else {
                    alert('Error: ' + data.error);
                }
            } catch (error) {
                console.error('Error adding URL:', error);
            }
        });
    }

    // Settings Form Logic
    const settingsForm = document.getElementById('settingsForm');
    if (settingsForm) {
        settingsForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            // In a real app we would save this to DB via API
            // For now, since we only have Ollama model as dynamic setting in UI (DB type is env var)
            // We can just show a success message or implement a settings API
            alert('Settings saved (Mock)');
        });
    }
});

function deleteUrl(id) {
    if (confirm('Are you sure you want to delete this URL?')) {
        fetch(`/api/urls/${id}`, {
            method: 'DELETE'
        }).then(res => res.json())
          .then(data => {
              if (data.success) {
                  document.querySelector(`tr[data-id="${id}"]`).remove();
              }
          });
    }
}
