from django.db.models import Count
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from rest_framework.response import Response

from ankiety.models import Ankieta
from .permissions import IsAutorOrReadOnly
from .serializers import AnkietaSerializer


class AnkietaViewSet(viewsets.ModelViewSet):
    queryset = Ankieta.objects.prefetch_related('pytania__opcje').select_related('autor')
    serializer_class = AnkietaSerializer
    permission_classes = [IsAuthenticatedOrReadOnly, IsAutorOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(autor=self.request.user)

    @action(detail=True, methods=['get'])
    def wyniki(self, request, pk=None):
        """API wyników - liczba zaznaczeń każdej opcji."""
        ankieta = self.get_object()
        wyniki = []
        for pytanie in ankieta.pytania.all():
            opcje = pytanie.opcje.annotate(liczba=Count('wybory'))
            wyniki.append({
                'pytanie': pytanie.tresc,
                'typ': pytanie.typ,
                'licznik': {o.tresc: o.liczba for o in opcje},
            })
        return Response({
            'ankieta_id': ankieta.id,
            'tytul': ankieta.tytul,
            'liczba_odpowiedzi': ankieta.odpowiedzi.count(),
            'wyniki': wyniki,
        })
