from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView

handler404 = 'django.views.defaults.page_not_found'
handler500 = 'django.views.defaults.server_error'

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('community/', include('community.urls')),
    path('quiz/', include('quiz.urls')),
    path('portfolio/', include('portfolio.urls')),
    path('etf/', include('etf.urls')),
    path('buddy/', include('buddy.urls')),
    path('graph/', include('graph.urls')),
    path('recommend/', include('recommend.urls')),
    path('finlife/', include('finlife.urls')),
    path('commodity/', include('commodity.urls')),
    path('maps/', include('maps.urls')),
    path('assets/api/', include('assets.urls')),
    path('chatbot/', include('chatbot.urls')),
    path('neuromap/api/', include('neuromap.urls')),

    path('', RedirectView.as_view(url='community/'), name='root_redirect'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
