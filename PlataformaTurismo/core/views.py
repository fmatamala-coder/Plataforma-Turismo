from datetime import timedelta
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.dateparse import parse_date
from django.views.decorators.http import require_POST

from .models import Categoria, Experiencia, Reserva
from .services.clima import obtener_clima


def home(request):
    busqueda = request.GET.get("buscar", "").strip()
    categoria = request.GET.get("categoria", "").strip()
    ubicacion = request.GET.get("ubicacion", "").strip()
    fecha = request.GET.get("fecha", "").strip()
    solo_proximas = request.GET.get("proximas") == "1"

    ahora = timezone.now()
    hoy = timezone.localdate()
    limite_14_dias = hoy + timedelta(days=14)

    experiencias = Experiencia.objects.filter(publicada=True).prefetch_related(
        "categorias"
    )

    if busqueda:
        experiencias = experiencias.filter(
            Q(nombre__icontains=busqueda)
            | Q(descripcion__icontains=busqueda)
            | Q(ubicacion__icontains=ubicacion)
        )
    if categoria:
        experiencias = experiencias.filter(categorias__nombre=categoria)
    if ubicacion:
        experiencias = experiencias.filter(ubicacion__icontains=ubicacion)
    if fecha:
        dia = parse_date(fecha)
        experiencias = experiencias.filter(fecha__date=dia) if dia else experiencias.none()
    if solo_proximas:
        experiencias = experiencias.filter(
            fecha__gte=ahora,
            fecha__date__lte=limite_14_dias,
        )

    # Adjuntar pronóstico del clima solo a las experiencias dentro de los próximos 14 días
    lista_experiencias = list(experiencias)
    for exp in lista_experiencias:
        exp.clima = obtener_clima(exp.latitud, exp.longitud, timezone.localdate(exp.fecha))

    # Sección destacada para la página principal (próximos 14 días)
    proximas_destacadas = list(
        Experiencia.objects.filter(
            publicada=True,
            fecha__gte=ahora,
            fecha__date__lte=limite_14_dias,
        ).prefetch_related("categorias")[:4]
    )
    for exp in proximas_destacadas:
        exp.clima = obtener_clima(exp.latitud, exp.longitud, timezone.localdate(exp.fecha))

    return render(
        request,
        "core/home.html",
        {
            "experiencias": lista_experiencias,
            "proximas_destacadas": proximas_destacadas,
            "categorias": Categoria.objects.all(),
            "ahora": ahora,
            "busqueda": busqueda,
            "categoria_elegida": categoria,
            "ubicacion_elegida": ubicacion,
            "fecha_elegida": fecha,
            "solo_proximas": solo_proximas,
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
    # También obtenemos el clima en la vista de detalle
    clima = obtener_clima(
        experiencia.latitud,
        experiencia.longitud,
        timezone.localdate(experiencia.fecha),
    )

    return render(
        request,
        "core/detalle_experiencia.html",
        {
            "experiencia": experiencia,
            "proxima": proxima,
            "cupos_disponibles": experiencia.cupos_disponibles if proxima else 0,
            "error_reserva": error,
            "clima": clima,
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
