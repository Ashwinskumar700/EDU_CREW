from django.shortcuts import render, redirect
from django.contrib import messages
from django.views import generic
from django.views.generic.detail import DetailView
from youtubesearchpython import VideosSearch
import requests
import wikipedia
from .forms import *
from .models import *
from .models import Homework, Todo 
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin

def home(request):
    return render(request, 'dashboard/home.html')

@login_required
def notes(request):
    if request.method == 'POST':
        form = NotesForm(request.POST)
        if form.is_valid():
            Notes.objects.create(
                user=request.user,
                title=form.cleaned_data['title'],
                description=form.cleaned_data['description']
            )
            messages.success(request, f'Notes added by {request.user.username}!')
            return redirect('notes')
    else:
        form = NotesForm()

    notes_qs = Notes.objects.filter(user=request.user)
    return render(request, 'dashboard/notes.html', {'notes': notes_qs, 'form': form})

@login_required
def delete_note(request, pk=None):
    Notes.objects.filter(id=pk).delete()
    messages.success(request, 'Note deleted successfully!')
    return redirect('notes')


class NotesDetailView(LoginRequiredMixin,DetailView):
    model = Notes
    template_name = 'dashboard/notes_detail.html'


@login_required
def homework(request):
    if request.method == 'POST':
        form = HomeworkForm(request.POST)
        if form.is_valid():
            finished = request.POST.get('is_finished') == 'on'
            Homework.objects.create(
                user=request.user,
                subject=form.cleaned_data['subject'],
                title=form.cleaned_data['title'],
                description=form.cleaned_data['description'],
                due=form.cleaned_data['due'],
                is_finished=finished
            )
            messages.success(request, f'Homework added for {request.user.username}!')
            return redirect('homework')
    else:
        form = HomeworkForm()

    homework_qs = Homework.objects.filter(user=request.user)
    context = {
        'homeworks': homework_qs,
        'homeworks_done': not homework_qs.exists(),
        'form': form,
    }
    return render(request, 'dashboard/homework.html', context)

@login_required
def update_homework(request, pk=None):
    hw = Homework.objects.get(id=pk)
    hw.is_finished = not hw.is_finished
    hw.save()
    return redirect('homework')

@login_required
def delete_homework(request, pk=None):
    Homework.objects.filter(id=pk).delete()
    messages.success(request, 'Homework deleted successfully!')
    return redirect('homework')


def youtube(request):
    results = []
    if request.method == 'POST':
        form = DashboardForm(request.POST)
        if form.is_valid():
            text = form.cleaned_data['text']
            video = VideosSearch(text, limit=10)
            for i in video.result()['result']:
                desc = ''
                if i.get('descriptionSnippet'):
                    desc = ''.join(j['text'] for j in i['descriptionSnippet'])
                results.append({
                    'input': text,
                    'title': i['title'],
                    'duration': i.get('duration', ''),
                    'thumbnails': i['thumbnails'][0]['url'],
                    'channel': i['channel']['name'],
                    'link': i['link'],
                    'views': i['viewCount'].get('short', ''),
                    'published': i.get('publishedTime', ''),
                    'description': desc,
                })
    else:
        form = DashboardForm()
    return render(request, 'dashboard/youtube.html', {'form': form, 'results': results})

@login_required
def todo(request):
    if request.method == 'POST':
        form = TodoForm(request.POST)
        if form.is_valid():
            finished = request.POST.get('is_finished') == 'on'
            Todo.objects.create(
                user=request.user,
                title=form.cleaned_data['title'],
                is_finished=finished
            )
            messages.success(request, f'Todo added for {request.user.username}!')
            return redirect('todo')
    else:
        form = TodoForm()

    todo_qs = Todo.objects.filter(user=request.user)
    context = {'todo': todo_qs, 'form': form, 'todo_done': not todo_qs.exists()}
    return render(request, 'dashboard/todo.html', context)

@login_required
def update_todo(request, pk=None):
    todo_item = Todo.objects.get(id=pk)
    todo_item.is_finished = not todo_item.is_finished
    todo_item.save()
    return redirect('todo')

@login_required
def delete_todo(request, pk=None):
    Todo.objects.filter(id=pk).delete()
    messages.success(request, 'Todo deleted successfully!')
    return redirect('todo')


def books(request):
    results = []
    if request.method == 'POST':
        form = DashboardForm(request.POST)
        if form.is_valid():
            text = form.cleaned_data['text']
            r = requests.get(f"https://www.googleapis.com/books/v1/volumes?q={text}")
            answer = r.json()
            for i in answer.get('items', [])[:10]:
                v = i['volumeInfo']
                results.append({
                    'title': v.get('title', ''),
                    'subtitle': v.get('subtitle', 'No subtitle'),
                    'description': v.get('description', 'No description'),
                    'count': v.get('pageCount', 0),
                    'categories': v.get('categories', ['No categories']),
                    'rating': v.get('averageRating', 0),
                    'thumbnail': v.get('imageLinks', {}).get('thumbnail', ''),
                    'preview': v.get('previewLink', ''),
                })
    else:
        form = DashboardForm()
    return render(request, 'dashboard/books.html', {'form': form, 'results': results})


