from django.contrib import admin
from .models import Category, Tour, Comment, Favorite, Order, OrderItem


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    prepopulated_fields = {'slug': ['name']}
    list_display = ['pk', 'name']


@admin.register(Tour)
class TourAdmin(admin.ModelAdmin):
    prepopulated_fields = {'slug': ['title']}
    list_display = ['title', 'price', 'category', 'in_stock']
    list_filter = ['category', 'in_stock']


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['author', 'tour', 'is_deleted']
    list_filter = ['is_deleted']


@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ['user', 'tour']


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['pk', 'user', 'is_completed']
    list_filter = ['is_completed']
    inlines = [OrderItemInline]
