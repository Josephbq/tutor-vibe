from .models import Estudiante, Recurso, EstudianteRecurso, RespuestaEstudiante, Pregunta
from django.db.models import Count

def obtener_recomendaciones_colaborativas(estudiante_id):
    estudiante_actual = Estudiante.objects.get(id=estudiante_id)
    
    # 1. Identificar debilidades del estudiante (Temas donde falló en el diagnóstico)
    respuestas_malas = RespuestaEstudiante.objects.filter(
        estudiante=estudiante_actual,
        pregunta__es_diagnostico=True,
        opcion_seleccionada__es_correcta=False
    )
    
    temas_debiles = set([resp.pregunta.temario for resp in respuestas_malas])
    recomendaciones = []

    # 2. Filtrado Colaborativo: Buscar qué le sirvió a otros en esos mismos temas
    for tema in temas_debiles:
        # Buscamos recursos de este tema que tengan muchas reacciones "Me ayudó" de otros usuarios
        # CAMBIAMOS 'interacciones' POR 'estudianterecurso'
        recursos_exitosos = Recurso.objects.filter(
            temario=tema,
            estudianterecurso__reaccion='Me ayudó'
        ).annotate(
            likes=Count('estudianterecurso')
        ).order_by('-likes') 
        
        # Filtramos para no recomendarle cosas que el estudiante ya vio y calificó
        recursos_no_vistos = recursos_exitosos.exclude(
            estudianterecurso__estudiante=estudiante_actual
        )
        
        if recursos_no_vistos.exists():
            # Tomamos el mejor recurso evaluado por la comunidad para ese tema
            recomendaciones.append(recursos_no_vistos.first())
            
    return recomendaciones