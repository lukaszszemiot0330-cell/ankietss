from rest_framework import serializers

from ankiety.models import Ankieta, Pytanie, Opcja


class OpcjaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Opcja
        fields = ['id', 'tresc']


class PytanieSerializer(serializers.ModelSerializer):
    opcje = OpcjaSerializer(many=True)

    class Meta:
        model = Pytanie
        fields = ['id', 'tresc', 'typ', 'opcje']


class AnkietaSerializer(serializers.ModelSerializer):
    pytania = PytanieSerializer(many=True)
    autor = serializers.ReadOnlyField(source='autor.username')

    class Meta:
        model = Ankieta
        fields = ['id', 'tytul', 'opis', 'autor', 'data_utworzenia', 'pytania']

    def create(self, validated_data):
        # Zapis ankiety razem z zagnieżdżonymi pytaniami i opcjami.
        pytania_data = validated_data.pop('pytania', [])
        ankieta = Ankieta.objects.create(**validated_data)
        for kolejnosc, pytanie_data in enumerate(pytania_data):
            opcje_data = pytanie_data.pop('opcje', [])
            pytanie = Pytanie.objects.create(
                ankieta=ankieta, kolejnosc=kolejnosc, **pytanie_data
            )
            for opcja_data in opcje_data:
                Opcja.objects.create(pytanie=pytanie, **opcja_data)
        return ankieta


class WynikPytaniaSerializer(serializers.Serializer):
    pytanie = serializers.CharField()
    typ = serializers.CharField()
    licznik = serializers.DictField(child=serializers.IntegerField())


class WynikiSerializer(serializers.Serializer):
    ankieta_id = serializers.IntegerField()
    tytul = serializers.CharField()
    liczba_odpowiedzi = serializers.IntegerField()
    wyniki = WynikPytaniaSerializer(many=True)
