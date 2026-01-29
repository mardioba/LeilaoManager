from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # Apps
    path('users/', include('apps.users.urls')),
    path('auction/', include('apps.auction.urls')),
    path('shipping/', include('apps.shipping.urls')),
    path('messages/', include('apps.messaging.urls')),
    path('dashboard/', include('apps.dashboard.urls')),
    
    # Home
    path('', include('apps.auction.urls')),
]

# Debug toolbar
if settings.DEBUG:
    urlpatterns += [path('__debug__/', include('debug_toolbar.urls'))]

# Media files
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
