from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

urlpatterns = [
    path('connect4/move/', views.make_move, name='make_move'),
    path('solve', views.solve_puzzle, name='solve_puzzle'),
]