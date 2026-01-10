"""Data models for tech stacks and comparisons"""

class Technology:
    """Represents a technology option"""
    
    def __init__(self, name, category, learning_curve, cost, scalability):
        self.name = name
        self.category = category
        self.learning_curve = learning_curve
        self.cost = cost
        self.scalability = scalability
    
    def to_dict(self):
        return {
            'name': self.name,
            'category': self.category,
            'learning_curve': self.learning_curve,
            'cost': self.cost,
            'scalability': self.scalability
        }

class Constraint:
    """Represents user constraints for decision-making"""
    
    def __init__(self, budget, team_size, timeline, priority):
        self.budget = budget
        self.team_size = team_size
        self.timeline = timeline
        self.priority = priority
