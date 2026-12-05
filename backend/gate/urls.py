from django.urls import path
from . import views

urlpatterns = [
    path('agents/', views.agents_list_create, name='agents_list_create'),
    path('agents/<int:pk>/', views.agent_detail, name='agent_detail'),
    path('agents/<int:pk>/rules/', views.agent_rules, name='agent_rules'),
    path('agents/<int:pk>/suggestions/', views.agent_suggestions, name='agent_suggestions'),
    path('rules/<int:pk>/', views.rule_detail, name='rule_detail'),
    path('actions/', views.actions_list, name='actions_list'),
    path('actions/<int:pk>/decide/', views.action_decide, name='action_decide'),
    path('simulate/', views.simulate_action, name='simulate_action'),
    path('stats/', views.stats_view, name='stats_view'),
    path('agent/request/', views.agent_request, name='agent_request'),
    path('agent/request/<int:pk>/', views.agent_request_detail, name='agent_request_detail'),
]
