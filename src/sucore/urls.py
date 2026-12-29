"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.http import HttpRequest, JsonResponse
from django.urls import include, path

from su_auth.views.auth import LoginView, LogoutView, RefreshView
from sucore.me_view import MeView


def health(request: HttpRequest) -> JsonResponse:
    return JsonResponse({'status': 'ok'})


urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/v1/health/', health, name='health'),
    path('api/v1/auth/token/', LoginView.as_view(), name='token_obtain_pair'),
    path('api/v1/auth/token/refresh/', RefreshView.as_view(), name='token_refresh'),
    path('api/v1/auth/logout/', LogoutView.as_view(), name='logout'),
    path('api/v1/member/', include('su_accounts.urls')),
    path('api/v1/member/imports/', include('su_statements.urls')),
    path('api/v1/me/', MeView.as_view(), name='me'),
    path('api/v1/admin/', include('su_statements.admin_urls')),
    path('api/v1/member/projections/', include('su_projections.urls')),
]
