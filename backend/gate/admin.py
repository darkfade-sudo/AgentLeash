from django.contrib import admin
from .models import Agent, Rule, ActionRequest

admin.site.register(Agent)
admin.site.register(Rule)
admin.site.register(ActionRequest)
