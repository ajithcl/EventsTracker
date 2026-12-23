########################
# EVENTS VIEW          #
########################

from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_GET, require_POST

from EventsTracker.common import api_login_required, save_uploaded_image
from entities.models import Entity
from .forms import EventForm
from .models import Event


@login_required
def display_events(request):
    entity = get_object_or_404(Entity, pk=_int_or_none(request.GET.get('entity')), user=request.user)
    return render(request, 'events.html', {'entity': entity})


@require_POST
@api_login_required
def create_event(request):
    # Only the logged-in user's own entities can receive events.
    entity = Entity.objects.filter(pk=_int_or_none(request.POST.get('entity_id')),
                                   user=request.user).first()
    if entity is None:
        return JsonResponse({'result': 'error', 'comments': 'Entity not found.'})

    form = EventForm({'EventDate': request.POST.get('event_date', ''),
                      'EventName': request.POST.get('event_name', ''),
                      'Comments': request.POST.get('comments', '')})
    if not form.is_valid():
        field, errors = next(iter(form.errors.items()))
        return JsonResponse({'result': 'error', 'comments': f'{field}: {errors[0]}'})

    image_name = ''
    image_file = request.FILES.get('image_path')
    if image_file:
        try:
            image_name = save_uploaded_image(image_file, 'events', 'event_')
        except ValidationError as ex:
            return JsonResponse({'result': 'error', 'comments': ex.messages[0]})

    event = form.save(commit=False)
    event.entity = entity
    event.ImageFileName = image_name
    event.save()
    return JsonResponse({'result': 'success', 'comments': 'Event created'})


@require_GET
@api_login_required
def get_event_details(request):
    entity = Entity.objects.filter(pk=_int_or_none(request.GET.get('entity_id')),
                                   user=request.user).first()
    if entity is None:
        return JsonResponse({'result': 'error', 'comments': 'Entity not found.'})

    event_list = [
        {
            'date': e.EventDate.isoformat(),
            'name': e.EventName,
            'comments': e.Comments,
            'image': f'/media/events/{e.ImageFileName}' if e.ImageFileName else '',
        }
        for e in entity.events.order_by('-EventDate', '-id')
    ]
    return JsonResponse({'result': 'success', 'data': event_list})


def _int_or_none(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return None
