from decimal import Decimal

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Q, Sum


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
    precio_persona = models.PositiveIntegerField(
        verbose_name="precio por persona",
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

    @property
    def cupos_disponibles(self):
        reservados = self.reservas.filter(estado=Reserva.Estado.ACTIVA).aggregate(
            total=Sum("cantidad_participantes")
        )["total"] or 0
        return max(0, self.capacidad_maxima - reservados)


class Reserva(models.Model):
    class Estado(models.TextChoices):
        ACTIVA = "activa", "Activa"
        CANCELADA = "cancelada", "Cancelada"

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="reservas"
    )
    experiencia = models.ForeignKey(
        Experiencia, on_delete=models.CASCADE, related_name="reservas"
    )
    cantidad_participantes = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    costo_total = models.PositiveIntegerField()
    estado = models.CharField(max_length=10, choices=Estado.choices, default=Estado.ACTIVA)
    fecha_reserva = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-fecha_reserva"]
        verbose_name = "reserva"
        verbose_name_plural = "reservas"
        constraints = [
            models.UniqueConstraint(
                fields=["usuario", "experiencia"],
                condition=Q(estado="activa"),
                name="una_reserva_activa_por_usuario",
            )
        ]

    def __str__(self):
        return f"{self.usuario} - {self.experiencia}"
