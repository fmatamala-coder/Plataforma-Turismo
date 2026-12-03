from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.renderers import JSONRenderer
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Experiencia
from .serializers import ExperienciaSerializer


class ExperienciaListAPIView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]
    renderer_classes = [JSONRenderer]
    http_method_names = ["get"]  # Rechaza POST, PUT, PATCH, DELETE, HEAD y OPTIONS con 405

    def get(self, request):
        experiencias = (
            Experiencia.objects.filter(publicada=True)
            .prefetch_related("categorias")
            .distinct()
        )

        # Filtro por categoría (?categoria=Aventura o ?categoria=1)
        categoria_param = request.query_params.get("categoria", "").strip()
        if categoria_param:
            if categoria_param.isdigit():
                experiencias = experiencias.filter(categorias__id=int(categoria_param))
            else:
                experiencias = experiencias.filter(
                    categorias__nombre__iexact=categoria_param
                )

        serializer = ExperienciaSerializer(experiencias, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class ExperienciaDetailAPIView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]
    renderer_classes = [JSONRenderer]
    http_method_names = ["get"]  # Rechaza POST, PUT, PATCH, DELETE, HEAD y OPTIONS con 405

    def get(self, request, pk):
        # Si no existe o publicada=False, retorna 404 Not Found automáticamente
        experiencia = get_object_or_404(
            Experiencia.objects.prefetch_related("categorias"),
            pk=pk,
            publicada=True,
        )
        serializer = ExperienciaSerializer(experiencia)
        return Response(serializer.data, status=status.HTTP_200_OK)
