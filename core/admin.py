from django.contrib import admin
from .models import Tenant, Branch, Screen, ExchangeRate, Category, Service, MediaContent, Playlist

# 1. EMPRESA Y SUCURSALES
@admin.register(Tenant)
class TenantAdmin(admin.ModelAdmin):
    list_display = ('name', 'rif', 'is_active', 'created_at')
    search_fields = ('name', 'rif')
    list_filter = ('is_active',)

@admin.register(Branch)
class BranchAdmin(admin.ModelAdmin):
    list_display = ('name', 'tenant', 'custom_rate')
    list_filter = ('tenant',)
    search_fields = ('name',)

# 2. PANTALLAS (El corazón del sistema)
@admin.register(Screen)
class ScreenAdmin(admin.ModelAdmin):
    list_display = ('name', 'branch', 'mode', 'orientation', 'is_active')
    list_filter = ('branch__tenant', 'mode', 'orientation') # Filtro avanzado por Empresa
    readonly_fields = ('access_token',) # Para que nadie cambie el token por error

# 3. PRECIOS Y TASAS
@admin.register(ExchangeRate)
class ExchangeRateAdmin(admin.ModelAdmin):
    list_display = ('amount', 'origin', 'tenant', 'created_at')
    list_filter = ('tenant', 'origin', 'created_at')
    
    def get_readonly_fields(self, request, obj=None):
        # Bloquear edición si ya fue creado (auditoría)
        if obj: return ('amount', 'origin', 'tenant')
        return ()

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'tenant', 'order')
    list_filter = ('tenant',)

@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ('name', 'price_usd', 'category', 'is_active')
    list_filter = ('category__tenant', 'is_active')
    search_fields = ('name',)
    list_editable = ('price_usd', 'is_active') # ¡Edición rápida desde la lista!

# 4. MULTIMEDIA
@admin.register(MediaContent)
class MediaContentAdmin(admin.ModelAdmin):
    list_display = ('title', 'media_type', 'tenant', 'default_duration')
    list_filter = ('media_type', 'tenant')

@admin.register(Playlist)
class PlaylistAdmin(admin.ModelAdmin):
    list_display = ('screen', 'content', 'order', 'duration', 'is_active')
    list_filter = ('screen__branch__tenant',)
    list_editable = ('order', 'duration', 'is_active')