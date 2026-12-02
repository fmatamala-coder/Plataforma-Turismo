from decimal import Decimal

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Categoria(models.Model):
    nombre = models.CharField(max_length=100, unique=True)
    descripcion = models.TextField(blank=True)

    class Meta:
        ordering = ["nombre"]
        verbose_name = "categoría"
        verbose_name_plural = "categorías"

    def __str__(self):
        return self.nombre


class Experiencia(models.Model):
    nombre = models.CharField(max_length=200)
    descripcion = models.TextField()
    ubicacion = models.CharField(max_length=200)
    latitud = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        validators=[MinValueValidator(-90), MaxValueValidator(90)],
    )
    longitud = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        validators=[MinValueValidator(-180), MaxValueValidator(180)],
    )
    imagen = models.URLField(verbose_name="URL de la imagen")
    fecha = models.DateTimeField()
    duracion_minutos = models.PositiveIntegerField(
        verbose_name="duración (minutos)", validators=[MinValueValidator(1)]
    )
    precio_persona = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="precio por persona",
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    capacidad_maxima = models.PositiveIntegerField(
        verbose_name="capacidad máxima", validators=[MinValueValidator(1)]
    )
    publicada = models.BooleanField(default=False)
    categorias = models.ManyToManyField(Categoria, related_name="experiencias")

    class Meta:
        ordering = ["fecha"]
        verbose_name = "experiencia"
        verbose_name_plural = "experiencias"

    def __str__(self):
        return self.nombre
