from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include

from gapstar_test_django import settings

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/v1/', include('book_handler.urls')),     # url registered for sub app book handler

]+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

