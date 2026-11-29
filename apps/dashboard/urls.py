from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.overview, name='overview'),
    # Resources
    path('resources/', views.resources_list, name='resources_list'),
    path('resources/create/', views.resource_create, name='resource_create'),
    path('resources/<str:resource_id>/edit/', views.resource_edit, name='resource_edit'),
    path('resources/<str:resource_id>/delete/', views.resource_delete, name='resource_delete'),
    # Articles
    path('articles/', views.articles_list, name='articles_list'),
    path('articles/create/', views.article_create, name='article_create'),
    path('articles/<str:article_id>/edit/', views.article_edit, name='article_edit'),
    path('articles/<str:article_id>/delete/', views.article_delete, name='article_delete'),
    # Media
    path('media/', views.media_list, name='media_list'),
    path('media/create/', views.media_create, name='media_create'),
    path('media/<str:media_id>/edit/', views.media_edit, name='media_edit'),
    path('media/<str:media_id>/delete/', views.media_delete, name='media_delete'),
    # News
    path('news/', views.news_list, name='news_list'),
    path('news/create/', views.news_create, name='news_create'),
    path('news/<str:news_id>/edit/', views.news_edit, name='news_edit'),
    path('news/<str:news_id>/delete/', views.news_delete, name='news_delete'),
    # Categories
    path('categories/', views.categories_list, name='categories_list'),
    # Users
    path('users/', views.users_list, name='users_list'),
    # Feedback
    path('feedback/', views.feedback_list, name='feedback_list'),
    # Audit
    path('audit/', views.audit_log, name='audit_log'),
    # Settings
    path('settings/', views.settings_view, name='settings'),
]
