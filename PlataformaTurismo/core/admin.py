from django.contrib import admin

from .models import Categoria, Experiencia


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
    )
    list_filter = ("publicada", "fecha", "categorias")
    search_fields = ("nombre", "ubicacion")
    filter_horizontal = ("categorias",)
