document.addEventListener('DOMContentLoaded', () => {
    // Scrape Button Logic
    const startScrapeBtn = document.getElementById('startScrapeBtn');
    if (startScrapeBtn) {
        startScrapeBtn.addEventListener('click', async () => {
            const toast = document.getElementById('scrapeStatus');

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
            alert('Settings saved (Mock)');
        });
    }

    // Edit Form Logic
    const editForm = document.getElementById('editForm');
    if (editForm) {
        editForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const formData = new FormData(editForm);
            const id = formData.get('id');
            const payload = {
                name: formData.get('name'),
                calories: formData.get('calories'),
                protein: formData.get('protein'),
                carbs: formData.get('carbs'),
                fats: formData.get('fats'),
                unit: formData.get('unit')
            };

            try {
                const response = await fetch(`/api/data/${id}`, {
                    method: 'PUT',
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
                console.error('Error updating item:', error);
                alert('Failed to update item');
            }
        });
    }

    // Event Delegation for Edit and Delete buttons
    document.addEventListener('click', (e) => {
        const deleteBtn = e.target.closest('.delete-btn');
        if (deleteBtn) {
            const id = deleteBtn.getAttribute('data-id');
            console.log('Delete button clicked for ID:', id);
            deleteItem(id);
        }

        const editBtn = e.target.closest('.edit-btn');
        if (editBtn) {
            const item = JSON.parse(editBtn.getAttribute('data-item'));
            openEditModal(item);
        }
    });
});

function deleteUrl(id) {
    if (confirm('Are you sure you want to delete this URL?')) {
        fetch(`/api/urls/${id}`, {
            method: 'DELETE'
        }).then(res => res.json())
            .then(data => {
                if (data.success) {
                    location.reload();
                }
            });
    }
}

function deleteItem(id) {
    console.log('deleteItem called with ID:', id);
    if (confirm('Are you sure you want to delete this food item?')) {
        fetch(`/api/data/${id}`, {
            method: 'DELETE'
        }).then(res => {
            console.log('Delete response status:', res.status);
            return res.json();
        })
            .then(data => {
                console.log('Delete response data:', data);
                if (data.success) {
                    console.log('Delete successful, reloading...');
                    location.reload();
                } else {
                    console.error('Delete failed:', data.error);
                    alert('Error: ' + data.error);
                }
            })
            .catch(err => {
                console.error('Delete fetch error:', err);
                alert('Failed to delete item');
            });
    }
}

function openEditModal(item) {
    document.getElementById('editId').value = item.id;
    document.getElementById('editName').value = item.name;
    document.getElementById('editCalories').value = item.calories;
    document.getElementById('editProtein').value = item.protein;
    document.getElementById('editCarbs').value = item.carbs;
    document.getElementById('editFats').value = item.fats;
    document.getElementById('editUnit').value = item.unit;

    document.getElementById('editModal').classList.remove('hidden');
}
