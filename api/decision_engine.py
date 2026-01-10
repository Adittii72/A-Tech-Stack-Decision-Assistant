"""Core logic for comparing tech stacks based on constraints"""
import json
import os
import re

def load_tech_data():
    """Load technology data from JSON file"""
    data_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'tech_options.json')
    with open(data_path, 'r') as f:
        return json.load(f)

def infer_project_type(description):
    """
    Infer project type from natural language description using keyword matching
    
    Args:
        description (str): User's project description
    
    Returns:
        str: Inferred project type (web_app, mobile_app, api, data_science)
    """
    description_lower = description.lower()
    
    # Define keyword patterns for each project type
    patterns = {
        'mobile_app': [
            r'\bmobile\b', r'\bapp\b', r'\bandroid\b', r'\bios\b', 
            r'\bsmartphone\b', r'\btablet\b', r'\breact native\b', 
            r'\bflutter\b', r'\bswift\b', r'\bkotlin\b'
        ],
        'api': [
            r'\bapi\b', r'\brest\b', r'\bgraphql\b', r'\bbackend\b',
            r'\bserver\b', r'\bendpoint\b', r'\bmicroservice\b',
            r'\bwebhook\b', r'\bservice\b'
        ],
        'data_science': [
            r'\bdata\b', r'\banalytics\b', r'\bmachine learning\b', r'\bml\b',
            r'\bai\b', r'\bprediction\b', r'\bmodel\b', r'\bdataset\b',
            r'\bvisualization\b', r'\bstatistics\b', r'\bpandas\b',
            r'\btensorflow\b', r'\bpytorch\b'
        ],
        'web_app': [
            r'\bwebsite\b', r'\bweb\b', r'\bportal\b', r'\bdashboard\b',
            r'\bplatform\b', r'\be-commerce\b', r'\becommerce\b',
            r'\bblog\b', r'\bsocial\b', r'\bbrowser\b', r'\bonline\b'
        ]
    }
    
    # Count matches for each project type
    scores = {}
    for project_type, keywords in patterns.items():
        score = 0
        for pattern in keywords:
            if re.search(pattern, description_lower):
                score += 1
        scores[project_type] = score
    
    # Return the type with highest score, default to web_app
    if max(scores.values()) == 0:
        return 'web_app'  # Default fallback
    
    return max(scores, key=scores.get)

def compare_technologies(constraints):
    """
    Compare technologies based on user constraints
    
    Args:
        constraints (dict): User requirements (budget, team_size, project_description, priorities)
    
    Returns:
        list: Ranked technology recommendations with scores and explanations
    """
    tech_data = load_tech_data()
    
    # Infer project type from description if provided
    project_description = constraints.get('project_description', '')
    if project_description:
        project_type = infer_project_type(project_description)
        constraints['project_type'] = project_type  # Add inferred type to constraints
    else:
        project_type = constraints.get('project_type', 'web_app')
    
    # Handle both single priority and multiple priorities
    priorities = constraints.get('priorities', [])
    if not priorities:
        single_priority = constraints.get('priority', '')
        if single_priority:
            priorities = [single_priority]
    
    budget = constraints.get('budget', '')
    team_size = constraints.get('team_size', 1)
    
    # Determine which categories to compare based on project type
    categories = get_relevant_categories(project_type)
    
    recommendations = []
    
    for category in categories:
        if category in tech_data:
            for tech in tech_data[category]:
                score = calculate_score(tech, constraints)
                explanation = generate_explanation(tech, constraints, score)
                
                recommendations.append({
                    'name': tech['name'],
                    'category': category,
                    'score': score,
                    'pros': tech['pros'],
                    'cons': tech['cons'],
                    'best_for': tech['best_for'],
                    'explanation': explanation,
                    'learning_curve': tech['learning_curve'],
                    'scalability': tech['scalability'],
                    'inferred_project_type': project_type  # Include for debugging
                })
    
    # Sort by score (highest first)
    recommendations.sort(key=lambda x: x['score'], reverse=True)
    
    return recommendations

