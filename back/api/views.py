from rest_framework import generics
from .models import Temario, Pregunta, Pregunta, Opcion, RespuestaEstudiante, Recurso, EstudianteRecurso, Categoria, Estudiante, Ejercicio, OpcionEjercicio, EjercicioResuelto
from .serializers import TemarioSerializer, PreguntaSerializer, RecursoSerializer, CategoriaSerializer, EstudianteRendimientoSerializer, EjercicioSerializer, MiPerfilGamificacionSerializer, RankingSerializer
from .recomendador import obtener_recomendaciones_colaborativas
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .serializers import CustomTokenObtainPairSerializer

# 1. Nueva vista para que el formulario de React sepa qué categorías existen
class CategoriaList(generics.ListAPIView):
    queryset = Categoria.objects.all()
    serializer_class = CategoriaSerializer
# 2. MODIFICA tu TemarioList para que quede así (Nota el ListCreateAPIView):
class TemarioList(generics.ListCreateAPIView):
    queryset = Temario.objects.all() 
    serializer_class = TemarioSerializer

class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer

class PreguntaDiagnosticoList(generics.ListAPIView):
    serializer_class = PreguntaSerializer
    
    def get_queryset(self):
        # Solo enviamos las preguntas marcadas como diagnóstico
        return Pregunta.objects.filter(es_diagnostico=True)

class RecibirDiagnosticoView(APIView):
    # Exigimos que el usuario esté logueado (tenga token)
    permission_classes = [IsAuthenticated]

    def post(self, request):
        # Obtenemos el perfil de estudiante del usuario que envió la petición
        estudiante = request.user.perfil_estudiante
        respuestas = request.data.get('respuestas', {})

        # Guardamos cada respuesta en la base de datos
        for pregunta_id, opcion_id in respuestas.items():
            pregunta = Pregunta.objects.get(id=pregunta_id)
            opcion = Opcion.objects.get(id=opcion_id)
            
            RespuestaEstudiante.objects.create(
                estudiante=estudiante,
                pregunta=pregunta,
                opcion_seleccionada=opcion
            )
        
        return Response({"mensaje": "Examen de diagnóstico guardado exitosamente"})

class RecursoPorTemarioList(generics.ListAPIView):
    serializer_class = RecursoSerializer
    
    def get_queryset(self):
        # Capturamos el ID del temario desde la URL
        temario_id = self.kwargs['temario_id']
        return Recurso.objects.filter(temario__id=temario_id)
    
class RegistrarInteraccionView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        estudiante = request.user.perfil_estudiante
        recurso_id = request.data.get('recurso_id')
        reaccion = request.data.get('reaccion') # Recibirá: 'Me ayudó' o 'Aún tengo dudas'

        recurso = Recurso.objects.get(id=recurso_id)

        # Guardamos o actualizamos la interacción (por si el alumno cambia de opinión)
        interaccion, created = EstudianteRecurso.objects.update_or_create(
            estudiante=estudiante,
            recurso=recurso,
            defaults={
                'visualizacion': True, 
                'reaccion': reaccion
            }
        )
        
        return Response({"mensaje": "Interacción registrada correctamente para la IA"})
    

class RecursoListCreate(generics.ListCreateAPIView):
    queryset = Recurso.objects.all()
    serializer_class = RecursoSerializer

class EstudianteRendimientoList(generics.ListAPIView):
    queryset = Estudiante.objects.all()
    serializer_class = EstudianteRendimientoSerializer

