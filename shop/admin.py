from django.contrib import admin
from .models import Category, Product, ProductImage
from .models import Review

class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug']
    prepopulated_fields = {'slug': ('name',)}

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'price', 'stock', 'available', 'created']
    list_filter = ['available', 'created', 'category']
    list_editable = ['price', 'stock', 'available']
    prepopulated_fields = {'slug': ('title',)}
    inlines = [ProductImageInline]


@admin.action(description='Схвалити вибрані відгуки')
def approve_reviews(modeladmin, request, queryset):
    queryset.update(is_approved=True)


@admin.action(description='Приховати вибрані відгуки')
def unapprove_reviews(modeladmin, request, queryset):
    queryset.update(is_approved=False)


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'product',
        'user',
        'rating',
        'is_verified_purchase',
        'is_approved',
        'helpful_count',
        'created',
    )
    list_filter = ('is_approved', 'is_verified_purchase', 'rating', 'created')
    search_fields = ('user__username', 'user__email', 'product__title', 'text')
    list_editable = ('is_approved',)
    readonly_fields = ('created', 'updated', 'helpful_count')
    actions = [approve_reviews, unapprove_reviews]