from django.urls import path

from . import views

urlpatterns = [
    path('', views.test_list, name='test_list'),
    path('test/<slug:slug>/', views.test_detail, name='test_detail'),
    path('test/<slug:slug>/start/', views.test_start, name='test_start'),
    path('session/<int:session_id>/question/<int:q_index>/', views.test_question, name='test_question'),
    path('session/<int:session_id>/result/', views.test_result, name='test_result'),
]
