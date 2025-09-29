from django.contrib import admin
from django.urls import path, include

from rest_framework.authtoken import views

urlpatterns = [
    path('api-auth-token/', views.obtain_auth_token),
    path('api/v1/', include('tasks.urls')),
    path('admin/', admin.site.urls),
]
