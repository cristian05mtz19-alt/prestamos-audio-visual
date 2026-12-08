from django.contrib.auth import views as auth_views
from django.urls import path

from . import views, views_flujo, views_registro, views_revision

urlpatterns = [
    path('', views.inicio, name='inicio'),
    path('login/', views_registro.Acceso.as_view(
        template_name='login.html', redirect_authenticated_user=True), name='login'),
    path('registro/', views_registro.registro, name='registro'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),

    
    path('equipos/', views.equipos_lista, name='equipos_lista'),
    path('equipos/nuevo/', views.equipo_nuevo, name='equipo_nuevo'),
    path('equipos/<int:id_equipo>/estado/', views.equipo_estado, name='equipo_estado'),
    path('equipos/<int:id_equipo>/stock/', views.equipo_stock, name='equipo_stock'),
    path('categorias/', views.categorias, name='categorias'),
    path('reportes/', views.reportes, name='reportes'),

    
    path('reservas/nueva/', views_flujo.reserva_nueva, name='reserva_nueva'),
    path('mis-reservas/', views_flujo.mis_reservas, name='mis_reservas'),
    path('mis-reservas/<int:id_reserva>/cancelar/', views_flujo.reserva_cancelar_propia, name='reserva_cancelar_propia'),

    
    path('revision/', views_revision.revision_lista, name='revision_lista'),
    path('revision/<int:id_equipo>/resolver/', views_revision.revision_resolver, name='revision_resolver'),

    
    path('reservas/', views_flujo.reservas_lista, name='reservas_lista'),
    path('reservas/<int:id_reserva>/', views_flujo.reserva_detalle, name='reserva_detalle'),
    path('reservas/<int:id_reserva>/cancelar/', views_flujo.reserva_cancelar, name='reserva_cancelar'),
    path('reservas/<int:id_reserva>/confirmar/', views_flujo.reserva_confirmar, name='reserva_confirmar'),
    path('reservas/<int:id_reserva>/entregar/<int:id_detalle>/',
         views_flujo.equipo_entregar, name='equipo_entregar'),
    path('reservas/<int:id_reserva>/devolver/<int:id_prestamo>/',
         views_flujo.equipo_devolver, name='equipo_devolver'),
]
