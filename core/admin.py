from django.contrib import admin
from .models import Teams, Players

admin.site.register([Teams, Players])
