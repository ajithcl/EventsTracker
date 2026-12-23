#########################
# Entities Views        #
#########################

import datetime

from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_GET, require_POST

from EventsTracker.common import api_login_required, save_uploaded_image
from .forms import EntityForm
from .models import Entity


@login_required
def entities(request):
    return render(request, 'entities.html')


@require_POST
@api_login_required
def create_entity(request):
    form = EntityForm({'EntityName': request.POST.get('entity_name', ''),
                       'Comments': request.POST.get('comments', '')})
    if not form.is_valid():
        return JsonResponse({'result': 'error', 'comments': _first_error(form)})

    image_name = ''
    image_file = request.FILES.get('image_path')
    if image_file:
        try:
            image_name = save_uploaded_image(image_file, 'entities', 'entity_')
        except ValidationError as ex:
            return JsonResponse({'result': 'error', 'comments': ex.messages[0]})

    today = datetime.date.today()
    entity = form.save(commit=False)
    entity.user = request.user
    entity.CreatedDate = today
    entity.UpdatedDate = today
    entity.ImageFileName = image_name
    entity.save()
    return JsonResponse({'result': 'success', 'comments': 'Entity created.'})


@require_GET
@api_login_required
def get_entity_details(request):
    entity_list = [
        {
            'id': e.id,
            'name': e.EntityName,
            'comments': e.Comments,
            'image': f'/media/entities/{e.ImageFileName}' if e.ImageFileName else '',
        }
        for e in Entity.objects.filter(user=request.user).order_by('EntityName')
    ]
    return JsonResponse({'result': 'success', 'data': entity_list})


def _first_error(form):
    field, errors = next(iter(form.errors.items()))
    return f'{field}: {errors[0]}'
