from datetime import timedelta
from django.contrib import admin
from django.utils import timezone

from .models import Categoria, Experiencia
from .services.clima import obtener_clima

class FiltroProximos14Dias(admin.SimpleListFilter):
    title = "ventana de pornóstico (14 días)"
    parameter_name = "proximos_14"

    def lookups(self, request, model_admin):
        return(
            ("si", "Próximos 14 días"),
            ("no", "Fuera de rango (> 14 días o pasadas)"),
        )

    def queryset(self, request, queryset):
        hoy = timezone.localdate()
        limite = hoy + timedelta(days=14)
        if self.value() == "si":
            return queryset.filter(fecha__date__range=(hoy, limite))
        if self.value() == "no":
            return queryset.exclude(fecha__date__range=(hoy, limite))
        return queryset

@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ("nombre",)
    search_fields = ("nombre",)


@admin.register(Experiencia)
class ExperienciaAdmin(admin.ModelAdmin):
    list_display = (
        "nombre",
        "fecha",
        "ubicacion",
        "precio_persona",
        "capacidad_maxima",
        "publicada",
        "pronostico_clima",
    )
    list_filter = (FiltroProximos14Dias, "publicada", "fecha", "categorias")
    search_fields = ("nombre", "ubicacion")
    filter_horizontal = ("categorias",)

    @admin.display(description="Pronóstico (14 días)")
    def pronostico_clima(self, obj):
        fecha_dia = timezone.localdate(obj.fecha)
        clima = obtener_clima(obj.latitud, obj.longitud, fecha_dia)
        if not clima:
            return "—"
        return f"{clima['condicion']} ({clima['min']}°C / {clima['max']}°C)"
