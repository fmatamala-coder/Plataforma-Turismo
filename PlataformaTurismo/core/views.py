from django.db.models import Q
from django.shortcuts import get_object_or_404, render
from django.utils import timezone
from django.utils.dateparse import parse_date

from .models import Categoria, Experiencia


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
    return render(
        request,
        "core/detalle_experiencia.html",
        {
            "experiencia": experiencia,
            "proxima": proxima,
            "cupos_disponibles": experiencia.capacidad_maxima if proxima else 0,
        },
    )
