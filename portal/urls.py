from django.contrib import admin
from django.urls import include, path

admin.site.site_header = "BillingFreedom® Training — content admin"
admin.site.site_title = "BillingFreedom® Training"
admin.site.index_title = "Courses, videos and questions"

urlpatterns = [
    path("django-admin/", admin.site.urls),
    path("", include("training.urls")),
]
# Uploaded videos in MEDIA_ROOT are private and only reachable through /stream/ (see training/protect.py).

handler403 = "training.views.error_403"
handler404 = "training.views.error_404"
