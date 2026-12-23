from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from .models import Profile, get_profile

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """The logged-in user plus their profile settings."""
    display_name = serializers.SerializerMethodField()
    theme = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['username', 'email', 'display_name', 'theme']

    def get_display_name(self, user):
        return get_profile(user).display_name or user.get_username()

    def get_theme(self, user):
        return get_profile(user).theme


class ProfileUpdateSerializer(serializers.Serializer):
    display_name = serializers.CharField(max_length=60, required=False, allow_blank=True)
    theme = serializers.ChoiceField(choices=[c[0] for c in Profile.THEMES], required=False)
    email = serializers.EmailField(required=False, allow_blank=True)


class RegisterSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=30)
    email = serializers.EmailField(required=False, allow_blank=True)
    password = serializers.CharField(write_only=True, style={'input_type': 'password'})

    def validate_username(self, value):
        if User.objects.filter(username__iexact=value).exists():
            raise serializers.ValidationError('This username is already taken.')
        return value

    def validate(self, attrs):
        candidate = User(username=attrs['username'], email=attrs.get('email', ''))
        validate_password(attrs['password'], candidate)
        return attrs

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(style={'input_type': 'password'})


class PasswordChangeSerializer(serializers.Serializer):
    current_password = serializers.CharField()
    new_password = serializers.CharField()

    def validate_current_password(self, value):
        if not self.context['request'].user.check_password(value):
            raise serializers.ValidationError('Current password is incorrect.')
        return value

    def validate_new_password(self, value):
        validate_password(value, self.context['request'].user)
        return value
