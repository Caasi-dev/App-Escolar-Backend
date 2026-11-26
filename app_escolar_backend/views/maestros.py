from django.db.models import *
from django.db import transaction
from app_escolar_backend.serializers import UserSerializer
from app_escolar_backend.serializers import *
from app_escolar_backend.models import *
from rest_framework import permissions
from rest_framework import generics
from rest_framework import status
from rest_framework.response import Response
from django.contrib.auth.models import Group
import json

class MaestrosAll(generics.CreateAPIView):
    permission_classes = (permissions.IsAuthenticated,)
    def get(self, request, *args, **kwargs):
        user = request.user
        maestro = Maestros.objects.filter(user=user).first()
        if not maestro:
            return Response({"message":"Maestro no encontrado"}, 404)
        return Response(MaestroSerializer(maestro, many=False).data, 200)

class MaestrosLista(generics.CreateAPIView):
    # Obtener la lista de todos los maestros activos (requiere token)
    permission_classes = (permissions.IsAuthenticated,)
    def get(self, request, *args, **kwargs):
        maestros = Maestros.objects.filter(user__is_active=True).order_by("id")
        lista = MaestroSerializer(maestros, many=True).data
        return Response(lista, 200)

class MaestrosView(generics.CreateAPIView):
    # Permisos por método (sobrescribe el comportamiento default)
    # Verifica que el usuario esté autenticado para las peticiones GET, PUT y DELETE
    def get_permissions(self):
        if self.request.method in ['GET', 'PUT', 'DELETE']:
            return [permissions.IsAuthenticated()]
        return []  # POST no requiere autenticación

    #Registrar nuevo usuario
    @transaction.atomic
    def post(self, request, *args, **kwargs):

        # Serializamos los datos de autenticación del maestro para volverlo de nuevo JSON
        user = UserSerializer(data=request.data)
        
        if user.is_valid():
            #Grabar datos del usuario --- esto va en la tabla authUser
            role = request.data.get('rol') or 'maestro'
            first_name = request.data['first_name']
            last_name = request.data['last_name']
            email = request.data['email']
            password = request.data['password']
            #Valida si existe el usuario o bien el email registrado
            existing_user = User.objects.filter(email=email).first()

            if existing_user:
                return Response({"message":"Usuario "+email+", ya está registrado"},400)

            #Función para mandar a registrar a la BD
            user = User.objects.create( username = email,
                                        email = email,
                                        first_name = first_name,
                                        last_name = last_name,
                                        is_active = 1)


            user.save()
            #Cifrar la contraseña
            user.set_password(password)
            user.save()

            #Se guardan en la BD el tipo de rol -> Maestro
            group, created = Group.objects.get_or_create(name=role)
            user.groups.add(group)
            user.save()

            #Almacenar los datos adicionales del maestro
            area_investigacion = request.data.get("area_investigacion")
            if isinstance(area_investigacion, list):
                area_investigacion = json.dumps(area_investigacion)

            materias_array = request.data.get("materias_array", [])
            if not isinstance(materias_array, str):
                materias_array = json.dumps(materias_array)

            maestro = Maestros.objects.create(user=user,
                                            id_trabajador= request.data["id_trabajador"],
                                            fecha_nacimiento= request.data["fecha_nacimiento"],
                                            first_name= request.data["first_name"],
                                            last_name= request.data["last_name"],
                                            password= user.password,
                                            telefono= request.data["telefono"],
                                            rfc= request.data["rfc"].upper(),
                                            cubiculo= request.data["cubiculo"],
                                            edad= request.data.get("edad"),
                                            area_investigacion= area_investigacion,
                                            materias_array= materias_array)
            maestro.save()

            return Response({"Maestro creado correctamente": maestro.id }, 201)

        return Response(user.errors, status=status.HTTP_400_BAD_REQUEST)
