from rest_framework import serializers
from .models import Connect4Game

class Connect4GameSerializer(serializers.ModelSerializer):
    board = serializers.SerializerMethodField()
    move_history = serializers.SerializerMethodField()
    evaluation_values = serializers.SerializerMethodField()
    
    class Meta:
        model = Connect4Game
        fields = [
            'id', 'game_type', 'difficulty', 'current_player',
            'is_finished', 'winner', 'board', 'move_history',
            'created_at', 'max_depth', 'step_mode',
            'evaluation_values'
        ]
    
    def get_board(self, obj):
        return obj.get_board()
        
    def get_move_history(self, obj):
        return obj.get_move_history()
        
    def get_evaluation_values(self, obj):
        return obj.get_evaluation_values() if obj.step_mode else None

class GameMoveSerializer(serializers.Serializer):
    column = serializers.IntegerField(min_value=0, max_value=6)

class FileUploadSerializer(serializers.Serializer):
    file_content = serializers.CharField()