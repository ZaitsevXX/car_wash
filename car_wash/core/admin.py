from django.contrib import admin

from .models import Washer, Box, Service, Order, Client

admin.site.register(Client)
admin.site.register(Washer)
admin.site.register(Service)
admin.site.register(Box)
admin.site.register(Order)
