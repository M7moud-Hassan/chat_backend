from rest_framework import serializers
from rest_framework.viewsets import ModelViewSet
from core.response import custom_response
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiTypes
from drf_spectacular.utils import extend_schema, OpenApiResponse
class DeleteResponseSerializer(serializers.Serializer):
    pk=serializers.IntegerField()


class DefaultModelView(ModelViewSet):
    message=''
    infoSerializer=None                          
    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True,context={'request':request,'many':True})
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(queryset, many=True,context={'request':request,'many':True})
        return custom_response(http_status=200,message=self.message,data=serializer.data)
    @extend_schema(
        responses={
            200: OpenApiResponse(
                response=DeleteResponseSerializer,
            )
        }
    )
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        pk=instance.pk
        self.perform_destroy(instance)
        return custom_response(message=_("deleted is done"),data={'pk':pk}, http_status=status.HTTP_200_OK)
    
    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        model_fields = [field.name for field in queryset.model._meta.get_fields()]
        if (
            'coordinates' in model_fields
            and user.is_authenticated 
            and hasattr(user, 'position') 
            and user.position 
            and not self.request.query_params.get('ordering')
        ):
            if self.request.user.is_authenticated:
                blocked_users = self.request.user.block_user.values_list('blocked_user', flat=True)
                me_blocked=self.request.user.blocked_user.values_list('owner', flat=True)
                if blocked_users or me_blocked:
                    if queryset.model is Trip:
                        queryset = queryset.exclude(created_by__in=blocked_users).exclude(created_by__in=me_blocked)
                    else:
                        queryset = queryset.exclude(owner__in=blocked_users).exclude(owner__in=me_blocked)
            user_position = user.position
            queryset = queryset.annotate(
                distance=Distance('coordinates', user_position)
            ).order_by('distance')
            self.ordering = []
        return queryset
    
    
    def get_serializer(self, *args, **kwargs):
        if self.action == 'list' and self.infoSerializer:
            return self.infoSerializer(*args, **kwargs)
        return super().get_serializer(*args, **kwargs)
    
class DefaultModelViewWithOwner(DefaultModelView):
    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)
        
    def update(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.owner != request.user:
            return custom_response(message=_("You do not have permission to update this object"), http_status=status.HTTP_403_FORBIDDEN)
        return super().update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.owner != request.user:
            return custom_response(message=_("You do not have permission to delete this object"), http_status=status.HTTP_403_FORBIDDEN)
        return super().destroy(request, *args, **kwargs)
    def my_items(self,request):
        items = self.get_queryset().filter(owner=request.user)
        filtered_queryset = self.filter_queryset(items)
        page = self.paginate_queryset(filtered_queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True, context={'request': request, 'response': True})
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(filtered_queryset, many=True)
        return custom_response(data=serializer.data, http_status=status.HTTP_200_OK)
    

class CustomizeSerializer(serializers.ModelSerializer):
    name=None
    response=False
    def __init__(self, *args, **kwargs):
        context=kwargs.get('context', None)
        if context:
            self.name = context.get('name', self.name)
            self.response= context.get('response', False)
        super().__init__(*args, **kwargs)
    def to_representation(self, instance):
        data = super().to_representation(instance)
        if self.context.get('many',False) or self.response:
            return data
        return custom_response(data=data,action=self.context['request'].method if 'request' in self.context else None,name=self.name or self.__class__.__name__,
                               is_serilzer=True)