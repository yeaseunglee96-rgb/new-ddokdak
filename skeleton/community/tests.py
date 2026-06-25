from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from .models import Comment, Post


User = get_user_model()


class CommunityApiTests(APITestCase):
    def setUp(self):
        self.author = User.objects.create_user(
            username='author',
            password='test-password',
            nickname='작성자',
            knowledge_score=0.8,
        )
        self.other = User.objects.create_user(
            username='other',
            password='test-password',
            nickname='다른 사용자',
            knowledge_score=0.3,
        )

    def test_post_crud_preserves_mastery_snapshot_and_owner_permission(self):
        self.client.force_authenticate(self.author)
        response = self.client.post('/community/api/posts/', {
            'asset_id': 'gold',
            'post_type': 'discussion',
            'title': '금 투자 경험',
            'content': '분할 매수 경험을 공유합니다.',
        }, format='json')
        self.assertEqual(response.status_code, 201)
        post_id = response.data['id']
        self.assertEqual(response.data['author_mastery_snapshot'], 0.8)

        self.client.force_authenticate(self.other)
        denied = self.client.patch(
            f'/community/api/posts/{post_id}/',
            {'title': '권한 없는 수정'},
            format='json',
        )
        self.assertEqual(denied.status_code, 403)

    def test_comment_owner_permission(self):
        post = Post.objects.create(
            asset_id='gold',
            title='게시글',
            content='내용',
            author=self.author,
            author_mastery_snapshot=0.8,
        )
        self.client.force_authenticate(self.other)
        response = self.client.post('/community/api/comments/', {
            'post': post.id,
            'content': '댓글입니다.',
        }, format='json')
        self.assertEqual(response.status_code, 201)
        comment = Comment.objects.get()
        self.assertEqual(comment.author_mastery_snapshot, 0.3)

        self.client.force_authenticate(self.author)
        denied = self.client.delete(f'/community/api/comments/{comment.id}/')
        self.assertEqual(denied.status_code, 403)

    def test_poll_requires_mastery_and_vote_is_upserted(self):
        self.client.force_authenticate(self.other)
        denied = self.client.post('/community/api/posts/', {
            'asset_id': 'gold',
            'post_type': 'poll',
            'title': '금 매수 의견',
            'content': '근거를 공유합니다.',
            'poll_question': '지금 금을 매수할까요?',
        }, format='json')
        self.assertEqual(denied.status_code, 400)

        self.client.force_authenticate(self.author)
        created = self.client.post('/community/api/posts/', {
            'asset_id': 'gold',
            'post_type': 'poll',
            'title': '금 매수 의견',
            'content': '근거를 공유합니다.',
            'poll_question': '지금 금을 매수할까요?',
        }, format='json')
        self.assertEqual(created.status_code, 201)
        poll_id = created.data['poll']['id']

        first = self.client.post(
            f'/community/api/polls/{poll_id}/vote/',
            {'choice': 'agree'},
            format='json',
        )
        second = self.client.post(
            f'/community/api/polls/{poll_id}/vote/',
            {'choice': 'disagree'},
            format='json',
        )
        self.assertEqual(first.status_code, 200)
        self.assertEqual(second.data['total_votes'], 1)
        self.assertEqual(second.data['my_choice'], 'disagree')
