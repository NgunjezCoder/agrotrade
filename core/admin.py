from django.contrib import admin
from django.utils.html import format_html
from .models import (
    FarmerProfile, CropCategory, CropListing,
    AnimalCategory, AnimalListing, LandListing, Inquiry
)

admin.site.site_header = "AgroTrade Administration"
admin.site.site_title = "AgroTrade Admin"
admin.site.index_title = "Welcome to AgroTrade Admin Panel"


@admin.register(FarmerProfile)
class FarmerProfileAdmin(admin.ModelAdmin):
    list_display = ['farm_name', 'user', 'county', 'phone', 'is_verified', 'is_active', 'created_at']
    list_filter = ['county', 'is_verified', 'is_active']
    search_fields = ['farm_name', 'user__username', 'user__email', 'phone']
    list_editable = ['is_verified', 'is_active']
    readonly_fields = ['slug', 'created_at', 'updated_at']
    ordering = ['-created_at']

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user')


@admin.register(CropCategory)
class CropCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'icon', 'slug']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(CropListing)
class CropListingAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'farmer', 'category', 'price_per_unit', 'unit',
        'availability', 'bulk_available', 'is_featured', 'is_active', 'created_at'
    ]
    list_filter = ['availability', 'is_active', 'is_featured', 'bulk_available', 'is_organic', 'category']
    search_fields = ['name', 'farmer__farm_name', 'farmer__county']
    list_editable = ['is_featured', 'is_active']
    readonly_fields = ['slug', 'views_count', 'created_at', 'updated_at']
    ordering = ['-created_at']


@admin.register(AnimalCategory)
class AnimalCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'icon', 'slug']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(AnimalListing)
class AnimalListingAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'farmer', 'category', 'price_per_unit', 'unit',
        'availability', 'is_featured', 'is_active', 'created_at'
    ]
    list_filter = ['availability', 'is_active', 'is_featured', 'bulk_available', 'category']
    search_fields = ['name', 'farmer__farm_name', 'farmer__county']
    list_editable = ['is_featured', 'is_active']
    readonly_fields = ['slug', 'views_count', 'created_at', 'updated_at']
    ordering = ['-created_at']


@admin.register(LandListing)
class LandListingAdmin(admin.ModelAdmin):
    list_display = [
        'title', 'owner', 'county', 'size_acres', 'listing_type',
        'price', 'is_featured', 'is_active', 'created_at'
    ]
    list_filter = ['listing_type', 'is_active', 'is_featured', 'county', 'land_use']
    search_fields = ['title', 'owner__farm_name', 'county', 'nearest_town']
    list_editable = ['is_featured', 'is_active']
    readonly_fields = ['slug', 'views_count', 'created_at', 'updated_at']
    ordering = ['-created_at']


@admin.register(Inquiry)
class InquiryAdmin(admin.ModelAdmin):
    list_display = [
        'buyer_name', 'buyer_phone', 'farmer', 'inquiry_type', 'is_read', 'created_at'
    ]
    list_filter = ['inquiry_type', 'is_read']
    search_fields = ['buyer_name', 'buyer_phone', 'farmer__farm_name']
    list_editable = ['is_read']
    readonly_fields = ['created_at']
    ordering = ['-created_at']
