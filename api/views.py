from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from django.db.models import Q
from .serializers import NoteSerializer, TagSerializer
from .models import Note, Tag


class NotesPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 100


@api_view(['GET'])
def getRoutes(request):
    routes = [
        {'Endpoint': '/notes/', 'method': 'GET', 'description': 'Returns paginated notes list (page, page_size, tag, start, end, ordering params)'},
        {'Endpoint': '/notes/search/', 'method': 'GET', 'description': 'Search notes by body text'},
        {'Endpoint': '/notes/batch-delete/', 'method': 'POST', 'description': 'Batch delete notes by IDs'},
        {'Endpoint': '/notes/create/', 'method': 'POST', 'description': 'Create note'},
        {'Endpoint': '/notes/<id>/', 'method': 'GET', 'description': 'Get single note'},
        {'Endpoint': '/notes/<id>/update/', 'method': 'PUT', 'description': 'Update note'},
        {'Endpoint': '/notes/<id>/delete/', 'method': 'DELETE', 'description': 'Soft delete (move to trash)'},
        {'Endpoint': '/notes/<id>/duplicate/', 'method': 'POST', 'description': 'Duplicate note'},
        {'Endpoint': '/notes/<id>/restore/', 'method': 'POST', 'description': 'Restore from trash'},
        {'Endpoint': '/notes/<id>/favorite/', 'method': 'POST', 'description': 'Toggle favorite'},
        {'Endpoint': '/tags/', 'method': 'GET', 'description': 'List all tags'},
        {'Endpoint': '/tags/create/', 'method': 'POST', 'description': 'Create tag'},
    ]
    return Response(routes)


ALLOWED_ORDERING = ['created', 'updated', '-created', '-updated']

@api_view(['GET'])
def getNotes(request):
    notes = Note.objects.filter(is_active=True)
    ordering = request.query_params.get('ordering', '-created')
    if ordering in ALLOWED_ORDERING:
        notes = notes.order_by('-pinned', ordering)
    else:
        notes = notes.order_by('-pinned', '-created')
    tag_id = request.query_params.get('tag')
    if tag_id:
        notes = notes.filter(tags__id=tag_id)
    start = request.query_params.get('start')
    end = request.query_params.get('end')
    if start:
        notes = notes.filter(created__gte=start)
    if end:
        notes = notes.filter(created__lte=end)
    paginator = NotesPagination()
    page = paginator.paginate_queryset(notes, request)
    if page is not None:
        serializer = NoteSerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)
    serializer = NoteSerializer(notes, many=True)
    return Response(serializer.data)


@api_view(['GET'])
def getNote(request, pk):
    note = Note.objects.get(id=pk)
    serializer = NoteSerializer(note, many=False)
    return Response(serializer.data)


@api_view(['PUT'])
def updateNote(request, pk):
    note = Note.objects.get(id=pk)
    serializer = NoteSerializer(instance=note, data=request.data, partial=True)
    if serializer.is_valid():
        serializer.save()
    return Response(serializer.data)


@api_view(['POST'])
def favoriteNote(request, pk):
    note = Note.objects.get(id=pk)
    note.favorited = not note.favorited
    note.save()
    serializer = NoteSerializer(note)
    return Response(serializer.data)


@api_view(['DELETE'])
def deleteNote(request, pk):
    note = Note.objects.get(id=pk)
    note.is_active = False
    note.save()
    return Response('Note was moved to trash!')


@api_view(['POST'])
def restoreNote(request, pk):
    note = Note.objects.get(id=pk)
    note.is_active = True
    note.save()
    serializer = NoteSerializer(note)
    return Response(serializer.data)


@api_view(['POST'])
def createNote(request):
    serializer = NoteSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
    return Response(serializer.data)


@api_view(['POST'])
def duplicateNote(request, pk):
    original = Note.objects.get(id=pk)
    note = Note.objects.create(body=original.body)
    if original.tags.exists():
        note.tags.set(original.tags.all())
    serializer = NoteSerializer(note)
    return Response(serializer.data, status=201)


@api_view(['POST'])
def batchDeleteNotes(request):
    ids = request.data.get('ids', [])
    if not ids:
        return Response({'error': '请提供笔记ID列表'}, status=400)
    count = Note.objects.filter(id__in=ids, is_active=True).update(is_active=False)
    return Response({'deleted': count})


@api_view(['GET'])
def searchNotes(request):
    q = request.query_params.get('q', '').strip()
    if not q:
        return Response({'error': '请提供搜索关键词 q'}, status=400)
    notes = Note.objects.filter(body__icontains=q).order_by('-created')
    serializer = NoteSerializer(notes, many=True)
    return Response(serializer.data)


@api_view(['GET'])
def listTags(request):
    tags = Tag.objects.all().order_by('-created')
    serializer = TagSerializer(tags, many=True)
    return Response(serializer.data)


@api_view(['POST'])
def createTag(request):
    name = request.data.get('name', '').strip()
    if not name:
        return Response({'error': '标签名称不能为空'}, status=400)
    tag, created = Tag.objects.get_or_create(name=name)
    serializer = TagSerializer(tag)
    return Response(serializer.data, status=201)