from flask import Flask, render_template, request, jsonify
from config import Config
from api.decision_engine import compare_technologies, get_trade_offs

app = Flask(__name__)
app.config.from_object(Config)

@app.route('/')
def home():
    """Home page with input form"""
    return render_template('index.html')

@app.route('/compare', methods=['POST'])
def compare():
    """API endpoint for tech stack comparison"""
    try:
        data = request.get_json()
        
        # Validate input
        if not data:
            return jsonify({'status': 'error', 'message': 'No data provided'}), 400
        
        # Get recommendations from decision engine
        recommendations = compare_technologies(data)
        
        # Get inferred project type from first recommendation (they all have the same)
        inferred_type = recommendations[0].get('inferred_project_type', 'web_app') if recommendations else 'web_app'
        
        # Group recommendations by category
        categories = {}
        for rec in recommendations:
            category = rec['category']
            if category not in categories:
                categories[category] = []
            categories[category].append(rec)
        
        # Sort each category by score (highest first) and format
        grouped_recommendations = {}
        for category, recs in categories.items():
            # Sort by score descending
            recs.sort(key=lambda x: x['score'], reverse=True)
            
            # Format recommendations
            formatted_recs = []
            for rec in recs:
                formatted_recs.append({
                    'name': rec['name'],
                    'category': rec['category'].replace('_', ' ').title(),
                    'score': rec['score'],
                    'reason': rec['explanation'],
                    'pros': rec['pros'],
                    'cons': rec['cons'],
                    'best_for': rec['best_for'],
                    'learning_curve': rec['learning_curve'].title(),
                    'scalability': rec['scalability'].title()
                })
            
            grouped_recommendations[category.replace('_', ' ').title()] = formatted_recs
        
        # Generate trade-off analysis (category-specific)
        trade_offs = get_trade_offs(recommendations)
        
        # Map project type to readable name
        project_type_names = {
            'web_app': 'Web Application',
            'mobile_app': 'Mobile App',
            'api': 'API/Backend Service',
            'data_science': 'Data Science Project'
        }
        
        response = {
            'status': 'success',
            'recommendations_by_category': grouped_recommendations,
            'trade_offs_by_category': trade_offs,  # Changed from single trade_offs
            'total_options_analyzed': len(recommendations),
            'inferred_project_type': project_type_names.get(inferred_type, inferred_type)
        }
        
        return jsonify(response)
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'An error occurred: {str(e)}'
        }), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
