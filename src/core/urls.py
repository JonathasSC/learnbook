from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('i18n/', include('django.conf.urls.i18n')),
    path("account/", include("apps.account.urls")),
    path("institutional/", include("apps.institutional.urls")),
    path('', include("apps.common.urls")),
    path('', include('apps.network.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