def get_relevant_categories(project_type):
    """Determine which tech categories are relevant for the project type"""
    category_map = {
        'web_app': ['frontend', 'backend', 'database'],
        'mobile_app': ['frontend', 'backend', 'database'],
        'api': ['backend', 'database'],
        'data_science': ['backend', 'database']
    }
    return category_map.get(project_type, ['frontend', 'backend', 'database'])

def calculate_score(tech, constraints):
    """
    Calculate compatibility score for a technology based on constraints
    Supports multiple priorities with weighted scoring
    
    Args:
        tech (dict): Technology details
        constraints (dict): User constraints
    
    Returns:
        int: Score from 0-100
    """
    score = 50  # Base score
    
    # Handle both single priority (backward compatibility) and multiple priorities
    priorities = constraints.get('priorities', [])
    if not priorities:
        # Fallback to single priority if priorities array is empty
        single_priority = constraints.get('priority', '')
        if single_priority:
            priorities = [single_priority]
    
    budget = constraints.get('budget', '')
    team_size = constraints.get('team_size', 1)
    
    # Calculate bonus per priority (distribute points across selected priorities)
    num_priorities = len(priorities) if priorities else 1
    priority_weight = 20 / num_priorities  # Distribute 20 points across priorities
    
    # Priority-based scoring
    for priority in priorities:
        if priority == 'learning':
            if tech['learning_curve'] == 'easy':
                score += priority_weight * 1.25
            elif tech['learning_curve'] == 'medium':
                score += priority_weight * 0.5
            else:
                score -= priority_weight * 0.5
        
        elif priority == 'scalability':
            if tech['scalability'] == 'high':
                score += priority_weight * 1.25
            elif tech['scalability'] == 'medium':
                score += priority_weight * 0.5
            else:
                score -= priority_weight * 0.25
        
        elif priority == 'speed':
            # Technologies with easy learning curves enable faster development
            if tech['learning_curve'] == 'easy':
                score += priority_weight * 1.0
            elif tech['learning_curve'] == 'medium':
                score += priority_weight * 0.5
        
        elif priority == 'cost':
            # All free options get a boost for low budget
            if tech['cost'] == 'free':
                score += priority_weight * 0.75
        
        elif priority == 'performance':
            # Assume certain techs are better for performance (can be expanded)
            if tech['scalability'] == 'high':
                score += priority_weight * 0.8
        
        elif priority == 'security':
            # Mature technologies tend to be more secure
            if tech['learning_curve'] == 'medium':  # More mature
                score += priority_weight * 0.6
        
        elif priority == 'community':
            # Popular techs have better community support
            # Using scalability as proxy for popularity
            if tech['scalability'] == 'high':
                score += priority_weight * 0.7
        
        elif priority == 'flexibility':
            # Technologies with medium complexity offer good flexibility
            if tech['learning_curve'] == 'medium':
                score += priority_weight * 0.8
            elif tech['learning_curve'] == 'easy':
                score += priority_weight * 0.4
    
    # Budget considerations
    if budget == 'low':
        if tech['cost'] == 'free':
            score += 10
        if tech['learning_curve'] == 'easy':
            score += 5  # Easier to learn = less training cost
    
    elif budget == 'high':
        if tech['scalability'] == 'high':
            score += 10
    
    # Team size considerations
    if team_size <= 3:
        # Small teams benefit from easier technologies
        if tech['learning_curve'] == 'easy':
            score += 10
    else:
        # Larger teams can handle more complex tech
        if tech['scalability'] == 'high':
            score += 10
    
    # Ensure score stays within 0-100 range
    return max(0, min(100, int(score)))

