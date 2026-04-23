from django.contrib import admin
from .models import Book, Genre

@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'year', 'is_available', 'created_at']
    list_filter = ['is_available', 'year']
    search_fields = ['title', 'author']
    list_editable = ['is_available']

@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = ['name']