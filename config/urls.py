from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from dashboard.views import landing
urlpatterns=[path("admin/",admin.site.urls),path("",landing,name="landing"),path("accounts/",include("accounts.urls")),path("dashboard/",include("dashboard.urls")),path("qr/",include("qr_codes.urls")),path("analytics/",include("analytics.urls")),path("bulk/",include("bulk_generator.urls"))]
if settings.DEBUG: urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
