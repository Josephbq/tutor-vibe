from django.db import models
from django.contrib.auth.models import User

# --------------------------------------------------------
# 1. MODELOS DE DOMINIO Y TEMAS
# --------------------------------------------------------

class Categoria(models.Model):
    nombre = models.CharField(max_length=100)

    def __str__(self):
        return self.nombre

class Temario(models.Model):
    nombre = models.CharField(max_length=200)
    descripcion = models.TextField(null=True, blank=True)
    categoria = models.ForeignKey(Categoria, on_delete=models.CASCADE, related_name='temarios')
    nivel = models.IntegerField(default=1)
    estado = models.BooleanField(default=True)

    def __str__(self):
        return self.nombre

# --------------------------------------------------------
# 2. MODELOS DE USUARIO (ESTUDIANTE)
# --------------------------------------------------------

class Estudiante(models.Model):
    # Enlazamos el estudiante al modelo User nativo de Django (auth_user)
    usuario = models.OneToOneField(User, on_delete=models.CASCADE, related_name='perfil_estudiante')
    nivel_actual = models.IntegerField(default=1)
    preferencias = models.TextField(help_text="Preferencias de estudio separadas por comas", null=True, blank=True)
    estado = models.BooleanField(default=True)
    experiencia = models.IntegerField(default=0)
    nivel = models.IntegerField(default=1)

    def __str__(self):
        return f"Estudiante: {self.usuario.username}"

# --------------------------------------------------------
# 3. MODELOS DE RECURSOS PEDAGÓGICOS
# --------------------------------------------------------

class Recurso(models.Model):
    titulo = models.CharField(max_length=200)
    descripcion = models.TextField(null=True, blank=True)
    url = models.URLField()
    tipo = models.CharField(max_length=50) # Ej: 'YouTube', 'PDF', 'Lectura'
    temario = models.ForeignKey(Temario, on_delete=models.CASCADE, related_name='recursos')

    def __str__(self):
        return self.titulo

# --------------------------------------------------------
# 4. TABLA INTERMEDIA (INTERACCIÓN ESTUDIANTE - RECURSO)
# --------------------------------------------------------

class EstudianteRecurso(models.Model):
    estudiante = models.ForeignKey(Estudiante, on_delete=models.CASCADE)
    recurso = models.ForeignKey(Recurso, on_delete=models.CASCADE)
    visualizacion = models.BooleanField(default=False)
    reaccion = models.CharField(max_length=50, null=True, blank=True) # Ej: 'Me gusta', 'Dificil'
    comentario = models.TextField(null=True, blank=True)

    def __str__(self):
        return f"{self.estudiante.usuario.username} - {self.recurso.titulo}"

# --------------------------------------------------------
# 5. MODELOS DE EVALUACIÓN
# --------------------------------------------------------

class Calificacion(models.Model):
    estudiante = models.ForeignKey(Estudiante, on_delete=models.CASCADE, related_name='calificaciones')
    temario = models.ForeignKey(Temario, on_delete=models.CASCADE)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    nota = models.DecimalField(max_digits=5, decimal_places=2)

    def __str__(self):
        return f"Nota: {self.nota} - {self.estudiante.usuario.username}"
    
# --------------------------------------------------------
# 6. MODELOS DE EVALUACIÓN Y DIAGNÓSTICO
# --------------------------------------------------------

class Pregunta(models.Model):
    temario = models.ForeignKey(Temario, on_delete=models.CASCADE, related_name='preguntas')
    enunciado = models.TextField()
    puntaje = models.IntegerField(default=1)
    
    # Campo para saber si es pregunta de diagnóstico inicial o examen final
    es_diagnostico = models.BooleanField(default=False) 

    def __str__(self):
        return f"{self.temario.nombre} - {self.enunciado[:30]}..."

class Opcion(models.Model):
    pregunta = models.ForeignKey(Pregunta, on_delete=models.CASCADE, related_name='opciones')
    texto = models.CharField(max_length=200)
    es_correcta = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.texto} ({'Correcta' if self.es_correcta else 'Incorrecta'})"

class RespuestaEstudiante(models.Model):
    estudiante = models.ForeignKey(Estudiante, on_delete=models.CASCADE)
    pregunta = models.ForeignKey(Pregunta, on_delete=models.CASCADE)
    opcion_seleccionada = models.ForeignKey(Opcion, on_delete=models.CASCADE)
    fecha_respuesta = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.estudiante.usuario.username} - {self.pregunta.enunciado[:20]}"
    
# --------------------------------------------------------
# 7. GAMIFICACIÓN Y EJERCICIOS PRÁCTICOS (FASE 2)
# --------------------------------------------------------

class Ejercicio(models.Model):
    temario = models.ForeignKey(Temario, on_delete=models.CASCADE, related_name='ejercicios')
    titulo = models.CharField(max_length=200)
    
    # Andamiaje Cognitivo: Teoría que lee antes de resolver
    teoria_previa = models.TextField(help_text="Explicación breve antes del ejercicio") 
    
    enunciado = models.TextField(help_text="El problema a resolver")
    dificultad = models.IntegerField(default=1, help_text="1: Fácil, 2: Medio, 3: Difícil")
    xp_recompensa = models.IntegerField(default=10, help_text="Puntos de experiencia ganados")

    def __str__(self):
        return f"{self.titulo} (Dificultad {self.dificultad} - {self.xp_recompensa} XP)"

class OpcionEjercicio(models.Model):
    ejercicio = models.ForeignKey(Ejercicio, on_delete=models.CASCADE, related_name='opciones')
    texto = models.CharField(max_length=200)
    es_correcta = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.texto} ({'Correcta' if self.es_correcta else 'Incorrecta'})"

class EjercicioResuelto(models.Model):
    estudiante = models.ForeignKey(Estudiante, on_delete=models.CASCADE)
    ejercicio = models.ForeignKey(Ejercicio, on_delete=models.CASCADE)
    fecha_resolucion = models.DateTimeField(auto_now_add=True)

    class Meta:
        # Esto evita que un alumno resuelva el mismo ejercicio 100 veces para ganar XP infinito
        unique_together = ('estudiante', 'ejercicio') 

    def __str__(self):
        return f"{self.estudiante.usuario.username} resolvió: {self.ejercicio.titulo}"