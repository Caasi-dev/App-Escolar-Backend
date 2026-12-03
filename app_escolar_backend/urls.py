from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from .views.bootstrap import VersionView
from app_escolar_backend.views import users
from app_escolar_backend.views import auth
from app_escolar_backend.views import alumnos
from app_escolar_backend.views import maestros
from app_escolar_backend.views import graficas

urlpatterns = [
    #Panel de administración de Django
        path('panel/', admin.site.urls),
    #Create Admin
        path('admin/', users.AdminView.as_view()),
    #Admin Data
        path('lista-admins/', users.AdminLista.as_view()),
    #Create Alumno
        path('alumnos/', alumnos.AlumnosView.as_view()),
        path('alumno/', alumnos.AlumnosView.as_view()),
    #Alumno Data
        path('lista-alumnos/', alumnos.AlumnosLista.as_view()),
    #Create Maestro
        path('maestros/', maestros.MaestrosView.as_view()),
        path('maestro/', maestros.MaestrosView.as_view()),
    #Maestro Data
        path('lista-maestros/', maestros.MaestrosLista.as_view()),
    #Estadísticas para las gráficas (solo administrador y maestro)
        path('estadisticas/', graficas.EstadisticasView.as_view()),
    #Login
        path('login/', auth.CustomAuthToken.as_view()),
    #Verificar sesión
        path('verificar-sesion/', auth.VerificarSesion.as_view()),
    #Logout
        path('logout/', auth.Logout.as_view())
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
