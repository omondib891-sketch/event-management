from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Event, Registration
from django.utils import timezone

def event_list(request):
    events = Event.objects.all().order_by('date')
    return render(request, 'events/event_list.html', {'events': events})

@login_required
def event_detail(request, pk):
    event = get_object_or_404(Event, pk=pk)
    is_registered = Registration.objects.filter(event=event, user=request.user).exists()
    registrations_count = Registration.objects.filter(event=event).count()
    
    return render(request, 'events/event_detail.html', {
        'event': event,
        'is_registered': is_registered,
        'registrations_count': registrations_count,
        'spots_remaining': event.max_participants - registrations_count
    })

@login_required
def register_for_event(request, pk):
    event = get_object_or_404(Event, pk=pk)
    
    # Check if user is already registered
    if Registration.objects.filter(event=event, user=request.user).exists():
        messages.warning(request, 'You are already registered for this event!')
        return redirect('event_detail', pk=pk)
    
    # Check if event is full
    registrations_count = Registration.objects.filter(event=event).count()
    if registrations_count >= event.max_participants:
        messages.error(request, 'This event is full!')
        return redirect('event_detail', pk=pk)
    
    # Create registration
    Registration.objects.create(event=event, user=request.user)
    messages.success(request, f'Successfully registered for {event.title}!')
    return redirect('event_detail', pk=pk)

@login_required
def user_registrations(request):
    registrations = Registration.objects.filter(user=request.user).select_related('event')
    return render(request, 'events/user_registrations.html', {'registrations': registrations})

# Debug view - remove this later
def debug_templates(request):
    from django.conf import settings
    from django.http import HttpResponse
    import os
    
    template_dirs = settings.TEMPLATES[0]['DIRS']
    base_dir = settings.BASE_DIR
    
    debug_info = f"""
    <h1>Template Debug Information</h1>
    <p>BASE_DIR: {base_dir}</p>
    <p>Template DIRS: {template_dirs}</p>
    """
    
    # Check if templates directory exists
    templates_path = base_dir / 'templates'
    debug_info += f"<p>Templates path exists: {templates_path.exists()}</p>"
    
    # Check if base.html exists
    base_html_path = templates_path / 'base.html'
    debug_info += f"<p>base.html exists: {base_html_path.exists()}</p>"
    
    # List all files in templates directory
    if templates_path.exists():
        debug_info += "<h2>Files in templates directory:</h2><ul>"
        for file_path in templates_path.rglob('*'):
            if file_path.is_file():
                debug_info += f"<li>{file_path.relative_to(base_dir)}</li>"
        debug_info += "</ul>"
    
    return HttpResponse(debug_info)