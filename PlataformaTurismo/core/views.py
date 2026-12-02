from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.dateparse import parse_date
from django.views.decorators.http import require_POST

from .models import Categoria, Experiencia, Reserva


def home(request):
    busqueda = request.GET.get("buscar", "").strip()
    categoria = request.GET.get("categoria", "").strip()
    ubicacion = request.GET.get("ubicacion", "").strip()
    fecha = request.GET.get("fecha", "").strip()

    experiencias = Experiencia.objects.filter(publicada=True).prefetch_related(
        "categorias"
    )

    if busqueda:
        experiencias = experiencias.filter(
            Q(nombre__icontains=busqueda)
            | Q(descripcion__icontains=busqueda)
            | Q(ubicacion__icontains=busqueda)
        )
    if categoria:
        experiencias = experiencias.filter(categorias__nombre=categoria)
    if ubicacion:
        experiencias = experiencias.filter(ubicacion__icontains=ubicacion)
    if fecha:
        dia = parse_date(fecha)
        experiencias = experiencias.filter(fecha__date=dia) if dia else experiencias.none()

    return render(
        request,
        "core/home.html",
        {
            "experiencias": experiencias,
            "categorias": Categoria.objects.all(),
            "ahora": timezone.now(),
            "busqueda": busqueda,
            "categoria_elegida": categoria,
            "ubicacion_elegida": ubicacion,
            "fecha_elegida": fecha,
        },
    )


def detalle_experiencia(request, experiencia_id):
    experiencia = get_object_or_404(
        Experiencia.objects.prefetch_related("categorias"),
        pk=experiencia_id,
        publicada=True,
    )
    proxima = experiencia.fecha >= timezone.now()
    return mostrar_detalle(request, experiencia, proxima)


def mostrar_detalle(request, experiencia, proxima, error=None):
    return render(
        request,
        "core/detalle_experiencia.html",
        {
            "experiencia": experiencia,
            "proxima": proxima,
            "cupos_disponibles": experiencia.cupos_disponibles if proxima else 0,
            "error_reserva": error,
        },
        status=400 if error else 200,
    )


@login_required
@require_POST
def reservar_experiencia(request, experiencia_id):
    experiencia = get_object_or_404(Experiencia, pk=experiencia_id, publicada=True)
    try:
        cantidad = int(request.POST.get("cantidad_participantes", ""))
    except ValueError:
        cantidad = 0

    with transaction.atomic():
        experiencia = Experiencia.objects.select_for_update().get(pk=experiencia.pk)
        proxima = experiencia.fecha > timezone.now()
        if not proxima:
            return mostrar_detalle(request, experiencia, False, "Esta experiencia ya finalizó.")
        if cantidad <= 0:
            return mostrar_detalle(request, experiencia, True, "Indica una cantidad mayor que cero.")
        if Reserva.objects.filter(
            usuario=request.user, experiencia=experiencia, estado=Reserva.Estado.ACTIVA
        ).exists():
            return mostrar_detalle(request, experiencia, True, "Ya tienes una reserva activa para esta experiencia.")
        if cantidad > experiencia.cupos_disponibles:
            return mostrar_detalle(request, experiencia, True, "No hay cupos suficientes.")

        Reserva.objects.create(
            usuario=request.user,
            experiencia=experiencia,
            cantidad_participantes=cantidad,
            costo_total=experiencia.precio_persona * cantidad,
        )
    return redirect("mis_reservas")


@login_required
def mis_reservas(request):
    reservas = Reserva.objects.filter(usuario=request.user).select_related("experiencia")
    return render(request, "core/mis_reservas.html", {"reservas": reservas})


@login_required
@require_POST
def cancelar_reserva(request, reserva_id):
    reserva = get_object_or_404(Reserva, pk=reserva_id, usuario=request.user)
    if reserva.estado == Reserva.Estado.ACTIVA:
        reserva.estado = Reserva.Estado.CANCELADA
        reserva.save(update_fields=["estado"])
    return redirect("mis_reservas")
