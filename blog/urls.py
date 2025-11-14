from django.urls import path

from blog.views import BusinessObjectListView, PostDetailView, PostListCreateView

urlpatterns = [
    path('objects/', BusinessObjectListView.as_view(), name='business-objects'),
    path('posts/', PostListCreateView.as_view(), name='posts-list'),
    path('posts/<int:post_id>/', PostDetailView.as_view(), name='posts-detail'),
]