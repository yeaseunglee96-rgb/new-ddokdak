from django.db.models import Count, Prefetch
from django.db.models import F
from django.shortcuts import get_object_or_404
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework.response import Response

from graph.models import Concept
from .llm import is_inappropriate
from .models import Comment, DataCard, Poll, Post, PostLike, Vote
from .permissions import IsOwnerOrReadOnly
from .serializers import (
    CommentSerializer,
    DataCardSerializer,
    PollSerializer,
    PostSerializer,
    VoteSerializer,
)


class PostViewSet(viewsets.ModelViewSet):
    """F1307 게시글 CRUD와 태그·데이터 카드·투표를 한 API에서 제공한다."""
    serializer_class = PostSerializer
    permission_classes = [IsAuthenticatedOrReadOnly, IsOwnerOrReadOnly]
    parser_classes = [JSONParser, MultiPartParser, FormParser]

    def get_queryset(self):
        queryset = (
            Post.objects.select_related('author')
            .annotate(like_total=Count('likes'))
            .prefetch_related(
                'knowledge_tags',
                'data_cards',
                Prefetch('comments', queryset=Comment.objects.select_related('author')),
                'poll__votes',
            )
        )
        asset_id = self.request.query_params.get('asset_id')
        post_type = self.request.query_params.get('post_type')
        diagnosis_code = self.request.query_params.get('diagnosis_code')
        if asset_id:
            queryset = queryset.filter(asset_id=asset_id)
        if post_type:
            queryset = queryset.filter(post_type=post_type)
        if diagnosis_code:
            queryset = queryset.filter(diagnosis_codes__contains=[diagnosis_code])
        return queryset

    def perform_create(self, serializer):
        title = serializer.validated_data.get('title', '')
        content = serializer.validated_data.get('content', '')
        if is_inappropriate(title) or is_inappropriate(content):
            from rest_framework.exceptions import ValidationError
            raise ValidationError({'detail': '부적절한 내용이 포함되어 있습니다.'})
        serializer.save(
            author=self.request.user,
            author_mastery_snapshot=self.request.user.knowledge_score or 0,
        )

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        Post.objects.filter(pk=instance.pk).update(view_count=F('view_count') + 1)
        instance.refresh_from_db()
        serializer = self.get_serializer(instance)
        return Response(serializer.data)

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def like(self, request, pk=None):
        post = self.get_object()
        like, created = PostLike.objects.get_or_create(post=post, user=request.user)
        if not created:
            like.delete()
        post.refresh_from_db()
        return Response({
            'is_liked': created,
            'like_count': post.likes.count(),
        })

    @action(detail=False, methods=['get'], url_path='diagnosis-tags')
    def diagnosis_tags(self, request):
        """지식 그래프 Concept를 게시글 진단 태그 선택지로 제공한다."""
        concepts = Concept.objects.order_by('category', 'name')
        return Response([
            {'id': item.id, 'code': f'{item.category}:{item.name}', 'name': item.name, 'category': item.category}
            for item in concepts
        ])


class CommentViewSet(viewsets.ModelViewSet):
    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticatedOrReadOnly, IsOwnerOrReadOnly]
    http_method_names = ['get', 'post', 'patch', 'delete', 'head', 'options']

    def get_queryset(self):
        queryset = Comment.objects.select_related('author', 'post')
        post_id = self.request.query_params.get('post')
        return queryset.filter(post_id=post_id) if post_id else queryset

    def perform_create(self, serializer):
        content = serializer.validated_data.get('content', '')
        if is_inappropriate(content):
            from rest_framework.exceptions import ValidationError
            raise ValidationError({'detail': '부적절한 내용이 포함되어 있습니다.'})
        serializer.save(
            author=self.request.user,
            author_mastery_snapshot=self.request.user.knowledge_score or 0,
        )


class PollViewSet(mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    queryset = Poll.objects.prefetch_related('votes')
    serializer_class = PollSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def vote(self, request, pk=None):
        poll = self.get_object()
        if poll.is_closed:
            return Response({'detail': '종료된 투표입니다.'}, status=status.HTTP_400_BAD_REQUEST)

        serializer = VoteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        Vote.objects.update_or_create(
            poll=poll,
            voter=request.user,
            defaults={
                'choice': serializer.validated_data['choice'],
                'mastery_snapshot': request.user.knowledge_score or 0,
            },
        )
        return Response(PollSerializer(poll, context={'request': request}).data)


class DataCardViewSet(viewsets.ReadOnlyModelViewSet):
    """첨부된 진단 카드 조회용. 생성·수정은 게시글 Serializer가 담당한다."""
    serializer_class = DataCardSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        queryset = DataCard.objects.all()
        post_id = self.request.query_params.get('post')
        return queryset.filter(post_id=post_id) if post_id else queryset.none()
