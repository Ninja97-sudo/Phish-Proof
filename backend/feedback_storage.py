import json
import os
from datetime import datetime
from typing import List, Dict, Any

class FeedbackStorage:
    """Simple file-based feedback storage system"""
    
    def __init__(self, storage_file='feedback.json'):
        self.storage_file = storage_file
        self.ensure_storage_file()
    
    def ensure_storage_file(self):
        """Ensure the feedback storage file exists"""
        if not os.path.exists(self.storage_file):
            with open(self.storage_file, 'w') as f:
                json.dump([], f)
    
    def save_feedback(self, feedback_data: Dict[str, Any]) -> str:
        """Save feedback to storage"""
        try:
            # Load existing feedback
            with open(self.storage_file, 'r') as f:
                feedback_list = json.load(f)
            
            # Add new feedback with ID
            feedback_id = f"fb_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            feedback_entry = {
                'id': feedback_id,
                'url': feedback_data['url'],
                'predicted': feedback_data['predicted_classification'],
                'actual': feedback_data['user_classification'],
                'comment': feedback_data.get('comment', ''),
                'timestamp': datetime.now().isoformat(),
                'user_agent': feedback_data.get('user_agent', 'Unknown')
            }
            
            feedback_list.append(feedback_entry)
            
            # Save back to file
            with open(self.storage_file, 'w') as f:
                json.dump(feedback_list, f, indent=2)
            
            return feedback_id
            
        except Exception as e:
            raise Exception(f"Error saving feedback: {str(e)}")
    
    def get_all_feedback(self) -> List[Dict[str, Any]]:
        """Get all stored feedback"""
        try:
            with open(self.storage_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            return []
    
    def get_feedback_by_id(self, feedback_id: str) -> Dict[str, Any]:
        """Get specific feedback by ID"""
        feedback_list = self.get_all_feedback()
        for feedback in feedback_list:
            if feedback.get('id') == feedback_id:
                return feedback
        return None
    
    def get_feedback_stats(self) -> Dict[str, Any]:
        """Get feedback statistics"""
        feedback_list = self.get_all_feedback()
        
        if not feedback_list:
            return {
                'total_feedback': 0,
                'correct_predictions': 0,
                'incorrect_predictions': 0,
                'accuracy': 0.0
            }
        
        total = len(feedback_list)
        correct = sum(1 for f in feedback_list if f['predicted'] == f['actual'])
        incorrect = total - correct
        
        return {
            'total_feedback': total,
            'correct_predictions': correct,
            'incorrect_predictions': incorrect,
            'accuracy': (correct / total) * 100 if total > 0 else 0.0
        }
    
    def delete_feedback(self, feedback_id: str) -> bool:
        """Delete specific feedback by ID"""
        try:
            feedback_list = self.get_all_feedback()
            original_length = len(feedback_list)
            
            feedback_list = [f for f in feedback_list if f.get('id') != feedback_id]
            
            if len(feedback_list) < original_length:
                with open(self.storage_file, 'w') as f:
                    json.dump(feedback_list, f, indent=2)
                return True
            return False
            
        except Exception as e:
            return False
    
    def clear_all_feedback(self):
        """Clear all feedback (use with caution)"""
        try:
            with open(self.storage_file, 'w') as f:
                json.dump([], f)
            return True
        except Exception as e:
            return False 