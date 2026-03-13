from django.contrib import admin
from .models import Categoria, Temario, Estudiante, Recurso, EstudianteRecurso, Calificacion, Pregunta, Opcion, RespuestaEstudiante, Ejercicio, OpcionEjercicio, EjercicioResuelto

# Registramos los modelos básicos
admin.site.register(Categoria)
admin.site.register(Estudiante)
admin.site.register(EstudianteRecurso)
admin.site.register(Calificacion)

# Registramos Temario y Recurso con una vista un poco más detallada (opcional pero recomendado)
@admin.register(Temario)
class TemarioAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'categoria', 'nivel', 'estado')
    list_filter = ('categoria', 'estado', 'nivel')

@admin.register(Recurso)
class RecursoAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'tipo', 'temario')
    list_filter = ('tipo', 'temario')

class OpcionInline(admin.TabularInline):
    model = Opcion
    extra = 4 # Muestra 4 espacios en blanco para las opciones A, B, C, D

@admin.register(Pregunta)
class PreguntaAdmin(admin.ModelAdmin):
    list_display = ('enunciado', 'temario', 'es_diagnostico')
    list_filter = ('temario', 'es_diagnostico')
    inlines = [OpcionInline] # Esto permite agregar las opciones en la misma pantalla de la pregunta

admin.site.register(RespuestaEstudiante)

class OpcionEjercicioInline(admin.TabularInline):
    model = OpcionEjercicio
    extra = 4

@admin.register(Ejercicio)
class EjercicioAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'temario', 'dificultad', 'xp_recompensa')
    list_filter = ('temario', 'dificultad')
    inlines = [OpcionEjercicioInline]

admin.site.register(EjercicioResuelto)