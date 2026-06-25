from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .models import UserKnowledge, Concept, Relationship

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def api_knowledge_graph(request):
    """사용자의 지식 그래프 데이터 반환 API (전체 맵 기반)"""
    user = request.user
    all_concepts = Concept.objects.all()
    user_knowledges = {uk.concept_id: uk for uk in UserKnowledge.objects.filter(user=user)}
    
    # 1. 모든 노드 구성 (정복 여부 표시)
    nodes = {}
    for c in all_concepts:
        uk = user_knowledges.get(c.id)
        nodes[c.name] = {
            "name": c.name,
            "category": c.category,
            "mastery": uk.mastery_level if uk else 0.0,
            "attempts": uk.total_attempts if uk else 0,
            "description": c.description,
            "is_unlocked": uk is not None # 퀴즈를 한 번이라도 풀었는지 여부
        }
    
    # 2. 모든 관계 반환 (인사이트를 위한 로드맵)
    relationships = Relationship.objects.all().select_related('from_concept', 'to_concept')
    links = []
    for r in relationships:
        links.append({
            "source": r.from_concept.name,
            "target": r.to_concept.name,
            "type": r.relation_type
        })
        
    return Response({
        "nodes": nodes,
        "links": links,
        "score": user.knowledge_score
    })
