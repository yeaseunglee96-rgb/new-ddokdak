from rest_framework import serializers
from django.contrib.auth import get_user_model

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False, allow_blank=True, min_length=8)

    class Meta:
        model = User
        fields = [
            'id', 'username', 'nickname', 'interest_stocks', 'profile_image', 'points', 'level',
            'has_pet', 'pet_name', 'date_joined', 'age', 'investment_experience', 'knowledge_score',
            'diagnostic_level', 'diagnostic_score',
            'password',
        ]
        read_only_fields = ['points', 'level', 'has_pet', 'date_joined', 'knowledge_score',
                            'diagnostic_level', 'diagnostic_score']

    def update(self, instance, validated_data):
        password = validated_data.pop('password', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password:
            instance.set_password(password)
        instance.save()
        return instance


class SignupSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    email = serializers.EmailField(required=True)

    class Meta:
        model = User
        fields = [
            'email', 'password', 'nickname', 'age',
            'investment_experience', 'interest_stocks', 'profile_image',
        ]

    def validate_email(self, value):
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError('이미 가입된 이메일입니다.')
        return value

    def create(self, validated_data):
        # 회원가입 ID는 이메일로 통일한다 — username 필드를 별도로 받지 않고 이메일을 그대로 저장한다
        # (로그인/프로필 라우팅 등 기존 username 기반 코드는 그대로 동작).
        email = validated_data['email']
        user = User.objects.create_user(
            username=email,
            email=email,
            password=validated_data['password'],
            nickname=validated_data.get('nickname', ''),
            age=validated_data.get('age'),
            investment_experience=validated_data.get('investment_experience', '초보'),
            interest_stocks=validated_data.get('interest_stocks', ''),
            profile_image=validated_data.get('profile_image'),
        )
        return user
