from django.contrib import admin

from .models import (
    Concept,
    ConceptRelationship,
    QuizAttempt,
    QuizOption,
    QuizQuestion,
    UserConceptKnowledge,
)

admin.site.register(Concept)
admin.site.register(ConceptRelationship)
admin.site.register(QuizQuestion)
admin.site.register(QuizOption)
admin.site.register(QuizAttempt)
admin.site.register(UserConceptKnowledge)
