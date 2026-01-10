document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('constraintForm');
    
    if (form) {
        form.addEventListener('submit', async function(e) {
            e.preventDefault();
            
            // Collect selected priorities
            const priorityCheckboxes = document.querySelectorAll('input[name="priority"]:checked');
            const priorities = Array.from(priorityCheckboxes).map(cb => cb.value);
            
            // Validate at least one priority is selected
            const errorMsg = document.getElementById('priority-error');
            if (priorities.length === 0) {
                errorMsg.style.display = 'block';
                errorMsg.scrollIntoView({ behavior: 'smooth', block: 'center' });
                return;
            } else {
                errorMsg.style.display = 'none';
            }
            
            // Collect form data
            const formData = {
                project_description: document.getElementById('project_description').value,
                team_size: parseInt(document.getElementById('team_size').value),
                budget: document.getElementById('budget').value,
                priorities: priorities  // Changed from priority to priorities (array)
            };
            
            try {
                // Call the API
                const response = await fetch('/compare', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify(formData)
                });
                
                const data = await response.json();
                
                // Display results
                displayResults(data);
            } catch (error) {
                console.error('Error:', error);
                alert('Something went wrong. Please try again.');
            }
        });
    }
});

function displayResults(data) {
    const resultsDiv = document.getElementById('results');
    const recommendationsDiv = document.getElementById('recommendations');
    
    if (!resultsDiv || !recommendationsDiv) return;
    
    // Clear previous results
    recommendationsDiv.innerHTML = '';
    
    // Show results container
    resultsDiv.style.display = 'block';
    
    // Display inferred project type if available
    if (data.inferred_project_type) {
        const inferredTypeDiv = document.createElement('div');
        inferredTypeDiv.className = 'inferred-type-badge';
        inferredTypeDiv.innerHTML = `
            <p><strong>📌 Detected Project Type:</strong> ${data.inferred_project_type}</p>
        `;
        recommendationsDiv.appendChild(inferredTypeDiv);
    }
    
    // Display trade-offs by category if available
    if (data.trade_offs_by_category && Object.keys(data.trade_offs_by_category).length > 0) {
        const tradeOffSection = document.createElement('div');
        tradeOffSection.className = 'trade-off-section';
        
        let tradeOffHTML = '<h3>Key Trade-offs Explained</h3>';
        tradeOffHTML += '<div class="trade-off-list">';
        
        // Define category order
        const categoryOrder = ['Frontend', 'Backend', 'Database'];
        const categoryIcons = {
            'Frontend': '🎨',
            'Backend': '⚙️',
            'Database': '💾'
        };
        
        // Sort categories
        const sortedCategories = Object.keys(data.trade_offs_by_category).sort((a, b) => {
            const indexA = categoryOrder.indexOf(a);
            const indexB = categoryOrder.indexOf(b);
            if (indexA === -1) return 1;
            if (indexB === -1) return -1;
            return indexA - indexB;
        });
        
        sortedCategories.forEach(category => {
            const icon = categoryIcons[category] || '📦';
            tradeOffHTML += `
                <div class="trade-off-item">
                    <strong>${icon} ${category}:</strong>
                    <p>${data.trade_offs_by_category[category]}</p>
                </div>
            `;
        });
        
        tradeOffHTML += '</div>';
        tradeOffSection.innerHTML = tradeOffHTML;
        recommendationsDiv.appendChild(tradeOffSection);
    }
    
    // Display recommendations grouped by category
    if (data.recommendations_by_category && Object.keys(data.recommendations_by_category).length > 0) {
        // Define category order and icons
        const categoryOrder = ['Frontend', 'Backend', 'Database'];
        const categoryIcons = {
            'Frontend': '🎨',
            'Backend': '⚙️',
            'Database': '💾'
        };
        
        // Sort categories by predefined order
        const sortedCategories = Object.keys(data.recommendations_by_category).sort((a, b) => {
            const indexA = categoryOrder.indexOf(a);
            const indexB = categoryOrder.indexOf(b);
            if (indexA === -1) return 1;
            if (indexB === -1) return -1;
            return indexA - indexB;
        });
        
        sortedCategories.forEach(category => {
            const recommendations = data.recommendations_by_category[category];
            
            // Create category section
            const categorySection = document.createElement('div');
            categorySection.className = 'category-section';
            
            // Category header
            const categoryHeader = document.createElement('div');
            categoryHeader.className = 'category-header';
            const icon = categoryIcons[category] || '📦';
            categoryHeader.innerHTML = `
                <h3>${icon} ${category}</h3>
                <p>${recommendations.length} option${recommendations.length !== 1 ? 's' : ''} analyzed</p>
            `;
            categorySection.appendChild(categoryHeader);
            
            // Display recommendations in this category
            recommendations.forEach((rec, index) => {
                const card = document.createElement('div');
                card.className = 'recommendation-card';
                
                // Highlight top option in each category
                if (index === 0) {
                    card.classList.add('category-top');
                }
                
                // Add rank badge for top option in category
                const rankBadge = index === 0 ? `<span class="rank-badge">Best Match</span>` : '';
                
                card.innerHTML = `
                    ${rankBadge}
                    <div class="rec-header">
                        <h4>${rec.name}</h4>
                    </div>
                    <p class="score">Match Score: ${rec.score}/100</p>
                    <p class="explanation">${rec.reason}</p>
                    
                    <div class="tech-details">
                        <div class="detail-row">
                            <strong>Learning Curve:</strong> ${rec.learning_curve}
                        </div>
                        <div class="detail-row">
                            <strong>Scalability:</strong> ${rec.scalability}
                        </div>
                    </div>
                    
                    <div class="pros-cons">
                        <div class="pros">
                            <strong>Pros:</strong>
                            <ul>
                                ${rec.pros.map(pro => `<li>${pro}</li>`).join('')}
                            </ul>
                        </div>
                        <div class="cons">
                            <strong>Cons:</strong>
                            <ul>
                                ${rec.cons.map(con => `<li>${con}</li>`).join('')}
                            </ul>
                        </div>
                    </div>
                    
                    <div class="best-for">
                        <strong>Best for:</strong> ${rec.best_for.join(', ')}
                    </div>
                `;
                categorySection.appendChild(card);
            });
            
            recommendationsDiv.appendChild(categorySection);
        });
    } else {
        recommendationsDiv.innerHTML = '<p>No recommendations available.</p>';
    }
    
    // Scroll to results
    resultsDiv.scrollIntoView({ behavior: 'smooth' });
}
