from rest_framework                 import generics, status, permissions
from rest_framework.views           import APIView
from rest_framework.response        import Response
from rest_framework.decorators      import api_view, permission_classes
from rest_framework.permissions     import IsAuthenticated, AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth            import authenticate
from django.contrib.auth.models     import User
from django.db.models               import Count, Avg

from waste_app.models   import WasteRecord
from waste_app.ml_model import predict_strategy, ACCURACY
from .serializers       import (
    UserSerializer, RegisterSerializer,
    WasteRecordSerializer, PredictInputSerializer,
)


# ─────────────────────────────────────────────────────────────────────────────
# AUTH ENDPOINTS
# ─────────────────────────────────────────────────────────────────────────────

class RegisterAPIView(APIView):
    """
    POST /api/auth/register/
    Body: { username, email, first_name, last_name, password, password2 }
    Returns: { user, access, refresh }
    """
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user    = serializer.save()
            refresh = RefreshToken.for_user(user)
            return Response({
                'user':    UserSerializer(user).data,
                'access':  str(refresh.access_token),
                'refresh': str(refresh),
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginAPIView(APIView):
    """
    POST /api/auth/login/
    Body: { username, password }
    Returns: { user, access, refresh }
    """
    permission_classes = [AllowAny]

    def post(self, request):
        username = request.data.get('username', '').strip()
        password = request.data.get('password', '')

        if not username or not password:
            return Response(
                {'error': 'Username and password are required.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        user = authenticate(request, username=username, password=password)
        if user is None:
            return Response(
                {'error': 'Invalid credentials.'},
                status=status.HTTP_401_UNAUTHORIZED
            )

        refresh = RefreshToken.for_user(user)
        return Response({
            'user':    UserSerializer(user).data,
            'access':  str(refresh.access_token),
            'refresh': str(refresh),
        })


class LogoutAPIView(APIView):
    """
    POST /api/auth/logout/
    Body: { refresh }   — blacklists the refresh token
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            token = RefreshToken(request.data['refresh'])
            token.blacklist()
            return Response({'message': 'Logged out successfully.'})
        except Exception:
            return Response({'error': 'Invalid token.'}, status=status.HTTP_400_BAD_REQUEST)


class MeAPIView(generics.RetrieveUpdateAPIView):
    """
    GET  /api/auth/me/  — current user profile
    PUT  /api/auth/me/  — update profile
    """
    serializer_class   = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user


# ─────────────────────────────────────────────────────────────────────────────
# PREDICTION ENDPOINT
# ─────────────────────────────────────────────────────────────────────────────

class PredictAPIView(APIView):
    """
    POST /api/predict/
    Accepts production parameters, runs LDA model,
    saves record, returns prediction + saved record.
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = PredictInputSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        d = serializer.validated_data
        strategy, meta, confidence = predict_strategy(
            raw_material         = d['raw_material'],
            production_process   = d['production_process'],
            material_quantity_kg = d['material_quantity_kg'],
            temperature_c        = d['temperature_c'],
            production_time_hr   = d['production_time_hr'],
            waste_type           = d['waste_type'],
            waste_quantity_kg    = d['waste_quantity_kg'],
            hazardous            = d['hazardous'],
            recyclable           = d['recyclable'],
        )

        record = WasteRecord.objects.create(
            user                 = request.user,
            raw_material         = d['raw_material'],
            production_process   = d['production_process'],
            material_quantity_kg = d['material_quantity_kg'],
            temperature_c        = d['temperature_c'],
            production_time_hr   = d['production_time_hr'],
            waste_type           = d['waste_type'],
            waste_quantity_kg    = d['waste_quantity_kg'],
            hazardous            = d['hazardous'],
            recyclable           = d['recyclable'],
            predicted_strategy   = strategy,
            confidence           = confidence,
            action_taken         = meta.get('action', ''),
        )

        return Response({
            'prediction': {
                'strategy':    strategy,
                'confidence':  confidence,
                'icon':        meta.get('icon', ''),
                'description': meta.get('description', ''),
                'action':      meta.get('action', ''),
            },
            'record': WasteRecordSerializer(record).data,
        }, status=status.HTTP_201_CREATED)


# ─────────────────────────────────────────────────────────────────────────────
# WASTE RECORDS CRUD
# ─────────────────────────────────────────────────────────────────────────────

class WasteRecordListAPIView(generics.ListAPIView):
    """
    GET /api/records/
    Returns paginated list of the current user's records.
    Supports ?strategy=RECYCLE filter.
    """
    serializer_class   = WasteRecordSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs       = WasteRecord.objects.filter(user=self.request.user)
        strategy = self.request.query_params.get('strategy')
        if strategy:
            qs = qs.filter(predicted_strategy=strategy.upper())
        return qs


class WasteRecordDetailAPIView(generics.RetrieveDestroyAPIView):
    """
    GET    /api/records/<id>/  — retrieve one record
    DELETE /api/records/<id>/  — delete one record
    """
    serializer_class   = WasteRecordSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return WasteRecord.objects.filter(user=self.request.user)


# ─────────────────────────────────────────────────────────────────────────────
# STATS ENDPOINT
# ─────────────────────────────────────────────────────────────────────────────

class StatsAPIView(APIView):
    """
    GET /api/stats/
    Returns model accuracy + the current user's prediction statistics.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        qs = WasteRecord.objects.filter(user=request.user)

        strategy_counts = dict(
            qs.values_list('predicted_strategy')
              .annotate(c=Count('id'))
              .values_list('predicted_strategy', 'c')
        )
        waste_counts = dict(
            qs.values_list('waste_type')
              .annotate(c=Count('id'))
              .values_list('waste_type', 'c')
        )
        avg_conf = qs.aggregate(Avg('confidence'))['confidence__avg'] or 0

        return Response({
            'model_accuracy':    ACCURACY,
            'total_predictions': qs.count(),
            'avg_confidence':    round(avg_conf, 1),
            'strategy_counts':   strategy_counts,
            'waste_type_counts': waste_counts,
        })
