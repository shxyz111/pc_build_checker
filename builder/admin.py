from django.contrib import admin
from .models import BuildItem, CompatibilityRule, Component, ComponentCategory, PCBuild


@admin.register(ComponentCategory)
class ComponentCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "code")
    search_fields = ("name", "code")


@admin.register(Component)
class ComponentAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "manufacturer", "price", "is_active")
    list_filter = ("category", "is_active", "manufacturer")
    search_fields = ("name", "manufacturer")


@admin.register(CompatibilityRule)
class CompatibilityRuleAdmin(admin.ModelAdmin):
    list_display = ("category_a", "category_b", "specification", "is_active")


class BuildItemInline(admin.TabularInline):
    model = BuildItem
    extra = 0


@admin.register(PCBuild)
class PCBuildAdmin(admin.ModelAdmin):
    list_display = ("name", "user", "budget", "created_at")
    inlines = [BuildItemInline]


@admin.register(BuildItem)
class BuildItemAdmin(admin.ModelAdmin):
    list_display = ("build", "component", "quantity")
