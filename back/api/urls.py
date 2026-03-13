from django.urls import path
from . import views

urlpatterns = [
    # Esta ruta será: /api/temarios/
    path('temarios/', views.TemarioList.as_view(), name='lista-temarios'),
    # URL para obtener las preguntas del examen inicial
    path('diagnostico/', views.PreguntaDiagnosticoList.as_view(), name='lista-diagnostico'),
    path('diagnostico/responder/', views.RecibirDiagnosticoView.as_view(), name='responder-diagnostico'),
    # Ruta para obtener los recursos de un tema en específico
    path('temarios/<int:temario_id>/recursos/', views.RecursoPorTemarioList.as_view(), name='recursos-tema'),
    # Ruta para guardar si el recurso le sirvió al estudiante
    path('recursos/interaccion/', views.RegistrarInteraccionView.as_view(), name='registrar-interaccion'),
    path('categorias/', views.CategoriaList.as_view(), name='lista-categorias'),
    # Ruta general para crear recursos
    path('recursos/', views.RecursoListCreate.as_view(), name='crear-recurso'),
    # Ruta para el monitoreo de notas de estudiantes
    path('estudiantes/rendimiento/', views.EstudianteRendimientoList.as_view(), name='estudiantes-rendimiento'),
    # Ruta de Inteligencia Artificial
    path('estudiantes/recomendaciones/', views.RecomendacionesList.as_view(), name='recomendaciones-ia'),
    # Rutas para la Fase 2: Gamificación y Ejercicios
    path('estudiantes/mi-perfil/', views.MiPerfilGamificacionView.as_view(), name='mi-perfil-gamificacion'),
    path('temarios/<int:temario_id>/ejercicios/', views.EjercicioPorTemarioList.as_view(), name='ejercicios-tema'),
    path('ejercicios/resolver/', views.ResolverEjercicioView.as_view(), name='resolver-ejercicio'),
    path('ejercicios/', views.EjercicioListCreate.as_view(), name='crear-ejercicio'),
    path('estudiantes/ranking/', views.RankingListView.as_view(), name='ranking-estudiantes'),
    path('ejercicios/comprar-pista/', views.ComprarPistaView.as_view(), name='comprar-pista'),
]