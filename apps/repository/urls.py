from django.urls import path
from . import views

app_name = 'repository'

urlpatterns = [
    path('', views.repository_list, name='list'),
    path('<str:resource_id>/', views.resource_detail, name='detail'),
    path('<str:resource_id>/bookmark/', views.toggle_bookmark, name='toggle_bookmark'),
]
