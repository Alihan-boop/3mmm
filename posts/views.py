from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from .models import Post
from .serializers import PostSerializer, PostCreateUpdateSerializer, PostDetailSerializer


class PostViewSet(viewsets.ModelViewSet):
    queryset = Post.objects.all()
    permission_classes = [IsAuthenticatedOrReadOnly]
    
    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return PostCreateUpdateSerializer
        return PostSerializer
    
    def perform_create(self, serializer):
        """Create post with current user as owner"""
        serializer.save(owner=self.request.user)
    
    def perform_update(self, serializer):
        """Update post only if current user is the owner"""
        if self.get_object().owner != self.request.user:
            return Response(
                {'detail': 'You do not have permission to edit this post.'},
                status=status.HTTP_403_FORBIDDEN
            )
        serializer.save()
    
    def perform_destroy(self, instance):
        """Delete post only if current user is the owner"""
        if instance.owner != self.request.user:
            raise PermissionError('You do not have permission to delete this post.')
        instance.delete()
    
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAuthenticated()]
        return [IsAuthenticatedOrReadOnly()]
