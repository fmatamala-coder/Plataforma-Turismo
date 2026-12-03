from rest_framework import serializers
from .models import Categoria, Experiencia

class CategoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categoria
        fields = ["id", "nombre", "descripcion"]

class ExperienciaSerializer(serializers.ModelSerializer):
    categorias = CategoriaSerializer(many=True, read_only=True)
    cupos_disponibles = serializers.IntegerField(read_only=True)

    class Meta:
        model = Experiencia
        fields = [
            "id",
            "nombre",
            "descripcion",
            "ubicacion",
            "latitud",
            "longitud",
            "imagen",
            "fecha",
            "duracion_minutos",
            "precio_persona",
            "capacidad_maxima",
            "cupos_disponibles",
            "categorias",
        ]