def dictionary(request):
    context = {}
    if request.method == 'POST':
        form = DashboardForm(request.POST)
        if form.is_valid():
            text = form.cleaned_data['text']
            r = requests.get(f"https://api.dictionaryapi.dev/api/v2/entries/en/{text}")
            answer = r.json()
            try:
                phonetics = answer[0]['phonetics'][0].get('text', '')
                audio = answer[0]['phonetics'][0].get('audio', '')
                definition = answer[0]['meanings'][0]['definitions'][0].get('definition', '')
                example = answer[0]['meanings'][0]['definitions'][0].get('example', '')
                synonyms = answer[0]['meanings'][0]['definitions'][0].get('synonyms', [])
                context.update({
                    'input': text,
                    'phonetics': phonetics,
                    'audio': audio,
                    'definition': definition,
                    'example': example,
                    'synonyms': synonyms
                })
            except Exception:
                context['error'] = 'Word not found'
    else:
        form = DashboardForm()
    context['form'] = context.get('form', form if 'form' not in context else context['form'])
    return render(request, 'dashboard/dictionary.html', context)


def wiki(request):
    context = {}
    if request.method == 'POST':
        form = DashboardForm(request.POST)
        if form.is_valid():
            text = form.cleaned_data['text']
            search = wikipedia.page(text)
            context.update({
                'title': search.title,
                'link': search.url,
                'details': search.summary
            })
    else:
        form = DashboardForm()
    context['form'] = context.get('form', form if 'form' not in context else context['form'])
    return render(request, 'dashboard/wiki.html', context)


def conversion(request):
    """
    Two–step conversion:
    1. User picks the measurement type (length/mass/temperature)
    2. User enters value & units and clicks Convert
    """
    answer = None           # always defined
    input_section = False   # controls whether second form shows
    m_form = None           # measurement-specific form

    if request.method == "POST":
        form = ConversionForm(request.POST)

        # first submit: user selected a measurement type
        if "select_measurement" in request.POST and form.is_valid():
            measurement = form.cleaned_data["measurement"]
            input_section = True

            if measurement == "length":
                m_form = ConversionLengthForm()
            elif measurement == "mass":
                m_form = ConversionMassForm()
            else:
                m_form = ConversionTemperatureForm()

        # second submit: user clicked Convert
        elif "convert" in request.POST:
            # get measurement type from hidden field or re-bind form
            form = ConversionForm(request.POST)
            if form.is_valid():
                measurement = form.cleaned_data["measurement"]

                # Bind correct measurement form with posted data
                if measurement == "length":
                    m_form = ConversionLengthForm(request.POST)
                elif measurement == "mass":
                    m_form = ConversionMassForm(request.POST)
                else:
                    m_form = ConversionTemperatureForm(request.POST)

                input_section = True

                if m_form.is_valid():
                    val = float(m_form.cleaned_data["input"])
                    from_u = m_form.cleaned_data["measure"]
                    to_u = m_form.cleaned_data["convert_to"]

                    # --- simple demo conversions ---
                    if measurement == "length":
                        if from_u == "meter" and to_u == "kilometer":
                            answer = f"{val} meter = {val/1000} kilometer"
                        elif from_u == "kilometer" and to_u == "meter":
                            answer = f"{val} kilometer = {val*1000} meter"
                        # add more length conversions here…

                    elif measurement == "mass":
                        if from_u == "kilogram" and to_u == "gram":
                            answer = f"{val} kilogram = {val*1000} gram"
                        elif from_u == "gram" and to_u == "kilogram":
                            answer = f"{val} gram = {val/1000} kilogram"
                        # add more mass conversions here…

                    elif measurement == "temperature":
                        if from_u == "celsius" and to_u == "fahrenheit":
                            answer = f"{val} °C = {(val*9/5)+32} °F"
                        elif from_u == "fahrenheit" and to_u == "celsius":
                            answer = f"{val} °F = {(val-32)*5/9} °C"
                        # add more temperature conversions here…

    else:
        # GET request: just show the measurement radio buttons
        form = ConversionForm()

    context = {
        "form": form,
        "m_form": m_form,
        "input": input_section,
        "answer": answer,
    }
    return render(request, "dashboard/conversion.html", context)



def register(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            username = form.cleaned_data.get('username')
            messages.success(request, f'Account created for {username} successfully!')
            return redirect('login')
    else:
        form = UserRegistrationForm()
    context = {'form': form}
    return render(request, 'dashboard/register.html', context)

@login_required
def user_profile(request):
    # Mark unfinished items as finished
    Homework.objects.filter(is_finished=False, user=request.user).update(is_finished=True)
    Todo.objects.filter(is_finished=False, user=request.user).update(is_finished=True)

    # Flags to indicate if user has no homework/todo left
    homework_done = not Homework.objects.filter(user=request.user).exists()
    todo_done = not Todo.objects.filter(user=request.user).exists()

    context = {
        'homeworks': Homework.objects.filter(user=request.user),
        'todos': Todo.objects.filter(user=request.user),
        'homework_done': homework_done,
        'todo_done': todo_done,
    }
    return render(request, 'dashboard/profile.html', context)