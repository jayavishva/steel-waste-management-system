from rest_framework import serializers
from django.contrib.auth.models import User
from waste_app.models import WasteRecord


# ── User Serializers ──────────────────────────────────────────────────────────
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model  = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'date_joined']
        read_only_fields = ['date_joined']


class RegisterSerializer(serializers.ModelSerializer):
    password  = serializers.CharField(write_only=True, min_length=8,
                    style={'input_type': 'password'})
    password2 = serializers.CharField(write_only=True, label='Confirm password',
                    style={'input_type': 'password'})

    class Meta:
        model  = User
        fields = ['username', 'email', 'first_name', 'last_name', 'password', 'password2']

    def validate(self, data):
        if data['password'] != data['password2']:
            raise serializers.ValidationError({'password': 'Passwords do not match.'})
        return data

    def create(self, validated_data):
        validated_data.pop('password2')
        return User.objects.create_user(**validated_data)


# ── WasteRecord Serializers ───────────────────────────────────────────────────
class WasteRecordSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model  = WasteRecord
        fields = [
            'id', 'username',
            'raw_material', 'production_process',
            'material_quantity_kg', 'temperature_c', 'production_time_hr',
            'waste_type', 'waste_quantity_kg',
            'hazardous', 'recyclable',
            'predicted_strategy', 'confidence', 'action_taken',
            'created_at',
        ]
        read_only_fields = ['predicted_strategy', 'confidence', 'action_taken', 'created_at', 'username']


class PredictInputSerializer(serializers.Serializer):
    """Input-only serializer used for the /api/predict/ endpoint."""
    RAW_MATERIAL_CHOICES = ['Iron Ore', 'Coal', 'Limestone', 'Steel Scrap', 'Coke']
    PROCESS_CHOICES      = ['Melting', 'Casting', 'Rolling', 'Heating', 'Cutting']
    WASTE_TYPE_CHOICES   = ['Slag', 'Dust', 'Scale', 'Metal Scrap', 'Ash']

    raw_material         = serializers.ChoiceField(choices=RAW_MATERIAL_CHOICES)
    production_process   = serializers.ChoiceField(choices=PROCESS_CHOICES)
    material_quantity_kg = serializers.FloatField(min_value=200, max_value=2000)
    temperature_c        = serializers.FloatField(min_value=300, max_value=1650)
    production_time_hr   = serializers.FloatField(min_value=0.5, max_value=12)
    waste_type           = serializers.ChoiceField(choices=WASTE_TYPE_CHOICES)
    waste_quantity_kg    = serializers.FloatField(min_value=1)
    hazardous            = serializers.BooleanField(default=False)
    recyclable           = serializers.BooleanField(default=False)


class StatsSerializer(serializers.Serializer):
    """Response shape for /api/stats/."""
    total_predictions = serializers.IntegerField()
    avg_confidence    = serializers.FloatField()
    strategy_counts   = serializers.DictField()
    model_accuracy    = serializers.FloatField()
