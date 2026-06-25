from django.contrib import messages
from django.shortcuts import render, get_object_or_404, redirect
from django.views.decorators.http import require_http_methods
from django.contrib.auth.decorators import login_required
from .utils import load_assets, get_asset_by_id
from .models import Post
from .llm import is_inappropriate, analyze_investment_style

# DRF imports
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework.response import Response
from rest_framework import status
from .serializers import PostSerializer


def asset_list(request):
    """금융 자산 리스트 (JSON에서 로드)"""
    assets = load_assets()
    context = {"assets": assets}
    return render(request, "community/asset_list.html", context)


def board(request, asset_id):
    """해당 자산의 토론 게시판 (게시글 목록)"""
    asset = get_asset_by_id(asset_id)
    if not asset:
        return render(request, "community/404.html", status=404)
    posts = Post.objects.filter(asset_id=asset_id)
    context = {"asset": asset, "posts": posts}
    return render(request, "community/board.html", context)


def post_detail(request, asset_id, post_id):
    """게시글 상세"""
    asset = get_asset_by_id(asset_id)
    if not asset:
        return render(request, "community/404.html", status=404)
    post = get_object_or_404(Post, id=post_id, asset_id=asset_id)
    context = {"asset": asset, "post": post}
    return render(request, "community/post_detail.html", context)


@login_required
@require_http_methods(["GET", "POST"])
def post_create(request, asset_id):
    """게시글 작성"""
    asset = get_asset_by_id(asset_id)
    if not asset:
        return render(request, "community/404.html", status=404)

    if request.method == "POST":
        title = request.POST.get("title", "").strip()
        content = request.POST.get("content", "").strip()

        if title and content:
            # [심화] LLM 부적절 댓글 필터링
            if is_inappropriate(title) or is_inappropriate(content):
                messages.error(request, "부적절한 내용이 포함되어 있습니다. 수정 후 다시 등록해 주세요.")
                context = {"asset": asset, "title": title, "content": content}
                return render(request, "community/post_form.html", context)

            Post.objects.create(
                asset_id=asset_id,
                title=title,
                content=content,
                author=request.user,
            )
            return redirect("community:board", asset_id=asset_id)
    context = {"asset": asset}
    return render(request, "community/post_form.html", context)


@login_required
@require_http_methods(["GET", "POST"])
def post_update(request, asset_id, post_id):
    """게시글 수정"""
    asset = get_asset_by_id(asset_id)
    if not asset:
        return render(request, "community/404.html", status=404)
        
    post = get_object_or_404(Post, id=post_id, asset_id=asset_id)
    
    # 작성자 본인 확인
    if post.author != request.user:
        messages.error(request, "수정 권한이 없습니다.")
        return redirect("community:post_detail", asset_id=asset_id, post_id=post.id)

    if request.method == "POST":
        title = request.POST.get("title", "").strip()
        content = request.POST.get("content", "").strip()
        if title and content:
            # [심화] LLM 부적절 댓글 필터링
            if is_inappropriate(title) or is_inappropriate(content):
                messages.error(request, "부적절한 내용이 포함되어 있습니다. 수정 후 다시 저장해 주세요.")
                context = {
                    "asset": asset,
                    "post": post,
                    "title": title,
                    "content": content,
                    "is_edit": True,
                }
                return render(request, "community/post_form.html", context)
                
            post.title = title
            post.content = content
            post.save()
            return redirect("community:post_detail", asset_id=asset_id, post_id=post.id)

    context = {
        "asset": asset,
        "post": post,
        "title": post.title,
        "content": post.content,
        "is_edit": True,
    }
    return render(request, "community/post_form.html", context)


@login_required
@require_http_methods(["POST"])
def post_delete(request, asset_id, post_id):
    """게시글 삭제"""
    post = get_object_or_404(Post, id=post_id, asset_id=asset_id)
    
    # 작성자 본인 확인
    if post.author != request.user:
        messages.error(request, "삭제 권한이 없습니다.")
        return redirect("community:post_detail", asset_id=asset_id, post_id=post.id)
        
    post.delete()
    messages.success(request, "게시글이 삭제되었습니다.")
    return redirect("community:board", asset_id=asset_id)

@login_required
def investment_analysis(request, username):
    """[심화] 사용자 게시글 기반 투자 성향 분석"""
    from django.contrib.auth import get_user_model
    User = get_user_model()
    person = get_object_or_404(User, username=username)
    
    posts = person.posts.all()
    analysis_result = analyze_investment_style(posts)
    
    context = {
        "person": person,
        "analysis_result": analysis_result,
        "post_count": posts.count(),
    }
    return render(request, "community/investment_analysis.html", context)


# --- API Views for Vue.js Frontend ---

@api_view(['GET'])
def api_asset_list(request):
    """금융 자산 리스트 API"""
    assets = load_assets()
    return Response(assets)


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticatedOrReadOnly])
def api_board(request, asset_id):
    """해당 자산의 게시글 목록 및 작성 API"""
    asset = get_asset_by_id(asset_id)
    if not asset:
        return Response({"error": "Asset not found"}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        posts = Post.objects.filter(asset_id=asset_id)
        serializer = PostSerializer(posts, many=True)
        return Response({
            "asset": asset,
            "posts": serializer.data
        })

    elif request.method == 'POST':
        title = request.data.get("title", "").strip()
        content = request.data.get("content", "").strip()

        if not title or not content:
            return Response({"error": "Title and content are required"}, status=status.HTTP_400_BAD_REQUEST)

        # [심화] LLM 부적절 댓글 필터링
        if is_inappropriate(title) or is_inappropriate(content):
            return Response({"error": "Inappropriate content detected"}, status=status.HTTP_400_BAD_REQUEST)

        serializer = PostSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(author=request.user, asset_id=asset_id)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([IsAuthenticatedOrReadOnly])
def api_post_detail(request, asset_id, post_id):
    """게시글 상세, 수정, 삭제 API"""
    post = get_object_or_404(Post, id=post_id, asset_id=asset_id)

    if request.method == 'GET':
        serializer = PostSerializer(post)
        return Response(serializer.data)

    elif request.method == 'PUT':
        # 작성자 본인 확인
        if post.author != request.user:
            return Response({"error": "Permission denied"}, status=status.HTTP_403_FORBIDDEN)

        title = request.data.get("title", "").strip()
        content = request.data.get("content", "").strip()

        if title and content:
            # [심화] LLM 부적절 댓글 필터링
            if is_inappropriate(title) or is_inappropriate(content):
                return Response({"error": "Inappropriate content detected"}, status=status.HTTP_400_BAD_REQUEST)

        serializer = PostSerializer(post, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == 'DELETE':
        # 작성자 본인 확인
        if post.author != request.user:
            return Response({"error": "Permission denied"}, status=status.HTTP_403_FORBIDDEN)
            
        post.delete()
        return Response({"message": "Post deleted successfully"}, status=status.HTTP_204_NO_CONTENT)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def api_investment_analysis(request, username):
    """[심화] 사용자 투자 성향 분석 API"""
    from django.contrib.auth import get_user_model
    User = get_user_model()
    person = get_object_or_404(User, username=username)
    
    posts = person.posts.all()
    analysis_result = analyze_investment_style(posts)
    
    return Response({
        "username": username,
        "analysis_result": analysis_result,
        "post_count": posts.count()
    })
