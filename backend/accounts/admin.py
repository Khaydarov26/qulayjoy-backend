from django.contrib import admin
from .models import Profile, SubscriptionPlan, Subscription

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user","role","phone")
    search_fields = ("user__username","phone","user__email")

@admin.register(SubscriptionPlan)
class SubscriptionPlanAdmin(admin.ModelAdmin):
    list_display = ("get_name", "slug", "price_cents", "duration_days")
    search_fields = ("name_uz", "name_ru", "slug")
    
    def get_name(self, obj):
        return obj.get_name()
    get_name.short_description = "Name"

@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ("user","plan","start","end","is_active")
    list_filter = ("is_active","plan")
    search_fields = ("user__username","user__email")