def generate_explanation(tech, constraints, score):
    """
    Generate a human-readable explanation for why this tech was recommended
    
    Args:
        tech (dict): Technology details
        constraints (dict): User constraints
        score (int): Calculated score
    
    Returns:
        str: Explanation text
    """
    # Handle both single priority and multiple priorities
    priorities = constraints.get('priorities', [])
    if not priorities:
        single_priority = constraints.get('priority', '')
        if single_priority:
            priorities = [single_priority]
    
    budget = constraints.get('budget', '')
    team_size = constraints.get('team_size', 1)
    
    explanations = []
    
    # Priority-based explanations
    priority_explanations = {
        'learning': ("has an easy learning curve", tech['learning_curve'] == 'easy'),
        'scalability': ("offers excellent scalability", tech['scalability'] == 'high'),
        'speed': ("enables rapid development", tech['learning_curve'] == 'easy'),
        'cost': ("is completely free", tech['cost'] == 'free'),
        'performance': ("delivers strong performance", tech['scalability'] == 'high'),
        'security': ("provides robust security features", tech['learning_curve'] == 'medium'),
        'community': ("has strong community support", tech['scalability'] == 'high'),
        'flexibility': ("offers great flexibility", tech['learning_curve'] in ['easy', 'medium'])
    }
    
    # Add explanations for matched priorities
    for priority in priorities:
        if priority in priority_explanations:
            explanation, condition = priority_explanations[priority]
            if condition:
                explanations.append(explanation)
    
    # Budget considerations
    if budget == 'low' and tech['cost'] == 'free':
        explanations.append("fits your budget constraints")
    
    # Team size considerations
    if team_size <= 3 and tech['learning_curve'] == 'easy':
        explanations.append("works well for small teams")
    elif team_size > 3 and tech['scalability'] == 'high':
        explanations.append("scales well for larger team collaboration")
    
    # Build final explanation
    if explanations:
        base = f"{tech['name']} {explanations[0]}"
        if len(explanations) > 1:
            base += f", {explanations[1]}"
        if len(explanations) > 2:
            base += f", and {explanations[2]}"
        return base + "."
    else:
        return f"{tech['name']} is a solid choice for your project."

def get_trade_offs(recommendations):
    """
    Generate trade-off analysis between top recommendations within each category
    
    Args:
        recommendations (list): List of technology recommendations
    
    Returns:
        dict: Trade-off summaries by category
    """
    if len(recommendations) < 2:
        return {}
    
    # Group recommendations by category
    by_category = {}
    for rec in recommendations:
        category = rec['category']
        if category not in by_category:
            by_category[category] = []
        by_category[category].append(rec)
    
    # Generate trade-offs for each category
    trade_offs = {}
    
    for category, recs in by_category.items():
        if len(recs) < 2:
            continue  # Skip if only one option in category
        
        # Sort by score to get top 2
        recs.sort(key=lambda x: x['score'], reverse=True)
        top1 = recs[0]
        top2 = recs[1]
        
        # Generate category-specific trade-off
        trade_off_text = generate_category_tradeoff(top1, top2, category)
        
        if trade_off_text:
            category_name = category.replace('_', ' ').title()
            trade_offs[category_name] = trade_off_text
    
    return trade_offs

def generate_category_tradeoff(tech1, tech2, category):
    """
    Generate a detailed trade-off comparison between two technologies in the same category
    
    Args:
        tech1 (dict): First technology (higher score)
        tech2 (dict): Second technology (lower score)
        category (str): Category name
    
    Returns:
        str: Trade-off explanation
    """
    comparisons = []
    
    # Compare learning curves
    if tech1['learning_curve'] != tech2['learning_curve']:
        learning_map = {'easy': 1, 'medium': 2, 'hard': 3}
        if learning_map.get(tech1['learning_curve'], 2) < learning_map.get(tech2['learning_curve'], 2):
            comparisons.append(f"{tech1['name']} is easier to learn")
        else:
            comparisons.append(f"{tech2['name']} is easier to learn")
    
    # Compare scalability
    if tech1['scalability'] != tech2['scalability']:
        scalability_map = {'low': 1, 'medium': 2, 'high': 3}
        if scalability_map.get(tech1['scalability'], 2) > scalability_map.get(tech2['scalability'], 2):
            comparisons.append(f"{tech1['name']} offers better scalability")
        else:
            comparisons.append(f"{tech2['name']} offers better scalability")
    
    # Build the trade-off text
    if comparisons:
        if len(comparisons) == 1:
            return f"**{tech1['name']} vs {tech2['name']}**: {comparisons[0]}."
        else:
            return f"**{tech1['name']} vs {tech2['name']}**: {comparisons[0]}, while {comparisons[1]}."
    
    # If no clear differences, provide a generic comparison
    return f"**{tech1['name']} vs {tech2['name']}**: Both are solid choices with similar characteristics. {tech1['name']} scored slightly higher based on your priorities."
