from django.db import models
import uuid

# ---------------------------------------------------------
# 1. GESTIÓN DE LA EMPRESA Y SUCURSALES (TENANT)
# ---------------------------------------------------------

class Tenant(models.Model):
    name = models.CharField(max_length=100, verbose_name="Nombre del Negocio")
    rif = models.CharField(max_length=20, unique=True, verbose_name="RIF/Documento")
    logo = models.ImageField(upload_to='logos/', null=True, blank=True)
    
    # Personalización de Marca
    primary_color = models.CharField(max_length=7, default="#2c3e50", help_text="Color Hexadecimal Principal")
    secondary_color = models.CharField(max_length=7, default="#2980b9", help_text="Color Hexadecimal Secundario")
    
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

class Branch(models.Model):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='branches')
    name = models.CharField(max_length=100, verbose_name="Nombre de Sede")
    address = models.CharField(max_length=255, blank=True, verbose_name="Dirección")
    custom_rate = models.BooleanField(default=False, help_text="Marcar si esta sede usa una tasa distinta a la casa matriz")

    def __str__(self):
        return f"{self.tenant.name} - {self.name}"

# ---------------------------------------------------------
# 2. DISPOSITIVOS Y PANTALLAS
# ---------------------------------------------------------

class Screen(models.Model):
    MODES = (
        ('PRICES', 'Solo Precios'),
        ('ADS', 'Solo Publicidad'),
        ('HYBRID', 'Híbrido (Secuencial)'),
    )
    ORIENTATION = (('H', 'Horizontal'), ('V', 'Vertical'))

    branch = models.ForeignKey(Branch, on_delete=models.CASCADE, related_name='screens')
    name = models.CharField(max_length=50, help_text="Ej: TV Entrada")
    mode = models.CharField(max_length=10, choices=MODES, default='HYBRID')
    orientation = models.CharField(max_length=1, choices=ORIENTATION, default='H')
    
    # Token único para conexión segura sin login
    access_token = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    
    is_active = models.BooleanField(default=True)
    last_ping = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.name} ({self.get_mode_display()})"

# ---------------------------------------------------------
# 3. ECONÓMICO Y PRECIOS
# ---------------------------------------------------------

class ExchangeRate(models.Model):
    ORIGINS = (('BCV', 'Banco Central'), ('MANUAL', 'Manual Usuario'))
    
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='rates')
    amount = models.DecimalField(max_digits=10, decimal_places=4, verbose_name="Tasa Bs/USD")
    origin = models.CharField(max_length=10, choices=ORIGINS, default='MANUAL')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.amount} ({self.created_at.strftime('%d/%m %H:%M')})"

class Category(models.Model):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='categories')
    name = models.CharField(max_length=50)
    icon = models.ImageField(upload_to='icons/', null=True, blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ['order']

    def __str__(self):
        return self.name

class Service(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='services')
    name = models.CharField(max_length=100)
    price_usd = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Precio Ref ($)")
    description = models.CharField(max_length=200, blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.name} (${self.price_usd})"

# ---------------------------------------------------------
# 4. PUBLICIDAD (Digital Signage)
# ---------------------------------------------------------

class MediaContent(models.Model):
    TYPES = (('IMG', 'Imagen'), ('VID', 'Video'))

    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='media')
    title = models.CharField(max_length=100)
    file = models.FileField(upload_to='ads/')
    media_type = models.CharField(max_length=3, choices=TYPES, default='IMG')
    default_duration = models.PositiveIntegerField(default=10)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class Playlist(models.Model):
    screen = models.ForeignKey(Screen, on_delete=models.CASCADE, related_name='playlist_items')
    content = models.ForeignKey(MediaContent, on_delete=models.CASCADE)
    order = models.PositiveIntegerField(default=0)
    duration = models.PositiveIntegerField(help_text="Duración en segundos")
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.screen.name} -> {self.content.title}"