class RecomendacionesList(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        estudiante = request.user.perfil_estudiante
        # Ejecutamos el algoritmo
        recursos_recomendados = obtener_recomendaciones_colaborativas(estudiante.id)
        
        # Traducimos los resultados a JSON para React
        serializer = RecursoSerializer(recursos_recomendados, many=True)
        return Response(serializer.data)
    

# Vista para que el estudiante vea sus propios puntos y nivel
class MiPerfilGamificacionView(generics.RetrieveAPIView):
    serializer_class = MiPerfilGamificacionSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        # Devuelve automáticamente el perfil del estudiante que hizo la petición
        return self.request.user.perfil_estudiante

# Vista para descargar los ejercicios de un tema (ordenados por dificultad)
class EjercicioPorTemarioList(generics.ListAPIView):
    serializer_class = EjercicioSerializer

    def get_queryset(self):
        temario_id = self.kwargs['temario_id']
        # Los ordenamos por dificultad (1, 2, 3...) para que el aprendizaje sea escalonado
        return Ejercicio.objects.filter(temario__id=temario_id).order_by('dificultad')
    
class ResolverEjercicioView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        estudiante = request.user.perfil_estudiante
        ejercicio_id = request.data.get('ejercicio_id')
        opcion_id = request.data.get('opcion_id')

        try:
            ejercicio = Ejercicio.objects.get(id=ejercicio_id)
            opcion_seleccionada = OpcionEjercicio.objects.get(id=opcion_id)
            
            # Verificamos si la opción que eligió es la correcta
            if opcion_seleccionada.es_correcta:
                
                # Intentamos guardar el registro de que ya lo resolvió
                resuelto, creado = EjercicioResuelto.objects.get_or_create(
                    estudiante=estudiante,
                    ejercicio=ejercicio
                )
                
                if creado:
                    # SI ES LA PRIMERA VEZ QUE LO RESUELVE: Le damos su XP
                    estudiante.experiencia += ejercicio.xp_recompensa
                    
                    # Sistema de Niveles: Cada 100 XP sube 1 nivel
                    estudiante.nivel = (estudiante.experiencia // 100) + 1
                    estudiante.save()
                    
                    return Response({
                        "correcto": True, 
                        "mensaje": f"¡Correcto! Ganaste +{ejercicio.xp_recompensa} XP.",
                        "subio_nivel": estudiante.experiencia % 100 == 0 # Aviso si justo llegó a un múltiplo de 100
                    })
                else:
                    # SI YA LO HABÍA RESUELTO ANTES: Le decimos que está bien, pero sin XP extra
                    return Response({
                        "correcto": True, 
                        "mensaje": "¡Correcto! (Ya habías completado este ejercicio antes)."
                    })
            else:
                # SI SE EQUIVOCÓ
                return Response({
                    "correcto": False, 
                    "mensaje": "Respuesta incorrecta. ¡Repasa la teoría e inténtalo de nuevo!"
                })
                
        except Exception as e:
            return Response({"error": str(e)}, status=400)
        
class EjercicioListCreate(generics.ListCreateAPIView):
    queryset = Ejercicio.objects.all()
    serializer_class = EjercicioSerializer
    permission_classes = [IsAuthenticated]

class RankingListView(generics.ListAPIView):
    serializer_class = RankingSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # Ordenamos de mayor a menor (-) por nivel y luego por experiencia. Tomamos los primeros 10.
        return Estudiante.objects.all().order_by('-nivel', '-experiencia')[:10]
    

class ComprarPistaView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        estudiante = request.user.perfil_estudiante
        ejercicio_id = request.data.get('ejercicio_id')
        costo_pista = 5

        # 1. Verificamos si tiene saldo
        if estudiante.experiencia < costo_pista:
            return Response({"exito": False, "mensaje": "No tienes suficiente XP. ¡Sigue practicando para ganar más!"})

        try:
            ejercicio = Ejercicio.objects.get(id=ejercicio_id)
            
            # 2. Buscamos una opción que sea INCORRECTA (para eliminársela)
            # Tomamos la primera incorrecta que encontremos en la base de datos
            opcion_incorrecta = OpcionEjercicio.objects.filter(ejercicio=ejercicio, es_correcta=False).first()
            
            if opcion_incorrecta:
                # 3. Le cobramos los 5 XP
                estudiante.experiencia -= costo_pista
                # Recalculamos el nivel por si acaso bajó
                estudiante.nivel = max(1, (estudiante.experiencia // 100) + 1)
                estudiante.save()

                return Response({
                    "exito": True, 
                    "opcion_oculta_id": opcion_incorrecta.id,
                    "mensaje": f"-{costo_pista} XP. ¡El asistente eliminó una opción incorrecta!"
                })
            else:
                return Response({"exito": False, "mensaje": "No se pudo generar una pista para este ejercicio."})
                
        except Exception as e:
            return Response({"error": str(e)}, status=400)