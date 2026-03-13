from rest_framework import serializers
from .models import Temario, Recurso, Pregunta, Opcion, Estudiante, RespuestaEstudiante, Categoria, Ejercicio, OpcionEjercicio
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

class TemarioSerializer(serializers.ModelSerializer):
    class Meta:
        model = Temario
        fields = '__all__'  # Esto convertirá todos los campos (id, nombre, nivel, etc.) a JSON

class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)

        token['username'] = user.username
        token['is_superuser'] = user.is_superuser
        token['is_staff'] = user.is_staff
        
        # Lógica para saber si el estudiante ya hizo el diagnóstico
        ya_hizo_diagnostico = False
        
        # Si NO es administrador y NO es docente (es decir, es estudiante)
        if not user.is_superuser and not user.is_staff:
            try:
                # Verificamos si tiene al menos una respuesta registrada
                ya_hizo_diagnostico = RespuestaEstudiante.objects.filter(
                    estudiante__usuario=user,
                    pregunta__es_diagnostico=True
                ).exists()
            except:
                ya_hizo_diagnostico = False
                
        token['ya_hizo_diagnostico'] = ya_hizo_diagnostico
        
        return token

# Serializador para las opciones (¡OJO! No enviamos el campo 'es_correcta' por seguridad)
class OpcionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Opcion
        fields = ['id', 'texto']

# Serializador para la pregunta, que incluye sus opciones anidadas
class PreguntaSerializer(serializers.ModelSerializer):
    opciones = OpcionSerializer(many=True, read_only=True)

    class Meta:
        model = Pregunta
        fields = ['id', 'enunciado', 'temario', 'opciones']

class RecursoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Recurso
        fields = '__all__'

class CategoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categoria
        fields = '__all__'

class EstudianteRendimientoSerializer(serializers.ModelSerializer):
    nombre_usuario = serializers.SerializerMethodField()
    nota_diagnostico = serializers.SerializerMethodField()

    class Meta:
        model = Estudiante
        fields = ['id', 'nombre_usuario', 'nota_diagnostico']

    def get_nombre_usuario(self, obj):
        # Sacamos el nombre de usuario de la tabla User de Django
        return obj.usuario.username

    def get_nota_diagnostico(self, obj):
        # Buscamos las respuestas de este estudiante en el examen de diagnóstico
        respuestas = RespuestaEstudiante.objects.filter(
            estudiante=obj, 
            pregunta__es_diagnostico=True
        )
        
        if not respuestas.exists():
            return "Sin rendir" # Si no ha dado el examen
            
        puntaje_total = 0
        # Sumamos los puntos solo de las respuestas que son correctas
        for r in respuestas:
            if r.opcion_seleccionada.es_correcta:
                puntaje_total += r.pregunta.puntaje
                
        return f"{puntaje_total} pts"
    
# 1. Serializador para enviar el Nivel y XP del estudiante actual
class MiPerfilGamificacionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Estudiante
        fields = ['nivel', 'experiencia']

# 2. Serializador para las opciones del ejercicio (Sin enviar 'es_correcta' por seguridad)
class OpcionEjercicioSerializer(serializers.ModelSerializer):
    class Meta:
        model = OpcionEjercicio
        fields = ['id', 'texto', 'es_correcta']

# 3. Serializador para el Ejercicio completo
class EjercicioSerializer(serializers.ModelSerializer):
    opciones = OpcionEjercicioSerializer(many=True) # many=True porque son varias opciones

    class Meta:
        model = Ejercicio
        fields = ['id', 'titulo', 'teoria_previa', 'enunciado', 'dificultad', 'xp_recompensa', 'temario', 'opciones']

    # Esta función mágica guarda el ejercicio y sus opciones al mismo tiempo
    def create(self, validated_data):
        opciones_data = validated_data.pop('opciones')
        ejercicio = Ejercicio.objects.create(**validated_data)
        for opcion_data in opciones_data:
            OpcionEjercicio.objects.create(ejercicio=ejercicio, **opcion_data)
        return ejercicio
    
class RankingSerializer(serializers.ModelSerializer):
    nombre_usuario = serializers.SerializerMethodField()

    class Meta:
        model = Estudiante
        fields = ['id', 'nombre_usuario', 'nivel', 'experiencia']

    def get_nombre_usuario(self, obj):
        return obj.usuario.username