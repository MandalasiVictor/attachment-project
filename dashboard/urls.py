from django.urls import path
from .views import DashboardListView
from django.urls import path, include
from .views import DashboardListView, predict



urlpatterns = [
    path('home', DashboardListView.as_view(), name="dashboard"),
    path('predict/', predict, name='predict'),
    
]