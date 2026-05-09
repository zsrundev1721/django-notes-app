from django.urls import path
from .views import *

urlpatterns = [
    path('', getRoutes, name="routes"),
    path('notes/', getNotes, name="notes"),
    path('notes/<str:pk>/update/', updateNote, name="update-note"),
    path('notes/<str:pk>/delete/', deleteNote, name="delete-note"),
    path('notes/<str:pk>/duplicate/', duplicateNote, name="duplicate-note"),
    path('notes/<str:pk>/restore/', restoreNote, name="restore-note"),
    path('notes/<str:pk>/favorite/', favoriteNote, name="favorite-note"),
    path('notes/search/', searchNotes, name="search-notes"),
    path('notes/batch-delete/', batchDeleteNotes, name="batch-delete-notes"),
    path('notes/create/', createNote, name="create-note"),
    path('notes/<str:pk>/', getNote, name="note"),
    path('tags/', listTags, name="list-tags"),
    path('tags/create/', createTag, name="create-tag"),
]