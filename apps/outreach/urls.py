from django.urls import path
from . import views

app_name = 'outreach'

urlpatterns = [
    path('', views.explore_index, name='index'),
    path('topics/', views.explore_index, name='explore_index'),
    path('articles/<str:article_id>/', views.article_detail, name='article_detail'),
    path('<str:slug>/', views.topic_detail, name='topic_detail'),
]
