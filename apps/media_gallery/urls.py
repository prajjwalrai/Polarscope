from django.urls import path
from . import views

app_name = 'media_gallery'

urlpatterns = [
    path('', views.media_list, name='list'),
    path('<str:media_id>/', views.media_detail, name='detail'),
]
