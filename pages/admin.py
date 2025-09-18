from django.contrib import admin
from django.utils.html import format_html
from .models import Categories, Products, GalleryProducts, Advertisement


@admin.register(Categories)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['pk', 'name']
    list_display_links = ['pk', 'name']
    search_fields = ['name']
    ordering = ['pk']
    prepopulated_fields = {'slug': ['name']}
    list_per_page = 4


class GalleryProductAdmin(admin.TabularInline):
    model = GalleryProducts
    extra = 1


@admin.register(Products)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['pk', 'name', 'in_stock', 'price', 'show_photo']
    list_display_links = ['pk', 'name']
    list_editable = ['in_stock']
    search_fields = ['name']
    ordering = ['pk']
    prepopulated_fields = {'slug': ['name']}
    list_filter = ['category__name']
    inlines = [GalleryProductAdmin]

    @admin.action(description='Фото')
    def show_photo(self, obj):
        try:
            photo = obj.gallery_product.all().first()
            return format_html(f'<img src="{photo.image.url}" width=100>')
        except:
            return format_html(f'<img src="https://www.linkormet.ru/sites/default/files/no_photo_1.jpg" width=100>')


@admin.register(Advertisement)
class AdvertisementAdmin(admin.ModelAdmin):
    list_display = ['pk', 'show_photo']
    list_display_links = ['pk']

    @admin.action(description='Фото')
    def show_photo(self, obj):
        try:
            return format_html(f'<img src="{obj.photo.url}" width=100>')
        except:
            return format_html(f'<img src="https://www.linkormet.ru/sites/default/files/no_photo_1.jpg" width=100>')


