from rest_framework import serializers
from Remote_User.models import epilots_landing_type

class PredictionSerializer(serializers.ModelSerializer):
    class Meta:
        model = epilots_landing_type
        fields = '__all__'
