from collections import Counter
import json

from django.contrib.auth import get_user_model
from django.db import transaction
from rest_framework import serializers

from graph.models import Concept
from .models import Comment, DataCard, Poll, Post, Vote

User = get_user_model()


class AuthorSerializer(serializers.ModelSerializer):
    mastery_percent = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            'id', 'username', 'nickname', 'level', 'profile_image',
            'knowledge_score', 'mastery_percent',
        ]

    def get_mastery_percent(self, obj):
        return round((obj.knowledge_score or 0) * 100)


class DataCardSerializer(serializers.ModelSerializer):
    class Meta:
        model = DataCard
        fields = [
            'id', 'card_type', 'external_id', 'title', 'subtitle',
            'url', 'payload', 'created_at',
        ]
        read_only_fields = ['id', 'created_at']


class CommentSerializer(serializers.ModelSerializer):
    author = AuthorSerializer(read_only=True)
    is_owner = serializers.SerializerMethodField()

    class Meta:
        model = Comment
        fields = [
            'id', 'post', 'author', 'content', 'author_mastery_snapshot',
            'is_owner', 'created_at', 'updated_at',
        ]
        read_only_fields = [
            'author', 'author_mastery_snapshot', 'is_owner',
            'created_at', 'updated_at',
        ]

    def get_is_owner(self, obj):
        request = self.context.get('request')
        return bool(request and request.user.is_authenticated and obj.author_id == request.user.id)


class PollSerializer(serializers.ModelSerializer):
    results = serializers.SerializerMethodField()
    my_choice = serializers.SerializerMethodField()
    total_votes = serializers.SerializerMethodField()

    class Meta:
        model = Poll
        fields = [
            'id', 'question', 'closes_at', 'is_closed',
            'results', 'total_votes', 'my_choice',
        ]

    def get_total_votes(self, obj):
        return obj.votes.count()

    def get_results(self, obj):
        counts = Counter(obj.votes.values_list('choice', flat=True))
        total = sum(counts.values())
        return [
            {
                'choice': key,
                'label': label,
                'count': counts.get(key, 0),
                'percent': round(counts.get(key, 0) / total * 100, 1) if total else 0,
            }
            for key, label in Vote.CHOICES
        ]

    def get_my_choice(self, obj):
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return None
        return obj.votes.filter(voter=request.user).values_list('choice', flat=True).first()


class PostSerializer(serializers.ModelSerializer):
    author = AuthorSerializer(read_only=True)
    comments = CommentSerializer(many=True, read_only=True)
    data_cards = DataCardSerializer(many=True, required=False)
    poll = PollSerializer(read_only=True)
    poll_question = serializers.CharField(write_only=True, required=False, allow_blank=True)
    poll_closes_at = serializers.DateTimeField(write_only=True, required=False, allow_null=True)
    knowledge_tag_ids = serializers.PrimaryKeyRelatedField(
        source='knowledge_tags',
        queryset=Concept.objects.all(),
        many=True,
        required=False,
        write_only=True,
    )
    knowledge_tags = serializers.SerializerMethodField()
    is_owner = serializers.SerializerMethodField()
    comment_count = serializers.IntegerField(source='comments.count', read_only=True)
    like_count = serializers.IntegerField(source='likes.count', read_only=True)
    is_liked = serializers.SerializerMethodField()

    def to_internal_value(self, data):
        if hasattr(data, 'getlist'):
            data = {key: data.get(key) for key in data.keys()}
        elif hasattr(data, 'copy'):
            data = data.copy()
        for field in ('diagnosis_codes', 'knowledge_tag_ids', 'data_cards'):
            value = data.get(field)
            if isinstance(value, str):
                try:
                    data[field] = json.loads(value)
                except json.JSONDecodeError:
                    pass
        return super().to_internal_value(data)

    class Meta:
        model = Post
        fields = [
            'id', 'asset_id', 'post_type', 'title', 'content', 'image', 'author',
            'author_mastery_snapshot', 'diagnosis_codes', 'knowledge_tag_ids',
            'knowledge_tags', 'data_cards', 'poll', 'poll_question',
            'poll_closes_at', 'comments', 'comment_count', 'is_owner',
            'like_count', 'is_liked', 'view_count', 'created_at', 'updated_at',
        ]
        read_only_fields = [
            'author', 'author_mastery_snapshot', 'comments', 'comment_count',
            'like_count', 'is_liked', 'view_count', 'is_owner', 'created_at', 'updated_at',
        ]

    def get_knowledge_tags(self, obj):
        return [
            {'id': concept.id, 'name': concept.name, 'category': concept.category}
            for concept in obj.knowledge_tags.all()
        ]

    def get_is_owner(self, obj):
        request = self.context.get('request')
        return bool(request and request.user.is_authenticated and obj.author_id == request.user.id)

    def get_is_liked(self, obj):
        request = self.context.get('request')
        return bool(request and request.user.is_authenticated and obj.likes.filter(user=request.user).exists())

    def validate(self, attrs):
        request = self.context.get('request')
        post_type = attrs.get('post_type', getattr(self.instance, 'post_type', 'discussion'))
        poll_question = attrs.pop('poll_question', '')
        poll_closes_at = attrs.pop('poll_closes_at', None)

        if post_type == 'poll':
            if not request or request.user.knowledge_score < 0.6:
                raise serializers.ValidationError(
                    {'post_type': '투표 생성은 지식 건강도 60% 이상부터 가능합니다.'}
                )
            if not poll_question and not hasattr(self.instance, 'poll'):
                raise serializers.ValidationError({'poll_question': '투표 질문을 입력해 주세요.'})

        attrs['_poll_question'] = poll_question
        attrs['_poll_closes_at'] = poll_closes_at
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        cards = validated_data.pop('data_cards', [])
        knowledge_tags = validated_data.pop('knowledge_tags', [])
        poll_question = validated_data.pop('_poll_question', '')
        poll_closes_at = validated_data.pop('_poll_closes_at', None)
        post = Post.objects.create(**validated_data)
        post.knowledge_tags.set(knowledge_tags)
        DataCard.objects.bulk_create([DataCard(post=post, **card) for card in cards])
        if post.post_type == 'poll':
            Poll.objects.create(
                post=post,
                question=poll_question,
                closes_at=poll_closes_at,
            )
        return post

    @transaction.atomic
    def update(self, instance, validated_data):
        cards = validated_data.pop('data_cards', None)
        knowledge_tags = validated_data.pop('knowledge_tags', None)
        poll_question = validated_data.pop('_poll_question', '')
        poll_closes_at = validated_data.pop('_poll_closes_at', None)
        instance = super().update(instance, validated_data)
        if knowledge_tags is not None:
            instance.knowledge_tags.set(knowledge_tags)
        if cards is not None:
            instance.data_cards.all().delete()
            DataCard.objects.bulk_create([DataCard(post=instance, **card) for card in cards])
        if instance.post_type == 'poll' and hasattr(instance, 'poll'):
            if poll_question:
                instance.poll.question = poll_question
            instance.poll.closes_at = poll_closes_at
            instance.poll.save()
        return instance


class VoteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vote
        fields = ['choice']
