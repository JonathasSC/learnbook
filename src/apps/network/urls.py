from django.urls import path
from apps.network.views.home import HomeView


app_name = "network"

urlpatterns = [
    path('', HomeView.as_view(), name='home')
]
