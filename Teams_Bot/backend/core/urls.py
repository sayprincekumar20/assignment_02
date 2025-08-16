from django.urls import path
from .import views

urlpatterns = [
    path("catalog/", views.catalog),
    path("logs/", views.logs),
    path("install/", views.install_direct),
    path("agent/", views.agent_entry),
]
